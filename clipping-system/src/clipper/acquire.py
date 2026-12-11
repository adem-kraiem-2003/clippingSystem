import logging
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from clipper.config import AcquireConfig
from clipper.project import Rights, SourceInfo

TRACKING_PARAMS = {"si", "feature", "pp", "fbclid", "gclid", "igsh"}
PROGRESS_LOG_INTERVAL_S = 15.0

log = logging.getLogger(__name__)


class SourceError(Exception):
    pass


def detect_source(reference: str) -> Literal["url", "file"]:
    if re.match(r"^https?://", reference, re.IGNORECASE):
        return "url"
    if Path(reference).is_file():
        return "file"
    raise SourceError(f"source introuvable : {reference} (ni URL http(s), ni fichier existant)")


def clean_url(url: str) -> str:
    parts = urlsplit(url)
    query = [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True)
             if key not in TRACKING_PARAMS and not key.startswith("utm_")]
    return urlunsplit(parts._replace(query=urlencode(query)))


def ytdlp_options(source_dir: Path, config: AcquireConfig) -> dict[str, Any]:
    height = config.max_height
    return {
        "format": f"bv*[height<={height}]+ba/b[height<={height}]/b",
        "format_sort": list(config.format_sort),
        "merge_output_format": "mp4",
        "outtmpl": str(source_dir / "source.%(ext)s"),
        "writeinfojson": True,
        "noplaylist": True,
        "noprogress": True,
        "quiet": True,
        "continuedl": True,
    }


def source_info_from_ytdlp(info: dict[str, Any], url: str) -> SourceInfo:
    return SourceInfo(kind="url", reference=url, title=info.get("title") or info.get("id") or "video",
                      uploader=info.get("uploader"), channel=info.get("channel"),
                      duration_s=info.get("duration"), upload_date=info.get("upload_date"),
                      webpage_url=info.get("webpage_url"), license=info.get("license"),
                      was_live=info.get("was_live"))


def rights_from_license(license_text: str | None) -> Rights:
    if license_text and "creative commons" in license_text.lower():
        return Rights(status="creative_commons", license_detected=license_text,
                      notes="Réutilisation permise sous conditions (attribution) : vérifier la licence exacte.")
    return Rights(status="unknown", license_detected=license_text,
                  notes="Droits non vérifiés : à traiter comme le contenu d'un tiers.")


def fetch_info(url: str) -> dict[str, Any]:
    import yt_dlp

    try:
        with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
            info = ydl.extract_info(url, download=False, process=False)
    except yt_dlp.utils.DownloadError as exc:
        raise SourceError(f"yt-dlp n'a pas pu lire {url} : {exc}") from exc
    if info.get("_type") in ("playlist", "multi_video"):
        raise SourceError("l'URL désigne une playlist : donner l'URL d'une seule vidéo")
    if info.get("is_live") or info.get("live_status") in ("is_live", "is_upcoming"):
        raise SourceError("live en cours ou à venir : relancer une fois le live terminé")
    return info


class _ProgressLogger:
    def __init__(self) -> None:
        self._last_logged = 0.0

    def __call__(self, status: dict[str, Any]) -> None:
        now = time.monotonic()
        if status.get("status") != "downloading" or now - self._last_logged < PROGRESS_LOG_INTERVAL_S:
            return
        self._last_logged = now
        done = status.get("downloaded_bytes") or 0
        total = status.get("total_bytes") or status.get("total_bytes_estimate") or 0
        share = f"{done / total:.0%}" if total else "?"
        log.info("  %s : %.0f / %.0f Mo (%s)", status.get("info_dict", {}).get("format_id", "?"),
                 done / 1e6, total / 1e6, share)


def download(info: dict[str, Any], source_dir: Path, config: AcquireConfig) -> tuple[dict[str, Any], Path]:
    import yt_dlp

    hooks: list[Callable[[dict[str, Any]], None]] = [_ProgressLogger()]
    try:
        with yt_dlp.YoutubeDL({**ytdlp_options(source_dir, config), "progress_hooks": hooks}) as ydl:
            result = ydl.process_ie_result(info, download=True)
    except yt_dlp.utils.DownloadError as exc:
        raise SourceError(f"échec du téléchargement : {exc}") from exc
    return result, Path(result["requested_downloads"][0]["filepath"])
