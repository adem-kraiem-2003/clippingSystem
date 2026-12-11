"""Import du chat d'un live en `signals/chat.jsonl` : horodaté, anonymisé, texte jamais réécrit.

Formats : replay YouTube (`*.live_chat.json` de yt-dlp, une action JSON par ligne), commentaires Twitch
(`content_offset_seconds`, format de TwitchDownloader et de l'ancienne API, à vérifier sur un vrai VOD), CSV et JSON
génériques (colonnes temps, auteur, texte). Les vrais pseudos ne vont que dans une table séparée
(`signals/chat_authors.private.json`) ; `chat.jsonl` ne contient que des alias stables.
"""
import csv
import hashlib
import io
import json
import os
import secrets
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

from clipper.chat_models import ChatImportReport, ChatMessage, Platform, SourceFormat
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import load_project, save_project, with_stage
from clipper.signals import parse_clock

CHAT_FILE = "chat.jsonl"
REPORT_FILE = "chat_import.json"
AUTHOR_TABLE = "chat_authors.private.json"
YOUTUBE_GLOB = "chat*.live_chat.json"
FORMATS = ("auto", "youtube", "twitch", "csv", "json")
YOUTUBE_RENDERERS = {"liveChatTextMessageRenderer": "text", "liveChatPaidMessageRenderer": "paid",
                     "liveChatMembershipItemRenderer": "membership"}
TIME_KEYS = ("t", "time", "time_s", "seconds", "offset", "offset_s", "timestamp", "video_time")
AUTHOR_KEYS = ("author", "user", "username", "name", "display_name", "commenter")
TEXT_KEYS = ("text", "message", "body", "content", "msg")
END_TOLERANCE_S = 1.0
MIN_PRECISION_S = 0.001


class ChatError(Exception):
    pass


@dataclass(frozen=True)
class RawMessage:
    t: float
    precision: float
    author_key: str
    author_name: str
    text: str
    kind: Literal["text", "paid", "membership"]
    emotes: tuple[str, ...]
    source_id: str | None
    order: int


def precision_of(value: str) -> float:
    """Précision d'un horodatage lu sur sa forme écrite : « 12 » → 1 s, « 12.34 » → 0,01 s."""
    fraction = value.strip().rpartition(".")[2] if "." in value else ""
    digits = len(fraction) if fraction.isdigit() else 0
    return max(10.0 ** -digits, MIN_PRECISION_S) if digits else 1.0


def _time_value(value: Any) -> tuple[float, float]:
    if isinstance(value, bool) or value is None:
        raise ValueError("horodatage absent")
    if isinstance(value, (int, Decimal, float)):
        text = str(value)
        return float(value), precision_of(text)
    text = str(value).strip()
    if ":" in text:
        return parse_clock(text), precision_of(text.rpartition(":")[2])
    return float(text), precision_of(text)


# --- YouTube -----------------------------------------------------------------------------------------------------

def _youtube_text(message: dict) -> tuple[str, tuple[str, ...]]:
    parts, emotes = [], []
    for run in message.get("runs") or []:
        if "text" in run:
            parts.append(run["text"])
        elif "emoji" in run:
            emoji = run["emoji"]
            shortcuts = emoji.get("shortcuts") or []
            label = (shortcuts[0] if shortcuts else emoji.get("emojiId", "")) if emoji.get("isCustomEmoji") \
                else (emoji.get("emojiId") or (shortcuts[0] if shortcuts else ""))
            parts.append(label)
            emotes.append(label)
    return "".join(parts), tuple(emotes)


