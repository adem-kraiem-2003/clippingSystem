import math
import re
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import numpy as np

from clipper.assets import AssetError, Library, asset_problems, find_broll, find_music, find_sfx
from clipper.camera import subject_path
from clipper.campaign_check import CampaignContext, check_campaign
from clipper.captions import caption_words, chunk_captions
from clipper.config import Settings
from clipper.edit_schema import Captions, EditPlan
from clipper.motion_face import FaceAt, face_locator
from clipper.motion_plan import half_windows, resolve_motions
from clipper.render_models import (
    AssetUse,
    AudioSpec,
    BrollSpec,
    CaptionEventSpec,
    CaptionSpec,
    CaptionWordSpec,
    CardSpec,
    EndingSpec,
    LayoutSpan,
    MissingBrollSpec,
    MotionSpec,
    MusicSpec,
    OverlaySpec,
    RenderPlan,
    SfxSpec,
    ZoomSpec,
)
from clipper.sfx_cues import motion_cues, music_dips, place_cues, thin
from clipper.styles import Strategy
from clipper.text_fidelity import MIN_IMAGE_S, OVERLAY_REUSE_S, check_texts, motion_texts
from clipper.timeline import (
    MappedWord,
    Timeline,
    TimelineError,
    build_timeline,
    map_source_time,
    map_source_time_forward,
    map_words,
    output_frame_sources,
    source_time,
)
from clipper.tones import tone_of
from clipper.tracking import TrackingSample

LAYOUT_LABELS = {"track_face": "suivi du visage", "center": "cadrage centré", "fit_blur": "image entière sur fond flou"}
FALLBACK_REASON = "repli déclaré : pas de visage détecté"
EDITORIAL_PURPOSES = ("context", "commentary", "stat", "question")
DUPLICATE_MIN_WORDS = 3
SOUND_REUSE_GAP_S = 10.0
EPSILON = 1e-6


class ResolveError(Exception):
    def __init__(self, messages: Sequence[str]) -> None:
        self.messages = list(messages)
        super().__init__(" ; ".join(self.messages))


class ClipContext(NamedTuple):
    clip_id: str
    source: Path
    width: int
    height: int
    fps: float
    duration: float
    words: list[dict]
    gaps: list[tuple[float, float]]
    samples: tuple[TrackingSample, ...] | None


class _Anchors:
    def __init__(self, words: Sequence[dict], mapped: Sequence[MappedWord], timeline: Timeline,
                 clip_duration: float, errors: list[str]) -> None:
        self._words = {w["id"]: w for w in words}
        self._kept = {m.id: m for m in mapped if m.kind == "main"}
        self._timeline = timeline
        self._duration = clip_duration
        self._errors = errors

    def output(self, anchor: str, label: str, forward: bool = False) -> float | None:
        if anchor == "@start":
            return 0.0
        if anchor == "@end":
            return self._timeline.duration
        word_id, _, edge = anchor.partition(":")
        if word_id in self._kept:
            kept = self._kept[word_id]
            return kept.end if edge == "end" else kept.start
        try:
            seconds = source_time(anchor, self._words, self._duration)
        except TimelineError as exc:
            self._errors.extend(f"{label} : {m}" for m in exc.messages)
            return None
        moment = map_source_time(seconds, self._timeline)
        if moment is None and forward:
            return map_source_time_forward(seconds, self._timeline)
        if moment is None:
            self._errors.append(f"{label} : l'ancre {anchor} tombe dans une partie coupée du clip")
        return moment

    def exists(self, anchor: str, label: str) -> None:
        if anchor.startswith("w_") and anchor.partition(":")[0] not in self._words:
            self._errors.append(f"{label} : mot inconnu {anchor}")


def _cut_word_ids(plan: EditPlan, words: Sequence[dict]) -> frozenset[str]:
    index = {w["id"]: i for i, w in enumerate(words)}
    ids: set[str] = set()
    for cut in plan.cuts:
        if cut.type == "words" and cut.start in index and cut.end in index:
            ids.update(w["id"] for w in words[index[cut.start]:index[cut.end] + 1])
    return frozenset(ids)


def _allowed_count(per_minute: float, duration: float) -> int:
    if per_minute <= 0:
        return 0
    return max(1, math.floor(per_minute * duration / 60 + EPSILON))


