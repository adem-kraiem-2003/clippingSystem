import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from clipper.config import Settings
from clipper.edit_schema import EditPlan
from clipper.edit_store import analysis_file, archive_edit, canonical_hash, edit_file, raw_clip
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.probe import probe_media
from clipper.project import Project
from clipper.shots import ShotSpan, reframe_suggestion, scene_cuts, shot_spans
from clipper.tracking import Tracking
from clipper.vocab import (
    Animation,
    BrollLayout,
    CaptionPresetName,
    ClipType,
    Ease,
    Emotion,
    MomentKind,
    MusicVolume,
    OverlayPurpose,
    OverlayStyleName,
    Pace,
    PositionName,
    ProfileName,
    SfxCategory,
    SfxLevel,
    StrategyName,
    Transition,
    ZoomStrength,
)

FILLERS = frozenset({"um", "uh", "uhm", "er", "erm", "hmm", "mm", "mmm"})
START, END = "@start", "@end"
CENTER_REFRAME = {"layout": "center", "no_face": "center", "shots": []}
TRACK_REFRAME = {"layout": "track_face", "no_face": "hold", "shots": []}


class SpecError(Exception):
    pass


class _Closed(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class MomentSpec(_Closed):
    phrase: str
    kind: MomentKind
    note: str


class WordsCutSpec(_Closed):
    phrase: str
    reason: str
    transition: Transition = "cut"


class PauseCutSpec(_Closed):
    after: str
    keep_s: float = Field(ge=0, le=1.5)
    reason: str


class ZoomSpec(_Closed):
    at: str
    until: str | None = None
    strength: ZoomStrength
    ease: Ease
    reason: str


class HideSpec(_Closed):
    phrase: str
    reason: str


class CaptionsSpec(_Closed):
    preset: CaptionPresetName
    position: PositionName = "lower_middle"
    corrections: dict[str, str] = {}
    emphasis: tuple[str, ...] = ()
    green: tuple[str, ...] = ()
    red: tuple[str, ...] = ()
    neutral: tuple[str, ...] = ()
    hide: tuple[HideSpec, ...] = ()


class OverlaySpec(_Closed):
    text: str
    until: str
    at: str = START
    style: OverlayStyleName = "headline"
    position: PositionName = "top"
    animation: Animation = "pop"
    purpose: OverlayPurpose = "hook"


class BrollSpec(_Closed):
    at: str
    until: str
    reason: str
    layout: BrollLayout = "top_half"
    asset: str | None = None
    card_title: str | None = None
    card_subtitle: str = ""
    suggestion: str = ""

    @model_validator(mode="after")
    def _exactly_one_source(self) -> Self:
        if (self.asset is None) == (self.card_title is None):
            raise ValueError("B-roll : donner soit asset (fichier de la bibliothèque), soit card_title (carte générée)")
        return self


class MotionSpec(_Closed):
    """Motion du catalogue désignée par des phrases ; dans `params`, une clé `at` (phrase) devient une ancre de mot."""
    type: str = Field(pattern=r"^[a-z0-9_]+$")
    at: str
    until: str
    beat: str
    reason: str
    params: dict = {}
    sfx: Literal["auto", "on", "none"] = "auto"
    priority: int = Field(default=2, ge=1, le=3)
    confidence: float = Field(default=0.8, ge=0, le=1)


class SfxSpec(_Closed):
    at: str
    sound: SfxCategory
    reason: str
    level: SfxLevel = "subtle"
    variant: str | None = None


class MusicSpec(_Closed):
    track: str
    reason: str
    volume: MusicVolume = "low"
    ducking: bool = True
    offset_s: float = Field(default=0, ge=0)
    fade_in_s: float = Field(default=0.3, ge=0, le=5)
    fade_out_s: float = Field(default=0.6, ge=0, le=5)


class ClipSpec(_Closed):
    types: tuple[ClipType, ...]
    emotion: Emotion
    pace: Pace
    summary: str
    moments: tuple[MomentSpec, ...] = ()
    strategy: StrategyName
    profile: ProfileName
    reason: str
    start: str = START
    end: str = END
    payoff: tuple[str, str]
    pauses: tuple[float, float]
    pauses_reason: str
    cuts: tuple[WordsCutSpec, ...] = ()
    pause_cuts: tuple[PauseCutSpec, ...] = ()
    reframe: Literal["auto", "center", "track"] = "auto"
    zooms: tuple[ZoomSpec, ...] = ()
    captions: CaptionsSpec
    overlays: tuple[OverlaySpec, ...]
    broll: tuple[BrollSpec, ...] = ()
    motions: tuple[MotionSpec, ...] = ()
    sfx: tuple[SfxSpec, ...] = ()
    music: MusicSpec | None = None
    original: str | None = None
    added_value: str


class SpecFile(_Closed):
    clips: dict[str, ClipSpec]


def load_specs(path: Path) -> dict[str, ClipSpec]:
    try:
        return SpecFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))).clips
    except OSError as exc:
        raise SpecError(f"spécifications illisibles : {path} ({exc.strerror})") from exc
    except yaml.YAMLError as exc:
        raise SpecError(f"{path.name} : YAML invalide ({exc})") from exc
    except ValidationError as exc:
        raise SpecError(f"{path.name} : " + " ; ".join(
            f"{'.'.join(str(p) for p in err['loc'])} : {err['msg']}" for err in exc.errors())) from exc


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


