"""Montage serré d'un clip : pauses retirées, faux départs enlevés, ouverture à froid, à partir des mots alignés."""
import json
import subprocess
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
MAX_PAUSE = 0.2
PAD_IN, PAD_OUT = 0.05, 0.07
TAIL_S = 0.3
AUDIO_FADE_S = 0.008
JOINERS = "-,.&'"
JOIN_GAP_S = 0.4


class Montage(NamedTuple):
    segments: list      # (début, fin) dans le master, dans l'ordre du montage
    words: list         # mots en temps monté
    duration: float


def inside(at: float, ranges: list) -> bool:
    return any(r[0] <= at < r[1] for r in ranges)


def joined(words: list) -> list:
    """Whisper coupe certains mots en deux (« 1 ,000 », « drive -thru », « M &Ms ») : on les recolle pour l'affichage."""
    out = []
    for word in words:
        if out and word["text"][0] in JOINERS and len(word["text"]) > 1 and word["start"] - out[-1]["end"] < JOIN_GAP_S:
            out[-1] = {**out[-1], "text": out[-1]["text"] + word["text"], "end": word["end"]}
        else:
            out.append(dict(word))
    return out


def source_words(start: float, end: float, fixes: dict = None) -> list:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    fixes = fixes or {}
    inside_words = joined([w for w in words if start <= w["start"] < end])
    return [{**w, "text": fixes.get(round(w["start"], 2), w["text"])} for w in inside_words]


def spans(words: list, removed: list, holds: list) -> list:
    """Plages à garder : deux mots voisins restent ensemble si la pause est courte et si rien n'a été retiré entre eux."""
    found, current, broken = [], None, False
    for word in words:
        if inside(word["start"], removed):
            broken = True
            continue
        if current and not broken and word["start"] - current[1] <= MAX_PAUSE:
            current = (current[0], word["end"])
        else:
            if current:
                found.append(current)
            current = (word["start"], word["end"])
        broken = False
    if current:
        found.append(current)
    padded = [(a - PAD_IN, b + PAD_OUT) for a, b in found]
    return [(a, next((h[1] for h in holds if h[0] - MAX_PAUSE <= b <= h[1]), b)) for a, b in padded]


def build_montage(card: dict) -> Montage:
    start, end = card["source"]
    removed, holds = card.get("retirer", []), card.get("tenir", [])
    words = source_words(start, end, card.get("corriger"))
    opening = card.get("ouverture")
    segments = spans([w for w in words if opening[0] <= w["start"] < opening[1]], removed, []) if opening else []
    main = spans(words, removed, holds)
    main[-1] = (main[-1][0], min(main[-1][1] + TAIL_S, end))
    segments += main
    timed, cursor = [], 0.0
    for a, b in segments:
        for word in words:
            if a <= word["start"] < b and not inside(word["start"], removed) and word["text"]:      # texte corrigé en vide : le son reste, le mot n'est plus affiché
                timed.append({"text": word["text"], "start": word["start"] - a + cursor, "end": min(word["end"], b) - a + cursor,
                              "source": word["start"]})
        cursor += b - a
    return Montage(segments, timed, cursor + card.get("queue", 0))


def render_voice(master: Path, segments: list, target: Path, tail: float = 0.0) -> None:
    origin = max(min(a for a, _b in segments) - 1, 0)
    length = max(b for _a, b in segments) - origin + 1
    chains, labels = [], ""
    for i, (a, b) in enumerate(segments):
        fade_at = b - a - AUDIO_FADE_S
        chains.append(f"[0:a]atrim={a - origin:.4f}:{b - origin:.4f},asetpts=PTS-STARTPTS,afade=t=in:d={AUDIO_FADE_S},"
                      f"afade=t=out:st={fade_at:.4f}:d={AUDIO_FADE_S}[a{i}]")
        labels += f"[a{i}]"
    graph = ";".join(chains) + f";{labels}concat=n={len(segments)}:v=0:a=1[cat];[cat]apad=pad_dur={tail:.3f}[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{origin:.3f}", "-t", f"{length:.3f}", "-i", str(master), "-vn",
                    "-filter_complex", graph, "-map", "[out]", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(target)], check=True)