def _asset_use(asset, directory: Path) -> AssetUse:
    return AssetUse(asset_id=asset.id, file=str(directory / asset.file), license=asset.license, source=asset.source,
                    attribution=asset.attribution)


def _layout_codes(plan: EditPlan, anchors: _Anchors, ctx: ClipContext, timeline: Timeline, settings: Settings,
                  errors: list[str]) -> list[LayoutSpan]:
    points = [(0.0, plan.reframe.layout, "cadrage de base")]
    points += [(t, shot.layout, shot.reason) for shot in plan.reframe.shots
               if (t := anchors.output(shot.at, "reframe.shots", forward=True)) is not None]
    points.sort(key=lambda p: p[0])
    spans = [LayoutSpan(start=start, end=(points[i + 1][0] if i + 1 < len(points) else timeline.duration),
                        layout=layout, reason=reason) for i, (start, layout, reason) in enumerate(points)]
    spans = [s for s in spans if s.end - s.start > EPSILON]
    uses_face = any(s.layout == "track_face" for s in spans)
    if uses_face and ctx.samples is None:
        errors.append("suivi du visage absent : lancer `clipper edit prepare` avant de valider")
        return spans
    if not uses_face or plan.reframe.no_face != "fit_blur":
        return spans
    return _with_fallback(spans, ctx, timeline, settings)


def _missing_faces(ctx: ClipContext, timeline: Timeline, settings: Settings) -> np.ndarray:
    config = settings.pipeline.edit.tracking
    path = subject_path(ctx.samples, round(ctx.duration * ctx.fps), ctx.fps, config, "hold")
    _, source = output_frame_sources(timeline)
    frames = np.clip(np.round(source * ctx.fps).astype(int), 0, len(path.missing) - 1)
    return path.missing[frames]


def _subject_share(ctx: ClipContext, timeline: Timeline, settings: Settings,
                   visuals: Sequence[CardSpec | BrollSpec]) -> float:
    shown = ~_missing_faces(ctx, timeline, settings)
    times = np.arange(len(shown)) / timeline.fps
    for visual in visuals:
        if visual.layout == "full":
            shown &= ~((times >= visual.start - EPSILON) & (times < visual.end - EPSILON))
    return float(shown.mean())


def _measured_share(campaign: CampaignContext, ctx: ClipContext, timeline: Timeline, settings: Settings,
                    visuals: Sequence[CardSpec | BrollSpec]) -> float | None:
    if campaign.campaign.subject is None or ctx.samples is None:
        return None
    return _subject_share(ctx, timeline, settings, visuals)


def _with_fallback(spans: Sequence[LayoutSpan], ctx: ClipContext, timeline: Timeline, settings: Settings
                   ) -> list[LayoutSpan]:
    config = settings.pipeline.edit.tracking
    missing = _missing_faces(ctx, timeline, settings)
    times = np.arange(len(missing)) / timeline.fps
    labels = []
    for t, is_missing in zip(times.tolist(), missing.tolist()):
        span = next(s for s in spans if s.start - EPSILON <= t < s.end + EPSILON)
        fallback = span.layout == "track_face" and is_missing
        labels.append(("fit_blur", FALLBACK_REASON) if fallback else (span.layout, span.reason))
    return _compress(labels, times, timeline.duration, config.no_face_min_s)


def _compress(labels: Sequence[tuple[str, str]], times: np.ndarray, duration: float, min_span_s: float
              ) -> list[LayoutSpan]:
    runs: list[list] = []
    for label, t in zip(labels, times.tolist()):
        if runs and runs[-1][0] == label:
            continue
        runs.append([label, t])
    spans = []
    for i, (label, start) in enumerate(runs):
        end = runs[i + 1][1] if i + 1 < len(runs) else duration
        short_fallback = label[1] == FALLBACK_REASON and end - start < min_span_s and spans
        if short_fallback:
            spans[-1] = spans[-1].model_copy(update={"end": end})
        elif spans and spans[-1].layout == label[0] and spans[-1].reason == label[1]:
            spans[-1] = spans[-1].model_copy(update={"end": end})
        else:
            spans.append(LayoutSpan(start=start, end=end, layout=label[0], reason=label[1]))
    return spans