class ClipWords:
    def __init__(self, clip_id: str, words: Sequence[dict]) -> None:
        self.clip_id = clip_id
        self.words = list(words)
        self.tokens = [_plain(w["word"]) for w in self.words]

    def find(self, phrase: str) -> tuple[int, int]:
        text, _, after = phrase.partition("@")
        minimum = float(after) if after else 0.0
        wanted = [token for token in (_plain(t) for t in text.split()) if token]
        for first in range(len(self.words)):
            if self.words[first]["start"] >= minimum - 0.05:
                last = self._match(first, wanted)
                if last is not None:
                    return first, last
        raise SpecError(f"{self.clip_id} : phrase introuvable « {phrase} »")

    def _match(self, first: int, wanted: Sequence[str]) -> int | None:
        index, matched = first, 0
        while matched < len(wanted) and index < len(self.words):
            token = self.tokens[index]
            if token == wanted[matched]:
                index, matched = index + 1, matched + 1
            elif index + 1 < len(self.words) and token + self.tokens[index + 1] == wanted[matched]:
                index, matched = index + 2, matched + 1
            elif token == "":
                index += 1
            else:
                return None
        return index - 1 if matched == len(wanted) else None

    def find_all(self, phrase: str) -> list[tuple[int, int]]:
        found, minimum = [], 0.0
        while True:
            try:
                first, last = self.find(f"{phrase}@{minimum}")
            except SpecError:
                return found
            found.append((first, last))
            minimum = self.words[last]["end"]

    def matches(self, phrase: str) -> list[tuple[int, int]]:
        if phrase.endswith("*"):
            return self.find_all(phrase[:-1])
        return [self.find(phrase)]

    def first_id(self, phrase: str) -> str:
        return self.words[self.find(phrase)[0]]["id"]

    def last_id(self, phrase: str) -> str:
        return self.words[self.find(phrase)[1]]["id"]

    def output_start(self, phrase: str) -> str:
        return phrase if phrase in (START, END) else self.first_id(phrase)

    def output_end(self, phrase: str) -> str:
        return phrase if phrase in (START, END) else self.last_id(phrase) + ":end"

    def raw_start(self, phrase: str) -> str:
        return self.words[0]["id"] if phrase == START else self.first_id(phrase)

    def raw_end(self, phrase: str) -> str:
        return self.words[-1]["id"] + ":end" if phrase == END else self.last_id(phrase) + ":end"

    def start_time(self, phrase: str) -> float:
        return 0.0 if phrase == START else self.words[self.find(phrase)[0]]["start"]

    def end_time(self, phrase: str, duration: float) -> float:
        return duration if phrase == END else self.words[self.find(phrase)[1]]["end"]


def _corrections_and_hides(words: ClipWords, spec: CaptionsSpec, first: float, last: float
                           ) -> tuple[dict[str, str], list[dict]]:
    corrections: dict[str, str] = {}
    hide: list[dict] = []
    for phrase, text in spec.corrections.items():
        parts = text.split("|")
        for start, end in words.matches(phrase):
            for offset, index in enumerate(range(start, end + 1)):
                word_id = words.words[index]["id"]
                if offset < len(parts) and parts[offset]:
                    corrections[word_id] = parts[offset]
                else:
                    hide.append({"start": word_id, "end": word_id, "reason": f"mot remplacé dans « {text} »"})
    for item in spec.hide:
        start, end = words.find(item.phrase)
        hide.append({"start": words.words[start]["id"], "end": words.words[end]["id"], "reason": item.reason})
    hide += [{"start": w["id"], "end": w["id"], "reason": "hésitation"}
             for index, w in enumerate(words.words)
             if words.tokens[index] in FILLERS and first - 0.01 <= w["start"] <= last]
    return corrections, hide