def parse_youtube(lines: Iterable[str]) -> tuple[list[RawMessage], Counter]:
    messages: list[RawMessage] = []
    skipped: Counter = Counter()
    for line in lines:
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            skipped["ligne_illisible"] += 1
            continue
        replay = entry.get("replayChatItemAction") if isinstance(entry, dict) else None
        if not isinstance(replay, dict):
            skipped["pas_une_action_de_replay"] += 1
            continue
        offset = replay.get("videoOffsetTimeMsec", entry.get("videoOffsetTimeMsec"))
        for action in replay.get("actions") or []:
            item = (action.get("addChatItemAction") or {}).get("item") or {}
            renderer = next((name for name in YOUTUBE_RENDERERS if name in item), None)
            if renderer is None:
                skipped["action_sans_message"] += 1
                continue
            body = item[renderer]
            if "message" not in body:
                skipped[f"{YOUTUBE_RENDERERS[renderer]}_sans_texte"] += 1
                continue
            if offset is None:
                skipped["sans_horodatage"] += 1
                continue
            text, emotes = _youtube_text(body["message"])
            name = (body.get("authorName") or {}).get("simpleText") or ""
            key = body.get("authorExternalChannelId") or name.lower()
            messages.append(RawMessage(t=int(offset) / 1000, precision=MIN_PRECISION_S, author_key=key,
                                       author_name=name, text=text, kind=YOUTUBE_RENDERERS[renderer],  # type: ignore[arg-type]
                                       emotes=emotes, source_id=body.get("id"), order=len(messages)))
    return messages, skipped


# --- Twitch ------------------------------------------------------------------------------------------------------

def parse_twitch(document: Any) -> tuple[list[RawMessage], Counter]:
    comments = document.get("comments") if isinstance(document, dict) else document
    if not isinstance(comments, list):
        raise ChatError("format Twitch attendu : une liste « comments » avec content_offset_seconds")
    messages: list[RawMessage] = []
    skipped: Counter = Counter()
    for comment in comments:
        try:
            t, precision = _time_value(comment.get("content_offset_seconds"))
        except (ValueError, AttributeError):
            skipped["sans_horodatage"] += 1
            continue
        commenter = comment.get("commenter") or {}
        name = commenter.get("display_name") or commenter.get("name") or ""
        key = str(commenter.get("_id") or commenter.get("id") or name.lower())
        message = comment.get("message") or {}
        fragments = message.get("fragments") or []
        text = message.get("body")
        if text is None:
            text = "".join(fragment.get("text", "") for fragment in fragments)
        emotes = tuple(f.get("text", "") for f in fragments if f.get("emoticon"))
        messages.append(RawMessage(t=t, precision=precision, author_key=key, author_name=name, text=text,
                                   kind="text", emotes=emotes, source_id=comment.get("_id") or comment.get("id"),
                                   order=len(messages)))
    return messages, skipped


# --- CSV et JSON génériques -------------------------------------------------------------------------------------

def _column(row: dict[str, Any], keys: Sequence[str]) -> str | None:
    lowered = {str(name).strip().lower(): name for name in row}
    return next((lowered[key] for key in keys if key in lowered), None)


def parse_rows(rows: Sequence[dict[str, Any]]) -> tuple[list[RawMessage], Counter]:
    if not rows:
        return [], Counter()
    columns = {kind: _column(rows[0], keys) for kind, keys in
               (("time", TIME_KEYS), ("author", AUTHOR_KEYS), ("text", TEXT_KEYS))}
    missing = [kind for kind, column in columns.items() if column is None]
    if missing:
        raise ChatError(f"colonnes introuvables : {', '.join(missing)} (temps : {', '.join(TIME_KEYS)} ; auteur : "
                        f"{', '.join(AUTHOR_KEYS)} ; texte : {', '.join(TEXT_KEYS)})")
    messages: list[RawMessage] = []
    skipped: Counter = Counter()
    for row in rows:
        try:
            t, precision = _time_value(row.get(columns["time"]))
        except ValueError:
            skipped["horodatage_illisible"] += 1
            continue
        text = row.get(columns["text"])
        if text is None:
            skipped["sans_texte"] += 1
            continue
        name = str(row.get(columns["author"]) or "")
        messages.append(RawMessage(t=t, precision=precision, author_key=name.lower(), author_name=name,
                                   text=str(text), kind="text", emotes=(), source_id=None, order=len(messages)))
    return messages, skipped