def _zooms(plan: EditPlan, anchors: _Anchors, strategy: Strategy, settings: Settings, duration: float,
           errors: list[str]) -> list[ZoomSpec]:
    style = settings.styles.zoom
    zooms = []
    for zoom in plan.zooms:
        start = anchors.output(zoom.at, "zoom")
        until = anchors.output(zoom.until, "zoom") if zoom.until else None
        if start is None or (zoom.until and until is None):
            continue
        peak_start = start + style.ease_s[zoom.ease]
        peak_end = max(peak_start, until if until is not None else start + style.hold_s)
        end = min(peak_end + style.return_s, duration)
        zooms.append(ZoomSpec(start=start, peak_start=min(peak_start, end), peak_end=min(peak_end, end), end=end,
                              factor=style.strengths[zoom.strength], reason=zoom.reason))
    zooms.sort(key=lambda z: z.start)
    for earlier, later in zip(zooms, zooms[1:]):
        gap = later.start - earlier.start
        if gap < max(style.hard_min_spacing_s, strategy.zoom_min_spacing_s):
            errors.append(f"zooms trop rapprochés ({gap:.1f} s) : la stratégie {plan.style.strategy} demande au "
                          f"moins {strategy.zoom_min_spacing_s:.1f} s entre deux zooms")
    allowed = _allowed_count(strategy.max_zooms_per_min, duration)
    if len(zooms) > allowed:
        errors.append(f"{len(zooms)} zooms : la stratégie {plan.style.strategy} en autorise {allowed} ici")
    return zooms


def _transitions(timeline: Timeline, plan: EditPlan, strategy: Strategy, errors: list[str]
                 ) -> tuple[tuple[int, ...], tuple[float, ...]]:
    for segment in timeline.segments:
        if segment.transition not in strategy.transitions:
            errors.append(f"transition « {segment.transition} » non autorisée par la stratégie "
                          f"{plan.style.strategy} ({', '.join(strategy.transitions)})")
    punch = tuple(i for i, s in enumerate(timeline.segments) if s.transition == "punch_in")
    flashes = tuple(s.out_start for s in timeline.segments if s.transition == "flash")
    return punch, flashes


def _word_range(start: str, end: str, index: dict[str, int], words: Sequence[dict], label: str,
                errors: list[str]) -> set[str]:
    if start not in index or end not in index or index[start] > index[end]:
        errors.append(f"{label} : plage de mots invalide {start}-{end}")
        return set()
    return {w["id"] for w in words[index[start]:index[end] + 1]}


def _tones(mapped: Sequence[MappedWord], captions: Captions, settings: Settings) -> dict[str, str]:
    """Ton de chaque mot : le lexique de config/styles.yaml, puis les choix du plan (green, red ou none)."""
    tones = {}
    for word in mapped:
        tone = tone_of(captions.corrections.get(word.id, word.text), settings.styles.tones)
        if tone is not None:
            tones[word.id] = tone
    return {**tones, **captions.tones}


def _captions(plan: EditPlan, mapped: Sequence[MappedWord], ctx: ClipContext, strategy: Strategy,
              settings: Settings, duration: float, errors: list[str], warnings: list[str]) -> CaptionSpec:
    captions = plan.captions
    if captions.preset not in strategy.caption_presets:
        errors.append(f"sous-titres « {captions.preset} » non prévus par la stratégie {plan.style.strategy} "
                      f"({', '.join(strategy.caption_presets)})")
    index = {w["id"]: i for i, w in enumerate(ctx.words)}
    hidden = set().union(*[_word_range(h.start, h.end, index, ctx.words, "captions.hide", errors)
                           for h in captions.hide]) if captions.hide else set()
    unknown = sorted({*captions.emphasis, *captions.corrections, *captions.tones} - set(index))
    if unknown:
        errors.append(f"sous-titres : mot(s) inconnu(s) {unknown}")
    kept = {m.id for m in mapped}
    dropped = sorted(set(captions.emphasis) - kept)
    if dropped:
        warnings.append(f"mots mis en avant mais coupés du montage : {dropped}")
    if not captions.enabled:
        return CaptionSpec(enabled=False, preset=captions.preset, position=captions.position, events=())
    preset = settings.styles.caption_presets[captions.preset]
    tones = _tones(mapped, captions, settings) if preset.tones else None
    words = caption_words(mapped, dict(captions.corrections), hidden, set(captions.emphasis), tones)
    events = chunk_captions(words, preset, settings.pipeline.edit.captions)
    return CaptionSpec(enabled=True, preset=captions.preset, position=captions.position, events=tuple(
        CaptionEventSpec(start=e.start, end=min(e.end, duration), words=tuple(
            CaptionWordSpec(id=w.id, text=w.text, start=w.start, end=w.end, emphasized=w.emphasized, tone=w.tone)
            for w in e.words)) for e in events))