def _tones(words: ClipWords, spec: CaptionsSpec) -> dict[str, str]:
    """Couleur forcée de mots (vert, rouge ou neutre) ; les autres suivent le lexique de config/styles.yaml."""
    tones = {}
    for tone, phrases in (("green", spec.green), ("red", spec.red), ("none", spec.neutral)):
        for phrase in phrases:
            for start, end in words.matches(phrase):
                tones.update({words.words[i]["id"]: tone for i in range(start, end + 1)})
    return tones


def _emphasis(words: ClipWords, phrases: Sequence[str]) -> list[str]:
    return [words.words[i]["id"] for phrase in phrases for start, end in words.matches(phrase)
            for i in range(start, end + 1)]


def _cuts(words: ClipWords, spec: ClipSpec) -> list[dict]:
    cuts = []
    for cut in spec.cuts:
        start, end = words.find(cut.phrase)
        cuts.append({"type": "words", "start": words.words[start]["id"], "end": words.words[end]["id"],
                     "reason": cut.reason, "transition": cut.transition})
    cuts += [{"type": "pause", "after": words.last_id(p.after), "keep_s": p.keep_s, "reason": p.reason,
              "transition": "cut"} for p in spec.pause_cuts]
    return cuts


def _broll(words: ClipWords, items: Sequence[BrollSpec]) -> list[dict]:
    return [{"at": words.output_start(b.at), "until": words.output_end(b.until), "reason": b.reason,
             "suggestion": b.suggestion or b.asset or b.card_title,
             "source": ({"kind": "asset", "asset": b.asset} if b.asset
                        else {"kind": "card", "title": b.card_title, "subtitle": b.card_subtitle}),
             "layout": b.layout} for b in items]


def _anchored_params(words: ClipWords, value: Any) -> Any:
    """Remplace, à toute profondeur, une clé `at` écrite en phrase par l'identifiant de son premier mot."""
    if isinstance(value, dict):
        return {key: (words.output_start(item) if key == "at" and isinstance(item, str) and not item.startswith("w_")
                      else _anchored_params(words, item)) for key, item in value.items()}
    if isinstance(value, list):
        return [_anchored_params(words, item) for item in value]
    return value


def _motions(words: ClipWords, items: Sequence[MotionSpec]) -> list[dict]:
    return [{"type": m.type, "at": words.output_start(m.at), "until": words.output_end(m.until), "beat": m.beat,
             "params": _anchored_params(words, m.params), "sfx": m.sfx, "reason": m.reason, "priority": m.priority,
             "confidence": m.confidence} for m in items]


def _sfx(words: ClipWords, items: Sequence[SfxSpec]) -> list[dict]:
    return [{"at": words.output_start(s.at), "sound": s.sound, "variant": s.variant, "level": s.level,
             "reason": s.reason} for s in items]


def _music(music: MusicSpec | None) -> dict:
    if music is None:
        return {"enabled": False, "reason": "audio du podcast seul"}
    return {"enabled": True, "track": music.track, "volume": music.volume, "offset_s": music.offset_s,
            "ducking": music.ducking, "fade_in_s": music.fade_in_s, "fade_out_s": music.fade_out_s,
            "reason": music.reason}


def _reframe(spec: ClipSpec, spans: Sequence[ShotSpan] | None, first: float, last: float, fps: float) -> dict:
    if spec.reframe == "track":
        return dict(TRACK_REFRAME)
    if spec.reframe == "center" or spans is None:
        return dict(CENTER_REFRAME)
    kept = [s for s in spans if s.end > first + 0.15 and s.start < last - 0.15]
    return reframe_suggestion(kept, fps)


