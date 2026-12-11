import json
from pathlib import Path

from clipper.proc import run
from clipper.project import MediaInfo


class ProbeError(Exception):
    pass


def parse_fps(rate: str) -> float:
    numerator, _, denominator = rate.partition("/")
    if not denominator:
        return float(numerator or 0)
    return float(numerator) / float(denominator) if float(denominator) else 0.0


def parse_probe(data: dict, path: Path, size_bytes: int, modified_ns: int) -> MediaInfo:
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None:
        raise ProbeError(f"{path.name} : aucune piste vidéo")
    if audio is None:
        raise ProbeError(f"{path.name} : aucune piste audio, transcription impossible")
    duration = float(data.get("format", {}).get("duration") or 0)
    if duration <= 0:
        raise ProbeError(f"{path.name} : durée illisible")
    return MediaInfo(
        path=str(path), container=data["format"].get("format_name", ""), duration_s=round(duration, 3),
        width=int(video["width"]), height=int(video["height"]),
        fps=round(parse_fps(video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/0"), 3),
        video_codec=video.get("codec_name", ""), audio_codec=audio.get("codec_name", ""),
        audio_channels=int(audio.get("channels", 0)), audio_sample_rate=int(audio.get("sample_rate", 0)),
        size_bytes=size_bytes, modified_ns=modified_ns)


def probe_media(ffprobe: Path, path: Path) -> MediaInfo:
    if not path.is_file():
        raise ProbeError(f"fichier introuvable : {path}")
    result = run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    if result.returncode != 0:
        raise ProbeError(f"{path.name} : fichier illisible ({result.stderr.strip()[-300:]})")
    stat = path.stat()
    return parse_probe(json.loads(result.stdout), path.resolve(), stat.st_size, stat.st_mtime_ns)


def media_unchanged(media: MediaInfo) -> bool:
    path = Path(media.path)
    if not path.is_file():
        return False
    stat = path.stat()
    return stat.st_size == media.size_bytes and stat.st_mtime_ns == media.modified_ns