def _heard_words(plan: EditPlan, mapped: Sequence[MappedWord], ctx: ClipContext) -> list[MappedWord]:
    """La parole telle que les sous-titres l'affichent : corrections appliquées, mots masqués retirés."""
    captions = plan.captions
    index = {w["id"]: i for i, w in enumerate(ctx.words)}
    hidden = set().union(*[_word_range(h.start, h.end, index, ctx.words, "captions.hide", [])
                           for h in captions.hide]) if captions.hide else set()
    return [m._replace(text=captions.corrections.get(m.id, m.text)) for m in mapped if m.id not in hidden]


def _normalised_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def _overlays(plan: EditPlan, anchors: _Anchors, strategy: Strategy, settings: Settings,
              mapped: Sequence[MappedWord], errors: list[str], warnings: list[str]) -> list[OverlaySpec]:
    if len(plan.text_overlays) > strategy.max_overlays:
        errors.append(f"{len(plan.text_overlays)} textes à l'écran : la stratégie {plan.style.strategy} en "
                      f"autorise {strategy.max_overlays}")
    overlays = []
    for overlay in plan.text_overlays:
        style = settings.styles.overlay_styles[overlay.style]
        if len(overlay.text) > style.max_chars:
            errors.append(f"texte « {overlay.text[:30]}… » : {len(overlay.text)} caractères, le style "
                          f"{overlay.style} en autorise {style.max_chars}")
        if plan.captions.enabled and overlay.position == plan.captions.position:
            errors.append(f"texte « {overlay.text[:30]} » placé au même endroit que les sous-titres")
        start, end = anchors.output(overlay.at, "texte"), anchors.output(overlay.until, "texte")
        if start is None or end is None:
            continue
        if end - start <= EPSILON:
            errors.append(f"texte « {overlay.text[:30]} » : fin avant le début")
            continue
        spoken = {w for m in mapped if m.start < end and m.end > start for w in _normalised_words(m.text)}
        written = _normalised_words(overlay.text)
        if len(written) >= DUPLICATE_MIN_WORDS and set(written) <= spoken:
            warnings.append(f"texte « {overlay.text[:30]} » : répète les sous-titres au lieu d'apporter une info")
        overlays.append(OverlaySpec(text=overlay.text, start=start, end=end, style=overlay.style,
                                    position=overlay.position, animation=overlay.animation, purpose=overlay.purpose))
    ordered = sorted(overlays, key=lambda o: (o.position, o.start))
    for first, second in zip(ordered, ordered[1:]):
        if first.position == second.position and second.start < first.end - EPSILON:
            errors.append(f"textes « {first.text[:20]} » et « {second.text[:20]} » superposés en {first.position}")
    return overlays