# --- Détection du format -----------------------------------------------------------------------------------------

def detect_format(path: Path, content: str) -> SourceFormat:
    if path.suffix.lower() == ".csv":
        return "csv"
    first = next((line for line in content.splitlines() if line.strip()), "")
    try:
        head = json.loads(first)
    except ValueError:
        head = None
    if isinstance(head, dict) and "replayChatItemAction" in head:
        return "youtube_live_chat"
    try:
        document = json.loads(content)
    except ValueError as exc:
        raise ChatError(f"{path.name} : format de chat non reconnu (ni replay YouTube, ni JSON, ni CSV)") from exc
    comments = document.get("comments") if isinstance(document, dict) else None
    if isinstance(comments, list) and (not comments or "content_offset_seconds" in comments[0]):
        return "twitch_comments"
    if isinstance(document, list):
        return "json"
    raise ChatError(f"{path.name} : JSON de chat non reconnu (liste de messages ou « comments » Twitch attendus)")


FORMAT_NAMES: dict[str, SourceFormat] = {"youtube": "youtube_live_chat", "twitch": "twitch_comments", "csv": "csv",
                                         "json": "json"}
PLATFORMS: dict[SourceFormat, Platform] = {"youtube_live_chat": "youtube", "twitch_comments": "twitch",
                                           "csv": "file", "json": "file"}


def parse_source(path: Path, fmt: str = "auto") -> tuple[SourceFormat, list[RawMessage], Counter]:
    if fmt not in FORMATS:
        raise ChatError(f"format inconnu : {fmt} (connus : {', '.join(FORMATS)})")
    content = path.read_text(encoding="utf-8-sig")
    source_format = detect_format(path, content) if fmt == "auto" else FORMAT_NAMES[fmt]
    if source_format == "youtube_live_chat":
        messages, skipped = parse_youtube(content.splitlines())
    elif source_format == "csv":
        messages, skipped = parse_rows(list(csv.DictReader(io.StringIO(content))))
    else:
        document = json.loads(content, parse_float=Decimal)
        if source_format == "twitch_comments":
            messages, skipped = parse_twitch(document)
        elif isinstance(document, list) and all(isinstance(row, dict) for row in document):
            messages, skipped = parse_rows(document)
        else:
            raise ChatError(f"{path.name} : liste de messages JSON attendue")
    return source_format, messages, skipped


# --- Anonymisation -----------------------------------------------------------------------------------------------

class AuthorTable:
    """Alias stables : `viewer_` + empreinte salée du compte. La table des vrais pseudos reste à part."""

    def __init__(self, path: Path, salt: str | None = None) -> None:
        self.path = path
        existing = read_json(path) if path.is_file() else None
        self.salt: str = existing["salt"] if existing else (salt or secrets.token_hex(16))
        self.authors: dict[str, dict[str, str]] = existing["authors"] if existing else {}

    def alias(self, platform: Platform, key: str, name: str) -> str:
        digest = hashlib.sha256(f"{self.salt}|{platform}|{key}".encode("utf-8")).hexdigest()
        alias = f"viewer_{digest[:10]}"
        known = self.authors.get(alias)
        if known and (known["platform"], known["key"]) != (platform, key):
            raise ChatError(f"collision d'alias {alias} : relancer l'import avec une nouvelle table")
        self.authors[alias] = {"platform": platform, "key": key, "name": name}
        return alias

    def save(self) -> None:
        write_json_atomic(self.path, {"note": "Table privée : vrais pseudos du chat. Ne jamais publier ni copier "
                                              "dans un plan ou un rendu.", "salt": self.salt,
                                      "authors": dict(sorted(self.authors.items()))})


# --- Import ------------------------------------------------------------------------------------------------------

