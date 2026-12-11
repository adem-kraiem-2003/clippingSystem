"""Censure des mots interdits (profil GTA) : bip ou silence au son, mot masqué à l'écran.

Deux listes dans config/gta.yaml (section `censor`) :
- `audio` : insultes visant un groupe et gros mots ; le son est coupé (bip ou silence) **et** le mot est masqué dans
  les sous-titres ;
- `captions` : mots masqués dans les sous-titres seulement, le son reste (vide par défaut).
Les instants viennent des mots Whisper (à environ 0,1 s près), d'où une marge autour de chaque mot. Le mot masqué
garde sa première lettre et sa ponctuation (« n****, »), pour rester lisible sans être affiché.
"""
import re
from collections.abc import Sequence

import numpy as np

from clipper.gta_config import CensorConfig
from clipper.render_models import CaptionSpec, CensorSettings, CensorSpan
from clipper.timeline import Timeline, map_source_time, map_source_time_forward

WORD = re.compile(r"[^a-z0-9']")
# Deux coupures plus proches que ceci n'en font qu'une : sinon un éclat de voix passe entre deux bips (et le bip
# bégaie).
MERGE_GAP_S = 0.15


def plain(text: str) -> str:
    return WORD.sub("", text.lower().replace("’", "'"))


def matches(patterns: Sequence[str], text: str) -> bool:
    word = plain(text)
    return bool(word) and any(re.fullmatch(p, word) for p in patterns)


def mask(text: str) -> str:
    """« nigga, » → « n****, » : première lettre gardée, le reste en étoiles, ponctuation intacte."""
    match = re.search(r"[A-Za-z][A-Za-z']*", text)
    if not match:
        return text
    word = match.group(0)
    return text[:match.start()] + word[0] + "*" * (len(word) - 1) + text[match.end():]


def _output_time(seconds: Sequence[float], timeline: Timeline) -> float | None:
    for t in seconds:
        out = map_source_time(t, timeline)
        if out is not None:
            return out
    return None


def _output_time_backward(seconds: float, timeline: Timeline) -> float | None:
    """Instant gardé le plus proche avant `seconds` (fin du dernier passage gardé qui le précède)."""
    earlier = [s for s in timeline.segments if s.kind == "main" and s.src_end < seconds]
    return max(earlier, key=lambda s: s.src_end).out_end if earlier else None


def _merged(spans: Sequence[CensorSpan]) -> list[CensorSpan]:
    out: list[CensorSpan] = []
    for span in sorted(spans, key=lambda s: s.start):
        if out and span.start <= out[-1].end + MERGE_GAP_S:
            out[-1] = out[-1].model_copy(update={"end": round(max(out[-1].end, span.end), 3)})
        else:
            out.append(span)
    return out


def censor_spans(words: Sequence[dict], timeline: Timeline, config: CensorConfig) -> list[CensorSpan]:
    """Mots de la liste `audio`, reportés dans le temps du clip monté (un mot coupé au montage est ignoré)."""
    spans: list[CensorSpan] = []
    for word in words:
        if not matches(config.audio, word["word"]):
            continue
        # Whisper donne parfois au mot une durée trop courte (0,1 s pour un mot de 0,3 s) : marge, puis durée minimale
        # centrée sur le mot.
        middle, half = (word["start"] + word["end"]) / 2, config.min_span_s / 2
        first = min(word["start"] - config.pad_s, middle - half)
        last = max(word["end"] + config.pad_s, middle + half)
        start = _output_time((first, word["start"] - config.pad_s, word["start"]), timeline)
        end = _output_time((last, word["end"] + config.pad_s, word["end"]), timeline)
        # Bord du mot dans une coupe (Whisper se trompe d'environ 0,1 s, parfois plus) : se caler sur le premier
        # instant gardé après le début, ou le dernier avant la fin ; un mot entièrement coupé reste ignoré.
        if start is None:
            start = map_source_time_forward(word["start"], timeline)
        if end is None:
            end = _output_time_backward(word["end"], timeline)
        if start is None or end is None or end <= start:
            continue
        spans.append(CensorSpan(word_id=word["id"], start=round(start, 3), end=round(end, 3), mode=config.mode))
    return _merged(spans)


def cover_caption_words(spans: Sequence[CensorSpan], captions: CaptionSpec, config: CensorConfig,
                        duration: float) -> list[CensorSpan]:
    """Filet de sécurité : tout mot de la liste `audio` encore présent dans les sous-titres (temps du clip monté) est
    couvert par une coupure, même si ses instants Whisper n'ont pas pu être reportés."""
    added = list(spans)
    for event in captions.events:
        for word in event.words:
            if not matches(config.audio, word.text):
                continue
            if any(s.start < word.end and s.end > word.start for s in added):
                continue
            middle, half = (word.start + word.end) / 2, config.min_span_s / 2
            start = max(0.0, min(word.start - config.pad_s, middle - half))
            end = min(duration, max(word.end + config.pad_s, middle + half))
            if end > start:
                added.append(CensorSpan(word_id=word.id, start=round(start, 3), end=round(end, 3), mode=config.mode))
    return _merged(added)


def masked_captions(captions: CaptionSpec, config: CensorConfig) -> tuple[CaptionSpec, list[str]]:
    patterns = (*config.audio, *config.captions)
    masked: list[str] = []
    events = []
    for event in captions.events:
        words = []
        for word in event.words:
            if matches(patterns, word.text):
                masked.append(word.id)
                word = word.model_copy(update={"text": mask(word.text)})
            words.append(word)
        events.append(event.model_copy(update={"words": tuple(words)}))
    return captions.model_copy(update={"events": tuple(events)}), masked


def settings_of(config: CensorConfig) -> CensorSettings:
    return CensorSettings(fade_ms=config.fade_ms, bleep_hz=config.bleep_hz, bleep_gain_db=config.bleep_gain_db)


def apply_censor(samples: np.ndarray, spans: Sequence[CensorSpan], sample_rate: int, settings: CensorSettings,
                 level_db: float) -> np.ndarray:
    """Coupe la piste (voix et jeu) sur chaque intervalle, avec de courts fondus ; ajoute un bip si demandé."""
    out = samples.astype(np.float32, copy=True)
    fade = max(1, int(settings.fade_ms / 1000 * sample_rate))
    amplitude = float(10 ** ((level_db + settings.bleep_gain_db) / 20) * np.sqrt(2))
    for span in spans:
        a, b = max(0, int(span.start * sample_rate)), min(len(out), int(span.end * sample_rate))
        if b <= a:
            continue
        length = b - a
        envelope = np.ones(length, np.float32)
        ramp = min(fade, length // 2)
        if ramp:
            envelope[:ramp] = np.linspace(1, 0, ramp)
            envelope[-ramp:] = np.linspace(0, 1, ramp)
            envelope[ramp:length - ramp] = 0
        else:
            envelope[:] = 0
        out[a:b] *= envelope[:, None] if out.ndim == 2 else envelope
        if span.mode == "bleep":
            t = np.arange(length) / sample_rate
            tone = (amplitude * np.sin(2 * np.pi * settings.bleep_hz * t) * (1 - envelope)).astype(np.float32)
            out[a:b] += tone[:, None] if out.ndim == 2 else tone
    return out