def _broll(plan: EditPlan, anchors: _Anchors, settings: Settings, library: Library, heard: Sequence[MappedWord],
           errors: list[str], warnings: list[str]
           ) -> tuple[list[CardSpec], list[BrollSpec], list[MissingBrollSpec]]:
    cards, items, missing = [], [], []
    overlay_uses: list[tuple[str, float, float]] = []
    card_style = settings.styles.card
    for broll in plan.broll:
        start, end = anchors.output(broll.at, "broll"), anchors.output(broll.until, "broll")
        if start is None or end is None:
            continue
        if end - start <= EPSILON:
            errors.append(f"B-roll « {broll.suggestion[:30]} » : fin avant le début")
            continue
        source = broll.source
        display = end - start
        spoken = " ".join(m.text for m in heard if m.start < end and m.end > start)
        if source.kind == "card":
            if broll.layout == "overlay":
                errors.append(f"carte « {source.title[:30]} » : le layout overlay est réservé aux vidéos d'effet")
            if len(source.title) > card_style.max_title_chars or len(source.subtitle) > card_style.max_subtitle_chars:
                errors.append(f"carte « {source.title[:30]} » : texte trop long")
            problems, notes = check_texts(f"carte « {source.title[:24]} »", [source.title, source.subtitle],
                                          [spoken], broll.paraphrase)
            errors += problems
            warnings += notes
            if display < MIN_IMAGE_S - EPSILON:
                message = (f"carte « {source.title[:24]} » : {display:.1f} s affichées, une image fixe reste au "
                           f"moins {MIN_IMAGE_S:g} s (exception : « allow_short » avec justification)")
                (warnings if broll.allow_short else errors).append(message)
            cards.append(CardSpec(start=start, end=end, title=source.title, subtitle=source.subtitle,
                                  layout=broll.layout, reason=broll.reason, paraphrase=broll.paraphrase))
        elif source.kind == "asset":
            try:
                asset = find_broll(library, source.asset)
            except AssetError as exc:
                errors.append(str(exc))
                continue
            errors += asset_problems(asset, library.root / "broll")
            if asset.kind == "image":
                if display < MIN_IMAGE_S - EPSILON:
                    message = (f"B-roll « {asset.id} » : {display:.1f} s affichées, une image fixe reste au moins "
                               f"{MIN_IMAGE_S:g} s (exception : « allow_short » avec justification)")
                    (warnings if broll.allow_short else errors).append(message)
            if broll.layout == "overlay" and asset.kind != "video":
                errors.append(f"B-roll « {asset.id} » : le layout overlay exige une vidéo d'effet sur fond noir")
            if broll.layout == "overlay":
                overlay_uses.append((asset.id, start, end))
            items.append(BrollSpec(start=start, end=end, layout=broll.layout, kind=asset.kind,
                                   asset=_asset_use(asset, library.root / "broll"), reason=broll.reason))
        else:
            missing.append(MissingBrollSpec(start=start, end=end, reason=broll.reason, suggestion=broll.suggestion))
    ordered_uses = sorted(overlay_uses, key=lambda u: (u[0], u[1]))
    for earlier, later in zip(ordered_uses, ordered_uses[1:]):
        gap = later[1] - earlier[2]
        if earlier[0] == later[0] and gap < OVERLAY_REUSE_S:
            errors.append(f"l'overlay « {earlier[0]} » revient {gap:.1f} s après sa sortie (attendre "
                          f"{OVERLAY_REUSE_S:g} s)")
    for overlay in (False, True):
        visual = sorted([v for v in (*cards, *items) if (v.layout == "overlay") == overlay], key=lambda v: v.start)
        for first, second in zip(visual, visual[1:]):
            if second.start < first.end - EPSILON:
                errors.append("deux B-roll se chevauchent")
    return cards, items, missing


def _sfx(plan: EditPlan, anchors: _Anchors, strategy: Strategy, settings: Settings, library: Library,
         duration: float, errors: list[str]) -> list[SfxSpec]:
    allowed = _allowed_count(strategy.max_sfx_per_min, duration)
    if len(plan.sfx) > allowed:
        errors.append(f"{len(plan.sfx)} effets sonores : la stratégie {plan.style.strategy} en autorise {allowed} ici")
    effects, heard = [], []
    for effect in plan.sfx:
        moment = anchors.output(effect.at, "sfx")
        recent = [] if moment is None else [i for t, i in heard if abs(moment - t) < SOUND_REUSE_GAP_S]
        try:
            sound = find_sfx(library, effect.sound, effect.variant, recent)
        except AssetError as exc:
            errors.append(str(exc))
            continue
        errors += asset_problems(sound, library.root / "sfx")
        if moment is not None:
            heard.append((moment, sound.id))
            effects.append(SfxSpec(at=moment, category=effect.sound, level=effect.level,
                                   gain_db=settings.styles.sound.sfx_db[effect.level],
                                   reason=effect.reason,
                                   asset=_asset_use(sound, library.root / "sfx")))
    return sorted(effects, key=lambda e: e.at)