def find_source(signals_dir: Path) -> Path | None:
    return next(iter(sorted(signals_dir.glob(YOUTUBE_GLOB))), None)


def _write_lines(path: Path, lines: Iterable[str]) -> None:
    temporary = path.with_name(f"{path.name}.tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        for line in lines:
            handle.write(line + "\n")
    os.replace(temporary, path)


def _opaque(source_id: str | None) -> str | None:
    """Empreinte de l'identifiant d'origine : il peut contenir l'identifiant du compte, on ne le recopie pas."""
    return hashlib.sha256(source_id.encode("utf-8")).hexdigest()[:16] if source_id else None


def build_messages(raw: Sequence[RawMessage], platform: Platform, duration: float,
                   table: AuthorTable) -> tuple[list[ChatMessage], Counter]:
    skipped: Counter = Counter()
    seen: set = set()
    kept: list[RawMessage] = []
    for message in sorted(raw, key=lambda m: (m.t, m.order)):
        if message.t < 0:
            skipped["avant_le_debut"] += 1
            continue
        if message.t > duration + END_TOLERANCE_S:
            skipped["apres_la_fin"] += 1
            continue
        identity = message.source_id or (message.t, message.author_key, message.text)
        if identity in seen:
            skipped["doublon"] += 1
            continue
        seen.add(identity)
        kept.append(message)
    messages = [ChatMessage(id=f"c_{index:06d}", t=round(m.t, 3), t_precision_s=m.precision,
                            author=table.alias(platform, m.author_key, m.author_name), text=m.text, kind=m.kind,
                            emotes=m.emotes, platform=platform, source_id=_opaque(m.source_id))
                for index, m in enumerate(kept, start=1)]
    return messages, skipped


def load_messages(signals_dir: Path) -> list[ChatMessage] | None:
    path = signals_dir / CHAT_FILE
    if not path.is_file():
        return None
    messages = []
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if line.strip():
                try:
                    messages.append(ChatMessage.model_validate_json(line))
                except ValueError as exc:
                    raise ChatError(f"{CHAT_FILE} ligne {number} invalide : relancer `clipper chat import` "
                                    f"({exc})") from exc
    return messages


def import_chat(project_dir: Path, source: Path | None = None, fmt: str = "auto",
                salt: str | None = None) -> ChatImportReport:
    project = load_project(project_dir)
    signals_dir = project_dir / "signals"
    signals_dir.mkdir(exist_ok=True)
    path = source or find_source(signals_dir)
    if path is None:
        raise ChatError("aucun chat à importer : donner --file, ou télécharger le chat YouTube du live avec "
                        "--fetch (téléchargement, à faire seulement avec accord)")
    if not path.is_file():
        raise ChatError(f"fichier de chat introuvable : {path}")
    source_format, raw, skipped = parse_source(path, fmt)
    platform = PLATFORMS[source_format]
    table = AuthorTable(signals_dir / AUTHOR_TABLE, salt)
    messages, dropped = build_messages(raw, platform, project.media.duration_s, table)
    skipped.update(dropped)
    _write_lines(signals_dir / CHAT_FILE, (m.model_dump_json() for m in messages))
    table.save()
    precision = Counter(f"{m.t_precision_s:g}" for m in messages)
    report = ChatImportReport(
        source_file=str(path), source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        source_format=source_format, platform=platform, duration_s=project.media.duration_s,
        messages=len(messages), authors=len({m.author for m in messages}),
        first_t=messages[0].t if messages else None, last_t=messages[-1].t if messages else None,
        precision_counts=dict(sorted(precision.items())), skipped=dict(sorted(skipped.items())),
        author_table=AUTHOR_TABLE)
    write_json_atomic(signals_dir / REPORT_FILE, report.model_dump(mode="json"))
    save_project(project_dir, with_stage(project, "chat_imported", {
        "format": source_format, "messages": len(messages), "authors": report.authors}))
    return report