def build_plan(clip_id: str, spec: ClipSpec, words: Sequence[dict], duration: float,
               spans: Sequence[ShotSpan] | None, fps: float, project: Project | None = None) -> dict[str, Any]:
    clip = ClipWords(clip_id, words)
    first, last = clip.start_time(spec.start), clip.end_time(spec.end, duration)
    corrections, hide = _corrections_and_hides(clip, spec.captions, first, last)
    tighten, keep = spec.pauses
    original = spec.original or (f"Extrait du podcast « {project.source.title} » ; droits : {project.rights.status}"
                                 if project else "Extrait de la source du projet")
    plan = {
        "schema_version": 1, "clip_id": clip_id,
        "analysis": {"types": list(spec.types), "emotion": spec.emotion, "pace": spec.pace, "summary": spec.summary,
                     "moments": [{"at": clip.first_id(m.phrase), "kind": m.kind, "note": m.note}
                                 for m in spec.moments]},
        "style": {"strategy": spec.strategy, "profile": spec.profile, "reason": spec.reason},
        "structure": {"start": clip.raw_start(spec.start), "end": clip.raw_end(spec.end), "teaser": None,
                      "payoff": {"start": clip.raw_start(spec.payoff[0]), "end": clip.raw_end(spec.payoff[1])},
                      "ending": {"type": "cut", "duration_s": 0}},
        "cuts": _cuts(clip, spec),
        "pauses": {"tighten_over_s": tighten, "keep_s": keep, "keep_after": [], "reason": spec.pauses_reason},
        "reframe": _reframe(spec, spans, first, last, fps),
        "zooms": [{"at": clip.output_start(z.at), "until": None if z.until is None else clip.output_end(z.until),
                   "strength": z.strength, "ease": z.ease, "reason": z.reason} for z in spec.zooms],
        "captions": {"enabled": True, "preset": spec.captions.preset, "position": spec.captions.position,
                     "emphasis": _emphasis(clip, spec.captions.emphasis), "hide": hide, "corrections": corrections,
                     "tones": _tones(clip, spec.captions)},
        "text_overlays": [{"text": o.text, "at": clip.output_start(o.at), "until": clip.output_end(o.until),
                           "style": o.style, "position": o.position, "animation": o.animation,
                           "purpose": o.purpose} for o in spec.overlays],
        "broll": _broll(clip, spec.broll), "sfx": _sfx(clip, spec.sfx), "music": _music(spec.music),
        **({"motions": _motions(clip, spec.motions)} if spec.motions else {}),
        "audio": {"noise_reduction": "none", "normalize": True},
        "graphics": {"progress_bar": False},
        "transformation": {"original": original, "added_value": spec.added_value},
    }
    EditPlan.model_validate(plan)
    return plan


def _spans_for(project_dir: Path, clip_id: str, duration: float, settings: Settings, toolchain: Toolchain
               ) -> list[ShotSpan]:
    tracking_path = analysis_file(project_dir, clip_id, ".tracking.json")
    if not tracking_path.is_file():
        raise SpecError(f"{clip_id} : suivi du visage absent (lancer `clipper edit prepare`)")
    shots = settings.pipeline.edit.shots
    cuts = scene_cuts(toolchain.ffmpeg, raw_clip(project_dir, clip_id), shots.scene_threshold)
    return shot_spans(Tracking.model_validate(read_json(tracking_path)).samples, duration, cuts, shots)


def build_project(project_dir: Path, specs: dict[str, ClipSpec], clip_ids: Sequence[str], settings: Settings,
                  toolchain: Toolchain, project: Project | None, force: bool) -> list[Path]:
    written = []
    for clip_id in clip_ids:
        if clip_id not in specs:
            raise SpecError(f"{clip_id} : pas de spécification")
        words = read_json(project_dir / "clips_raw" / f"{clip_id}_words.json")
        media = probe_media(toolchain.ffprobe, raw_clip(project_dir, clip_id))
        spans = None if specs[clip_id].reframe in ("center", "track") else _spans_for(
            project_dir, clip_id, media.duration_s, settings, toolchain)
        plan = build_plan(clip_id, specs[clip_id], words, media.duration_s, spans, media.fps, project)
        path = edit_file(project_dir, clip_id)
        previous = read_json(path) if path.is_file() else None
        if previous is not None and previous != plan:
            if not force:
                raise SpecError(f"{clip_id} : un plan d'édition existe déjà et diffère (--force pour le remplacer, "
                                "l'ancien est archivé dans edit/history/)")
            archive_edit(project_dir, clip_id, previous, canonical_hash(previous))
        write_json_atomic(path, plan)
        written.append(path)
    return written