def _music(plan: EditPlan, strategy: Strategy, settings: Settings, library: Library, errors: list[str],
           warnings: list[str]) -> MusicSpec | None:
    music, sound = plan.music, settings.styles.sound
    if not music.enabled:
        if strategy.music == "recommended":
            warnings.append(f"pas de musique alors que la stratégie {plan.style.strategy} la recommande "
                            f"({music.reason})")
        return None
    if strategy.music == "never":
        errors.append(f"musique interdite par la stratégie {plan.style.strategy}")
        return None
    try:
        track = find_music(library, music.track)
    except AssetError as exc:
        errors.append(str(exc))
        return None
    errors += asset_problems(track, library.root / "music")
    return MusicSpec(volume=music.volume, level_db=sound.music_db[music.volume],
                     ducking_db=sound.ducking_db if music.ducking else 0.0, duck_margin_s=sound.duck_margin_s,
                     duck_smooth_s=sound.duck_smooth_s, offset_s=music.offset_s, fade_in_s=music.fade_in_s,
                     fade_out_s=music.fade_out_s, asset=_asset_use(track, library.root / "music"))


def _band_size(settings: Settings) -> tuple[int, int]:
    width, height = settings.pipeline.edit.render.final.width, settings.pipeline.edit.render.final.height
    letterbox = settings.styles.identity.letterbox
    return width, (height if letterbox is None else letterbox.band(height)[1])


def _captions_below(captions: CaptionSpec, windows: Sequence[tuple[float, float]]) -> CaptionSpec:
    """Pendant une motion de demi-bande, le présentateur passe dans la moitié basse : ses sous-titres descendent au
    bas de la bande pour ne pas couvrir son visage."""
    if not windows or not captions.enabled:
        return captions
    events = tuple(e.model_copy(update={"position": "band_bottom"})
                   if any(e.start < end - EPSILON and start < e.end - EPSILON for start, end in windows) else e
                   for e in captions.events)
    return captions.model_copy(update={"events": events})


def _locator(ctx: ClipContext, timeline: Timeline, settings: Settings, layouts: Sequence[LayoutSpan],
             zooms: Sequence[ZoomSpec]) -> FaceAt | None:
    if ctx.samples is None:
        return None
    tracking = settings.pipeline.edit.tracking
    path = subject_path(ctx.samples, round(ctx.duration * ctx.fps), ctx.fps, tracking, "hold")
    _, source = output_frame_sources(timeline)
    width, height = _band_size(settings)
    return face_locator(path, source, ctx.fps, (ctx.width, ctx.height), width / height, tracking.headroom,
                        timeline.fps, layouts, zooms)


def _motions(plan: EditPlan, anchors: _Anchors, strategy: Strategy, settings: Settings, library: Library,
             campaign: CampaignContext | None, duration: float, visuals: Sequence, zooms: Sequence[ZoomSpec],
             overlays: Sequence[OverlaySpec], locate: FaceAt | None, errors: list[str], warnings: list[str]
             ) -> list[MotionSpec]:
    allow_graphics = campaign is None or campaign.campaign.allow_broll
    letterbox = settings.styles.identity.letterbox
    band = (0.0, 1.0) if letterbox is None else (letterbox.top, letterbox.height)
    result = resolve_motions(plan, anchors.output, settings.motions, strategy, duration, _band_size(settings),
                             settings.styles.tones, library.root, visuals, zooms, allow_graphics, overlays,
                             dict(settings.styles.identity.positions), band, locate)
    errors += result.errors
    warnings += result.warnings
    return result.motions


def _motion_text_problems(plan: EditPlan, motions: Sequence[MotionSpec], heard: Sequence[MappedWord],
                          errors: list[str], warnings: list[str]) -> None:
    """Les textes portés par les résolues (items, lignes, barres…) sont fidèles à ce qui est dit au même instant."""
    by_index = {int(m.id[1:]) - 1: m for m in motions}
    for index, item in enumerate(plan.motions, 1):
        motion = by_index.get(index - 1)
        if motion is None:
            continue
        texts = motion_texts(item.type, item.params)
        if not texts:
            continue
        spoken = " ".join(m.text for m in heard if m.start < motion.end and m.end > motion.start)
        problems, notes = check_texts(f"motion {motion.id} ({item.type})", texts, [spoken], item.paraphrase)
        errors += problems
        warnings += notes


def _with_motion_sounds(plan: EditPlan, motions: Sequence[MotionSpec], explicit: Sequence[SfxSpec],
                        strategy: Strategy, settings: Settings, library: Library, campaign: CampaignContext | None,
                        duration: float, warnings: list[str]) -> list[SfxSpec]:
    if not motions or settings.motions is None:
        return list(explicit)
    allowed = campaign is None or campaign.campaign.audio.allow_sfx
    modes = {f"m{i:02d}": m.sfx for i, m in enumerate(plan.motions, 1)}
    cues = motion_cues(plan.clip_id, motions, modes, settings.motions, allowed)
    placed, missing = place_cues(plan.clip_id, cues, library, settings.styles.sound, strategy)
    kept, notes = thin([*explicit, *placed], strategy, plan.style.strategy, duration)
    warnings += missing + notes
    return sorted(kept, key=lambda e: e.at)


def _speech(mapped: Sequence[MappedWord], merge_gap: float) -> tuple[tuple[float, float], ...]:
    spans: list[list[float]] = []
    for word in sorted(mapped, key=lambda m: m.start):
        if spans and word.start - spans[-1][1] <= merge_gap:
            spans[-1][1] = max(spans[-1][1], word.end)
        else:
            spans.append([word.start, word.end])
    return tuple((round(a, 3), round(b, 3)) for a, b in spans)


def _facts(ctx: ClipContext, timeline: Timeline, layouts: Sequence[LayoutSpan], captions: CaptionSpec,
           overlays: Sequence[OverlaySpec], cards: Sequence[CardSpec], broll: Sequence[BrollSpec],
           missing: Sequence[MissingBrollSpec], zooms: Sequence[ZoomSpec], punch: Sequence[int],
           flashes: Sequence[float], sfx: Sequence[SfxSpec], music: MusicSpec | None,
           motions: Sequence[MotionSpec] = ()) -> tuple[str, ...]:
    shares: dict[str, float] = {}
    for span in layouts:
        shares[span.layout] = shares.get(span.layout, 0.0) + span.end - span.start
    framing = ", ".join(f"{LAYOUT_LABELS[k]} {round(100 * v / timeline.duration)} %" for k, v in shares.items())
    removed = sum(r.end - r.start for r in timeline.removals)
    editorial = sum(o.purpose in EDITORIAL_PURPOSES for o in overlays)
    facts = [f"Recadrage 9:16 : {framing}",
             f"Montage : {ctx.duration:.1f} s bruts → {timeline.duration:.1f} s ({removed:.1f} s retirés en "
             f"{len(timeline.removals)} coupe(s))",
             f"{len(captions.events)} groupes de sous-titres dynamiques ({captions.preset})" if captions.enabled
             else "Pas de sous-titres",
             f"{len(overlays)} texte(s) à l'écran, dont {editorial} de contexte, commentaire ou chiffre",
             f"{len(cards)} carte(s) graphique(s) originale(s)",
             f"{len(zooms)} zoom(s), {len(punch)} punch-in, {len(flashes)} flash",
             f"{len(sfx)} effet(s) sonore(s)",
             f"Musique : {music.asset.asset_id} (licence {music.asset.license})" if music else "Pas de musique"]
    if motions:
        facts.append(f"{len(motions)} motion(s) : "
                     + ", ".join(f"{m.type} {m.start:.1f}-{m.end:.1f} s" for m in motions))
    if broll:
        facts.append(f"{len(broll)} B-roll : " + ", ".join(f"{b.asset.asset_id} ({b.asset.license})" for b in broll))
    if missing:
        facts.append(f"{len(missing)} B-roll suggéré(s) mais non fourni(s) : "
                     + "; ".join(m.suggestion for m in missing))
    if any(s.kind == "teaser" for s in timeline.segments):
        facts.append("Teaser d'ouverture : un moment fort rejoué en premier")
    return tuple(facts)


def resolve_edit(plan: EditPlan, ctx: ClipContext, settings: Settings, library: Library, edit_hash: str,
                 styles_hash: str, campaign: CampaignContext | None = None) -> tuple[RenderPlan, list[str]]:
    if plan.clip_id != ctx.clip_id:
        raise ResolveError([f"clip_id {plan.clip_id} dans le fichier de {ctx.clip_id}"])
    edit = settings.pipeline.edit
    try:
        timeline, warnings = build_timeline(plan, ctx.words, ctx.gaps, ctx.duration, edit.render.fps,
                                            settings.pipeline.plan, edit.timeline)
    except TimelineError as exc:
        raise ResolveError(exc.messages) from exc
    errors: list[str] = []
    mapped = map_words(ctx.words, timeline, ctx.gaps, _cut_word_ids(plan, ctx.words))
    anchors = _Anchors(ctx.words, mapped, timeline, ctx.duration, errors)
    for moment in plan.analysis.moments:
        anchors.exists(moment.at, "analysis.moments")
    strategy = settings.styles.strategies[plan.style.strategy]
    layouts = _layout_codes(plan, anchors, ctx, timeline, settings, errors)
    zooms = _zooms(plan, anchors, strategy, settings, timeline.duration, errors)
    punch, flashes = _transitions(timeline, plan, strategy, errors)
    captions = _captions(plan, mapped, ctx, strategy, settings, timeline.duration, errors, warnings)
    overlays = _overlays(plan, anchors, strategy, settings, mapped, errors, warnings)
    heard = _heard_words(plan, mapped, ctx)
    cards, broll, missing = _broll(plan, anchors, settings, library, heard, errors, warnings)
    locate = _locator(ctx, timeline, settings, layouts, zooms) if plan.motions else None
    motions = _motions(plan, anchors, strategy, settings, library, campaign, timeline.duration, [*cards, *broll],
                       zooms, overlays, locate, errors, warnings)
    _motion_text_problems(plan, motions, heard, errors, warnings)
    captions = _captions_below(captions, half_windows(motions))
    sfx = _sfx(plan, anchors, strategy, settings, library, timeline.duration, errors)
    sfx = _with_motion_sounds(plan, motions, sfx, strategy, settings, library, campaign, timeline.duration, warnings)
    music = _music(plan, strategy, settings, library, errors, warnings)
    ending = plan.structure.ending
    if ending.duration_s > timeline.duration / 2:
        errors.append(f"fin « {ending.type} » de {ending.duration_s:.1f} s : trop longue pour ce Short")
    watermark = None
    if campaign is not None:
        share = _measured_share(campaign, ctx, timeline, settings, [*cards, *broll])
        verdict = check_campaign(campaign, plan, timeline.duration, mapped, captions, overlays, settings.styles,
                                 share)
        watermark = verdict.watermark
        errors += verdict.errors
        warnings += verdict.warnings
    if errors:
        raise ResolveError(errors)
    sound = settings.styles.sound
    level = plan.audio.noise_reduction
    return RenderPlan(
        clip_id=ctx.clip_id, source=str(ctx.source), source_width=ctx.width, source_height=ctx.height,
        source_fps=ctx.fps, source_duration=ctx.duration, edit_hash=edit_hash, styles_hash=styles_hash,
        strategy=plan.style.strategy, profile=plan.style.profile, colors=settings.styles.profiles[plan.style.profile],
        timeline=timeline, layouts=tuple(layouts), no_face=plan.reframe.no_face, zooms=tuple(zooms),
        punch_factor=settings.styles.zoom.punch_in, punch_segments=punch, flashes=flashes, captions=captions,
        overlays=tuple(overlays), cards=tuple(cards), broll=tuple(broll), missing_broll=tuple(missing),
        motions=tuple(motions), sfx=tuple(sfx), music=music,
        music_dips=music_dips(sfx) if music is not None else (),
        audio=AudioSpec(highpass_hz=sound.highpass_hz,
                        noise_reduction=sound.noise_reduction[level] if level != "none" else None,
                        normalize=plan.audio.normalize, target_lufs=settings.hardware.encode.target_lufs,
                        true_peak_db=sound.true_peak_db, join_fade_ms=edit.timeline.join_fade_ms),
        ending=EndingSpec(type=ending.type, duration_s=ending.duration_s), progress_bar=plan.graphics.progress_bar,
        speech=_speech(mapped, 2 * sound.duck_margin_s),
        transformation_facts=_facts(ctx, timeline, layouts, captions, overlays, cards, broll, missing, zooms, punch,
                                    flashes, sfx, music, motions),
        original=plan.transformation.original, added_value=plan.transformation.added_value,
        campaign=campaign.name if campaign else None, watermark=watermark), warnings
