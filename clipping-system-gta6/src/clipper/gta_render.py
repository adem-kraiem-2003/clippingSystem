"""Extension GTA du plan de rendu : mises en page à deux régions, suivi de l'action (R2), fil de chat (R3).

Appelée après `resolve_edit` pour chaque clip. Projet podcast : le plan de rendu est rendu tel quel (et une mise en page
ou une section chat GTA y est refusée). Projet GTA :
- gameplay_pip, gameplay_facecam_stack, reaction_stack exigent une facecam trouvée **et validée**, encore présente
  dans ce clip (R1.6, d'après le suivi des visages de `edit prepare`) ; les deux mises en page empilées exigent en plus
  une réaction mesurée du streamer dans le clip ;
- gameplay_full suit le centre de l'action seulement où la confiance tient (R2), sinon fit_blur ;
- chat : texte relu dans chat.jsonl ; instant d'origine reporté dans le temps du clip ; un message dans une coupe est
  retiré, jamais déplacé ni avancé.
"""
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from clipper.action_track import track_action
from clipper.censor import censor_spans, cover_caption_words, masked_captions, settings_of
from clipper.chat_feed import chat_key
from clipper.chat_ingest import load_messages
from clipper.config import Settings
from clipper.edit_schema import EditPlan
from clipper.edit_store import raw_meta
from clipper.gta_config import GtaConfig, load_gta_config
from clipper.gta_moment_intelligence.measures import FrameSignals
from clipper.gta_moment_intelligence.pipeline import MOMENTS_DIR
from clipper.gta_plan import reaction_in
from clipper.jsonio import read_json
from clipper.motion_assets import CACHE_DIR
from clipper.plan_profiles import config_dir_of, is_gta
from clipper.project import ProjectError, load_project
from clipper.render_models import (
    ActionPoint,
    ChatFeedSpec,
    ChatItem,
    GtaGeometry,
    GtaRenderSpec,
    LayoutSpan,
    Region,
    RenderPlan,
)
from clipper.resolve import ClipContext, ResolveError
from clipper.source_layout import LAYOUT_FILE
from clipper.timeline import map_source_time
from clipper.vocab import FACECAM_LAYOUTS, GTA_LAYOUTS

STACKED = ("gameplay_facecam_stack", "reaction_stack")
FALLBACK_REASON = "centre de l'action peu sûr : image entière sur fond flou (R2)"
EPSILON = 1e-6


def _facecam(project_dir: Path) -> Region | None:
    path = project_dir / LAYOUT_FILE
    if not path.is_file():
        return None
    layout = read_json(path)
    if not layout.get("facecam") or not layout.get("approved"):
        return None
    x, y, w, h = layout["facecam"]["region"]
    return Region(x=x, y=y, w=w, h=h)


def _facecam_focus(project_dir: Path) -> tuple[float, float] | None:
    """Centre du visage repéré dans la facecam validée (`face_box` de layout/source_layout.json)."""
    layout = read_json(project_dir / LAYOUT_FILE)
    box = (layout.get("facecam") or {}).get("face_box")
    if not box:
        return None
    x, y, w, h = box
    return round(x + w / 2, 4), round(y + h / 2, 4)


def facecam_presence(context: ClipContext, region: Region) -> float | None:
    """Part des images du clip où un visage est dans la région facecam (suivi de `edit prepare`)."""
    if context.samples is None or not context.samples:
        return None

    def inside(face) -> bool:
        cx, cy = face[0] + face[2] / 2, face[1] + face[3] / 2
        return region.x <= cx <= region.x + region.w and region.y <= cy <= region.y + region.h

    return sum(any(inside(f) for f in s.faces) for s in context.samples) / len(context.samples)


def _signals(project_dir: Path) -> FrameSignals | None:
    found = sorted((project_dir / MOMENTS_DIR).glob("signals_*.npz"), key=lambda p: p.stat().st_mtime)
    return FrameSignals.load(found[-1]) if found else None


def _action(project_dir: Path, render: RenderPlan, clip_start: float, clip_end: float, config: GtaConfig
            ) -> tuple[list[ActionPoint], list[tuple[float, float]]]:
    """Points suivis et plages suivies, en temps du clip monté. Sans mesures : aucune plage (tout en fit_blur)."""
    signals = _signals(project_dir)
    if signals is None:
        return [], []
    track = track_action(signals, clip_start, clip_end, config.action, config.moments.sample_fps)
    points = []
    for sample in track.samples:
        if sample.x is None:
            continue
        out = map_source_time(sample.t - clip_start, render.timeline)
        if out is not None:
            points.append(ActionPoint(t=round(out, 3), x=sample.x, y=sample.y))
    # Plages suivies reconstruites à partir des points suivis reportés dans le temps du clip (une coupe les sépare).
    step = 1 / config.moments.sample_fps
    spans: list[tuple[float, float]] = []
    for point in sorted(points, key=lambda p: p.t):
        if spans and point.t - spans[-1][1] <= 1.5 * step:
            spans[-1] = (spans[-1][0], point.t + step)
        else:
            spans.append((point.t, point.t + step))
    return points, [(a, min(b, render.timeline.duration)) for a, b in spans]


def gameplay_region(facecam: Region | None) -> Region:
    """Plus grand rectangle de l'image qui ne contient pas la facecam incrustée (sinon elle apparaîtrait deux fois)."""
    if facecam is None:
        return Region(x=0, y=0, w=1, h=1)
    sides = [(facecam.x, Region(x=0, y=0, w=max(facecam.x, 1e-3), h=1)),
             (1 - facecam.x - facecam.w, Region(x=min(facecam.x + facecam.w, 1 - 1e-3), y=0,
                                                w=max(1 - facecam.x - facecam.w, 1e-3), h=1)),
             (facecam.y, Region(x=0, y=0, w=1, h=max(facecam.y, 1e-3))),
             (1 - facecam.y - facecam.h, Region(x=0, y=min(facecam.y + facecam.h, 1 - 1e-3), w=1,
                                                h=max(1 - facecam.y - facecam.h, 1e-3)))]
    return max(sides, key=lambda s: s[0])[1]


def _split_full(spans: Sequence[LayoutSpan], tracked: Sequence[tuple[float, float]]) -> tuple[list[LayoutSpan], float]:
    out: list[LayoutSpan] = []
    asked = fallback = 0.0
    for span in spans:
        if span.layout != "gameplay_full":
            out.append(span)
            continue
        asked += span.end - span.start
        cursor = span.start
        for a, b in sorted(tracked):
            a, b = max(a, span.start), min(b, span.end)
            if b - a <= EPSILON:
                continue
            if a > cursor + EPSILON:
                out.append(LayoutSpan(start=cursor, end=a, layout="fit_blur", reason=FALLBACK_REASON))
                fallback += a - cursor
            out.append(LayoutSpan(start=a, end=b, layout="gameplay_full", reason=span.reason))
            cursor = b
        if span.end > cursor + EPSILON:
            out.append(LayoutSpan(start=cursor, end=span.end, layout="fit_blur", reason=FALLBACK_REASON))
            fallback += span.end - cursor
    return out, (fallback / asked if asked > 0 else 0.0)


def _chat(project_dir: Path, edit: EditPlan, render: RenderPlan, clip_start: float, config: GtaConfig,
          settings: Settings, errors: list[str]) -> ChatFeedSpec | None:
    if edit.chat is None:
        return None
    messages = {m.id: m for m in (load_messages(project_dir / "signals") or [])}
    fps, duration = render.timeline.fps, render.timeline.duration
    style = config.render
    items, dropped = [], []
    for pick in edit.chat.messages:
        message = messages.get(pick.message_id)
        if message is None:
            errors.append(f"chat : message {pick.message_id} absent de signals/chat.jsonl")
            continue
        out = map_source_time(message.t - clip_start, render.timeline)
        if out is None:
            dropped.append(message.id)  # dans une coupe : retiré, jamais déplacé
            continue
        shown = min(style.chat_max_s, max(style.chat_min_s, len(message.text.split()) * style.chat_s_per_word + 1))
        frame = round(out * fps) / fps
        items.append(ChatItem(message_id=message.id, text=message.text, source_t=message.t,
                              precision_s=message.t_precision_s, start=round(out, 3),
                              end=round(min(duration, out + shown), 3),
                              placement_error_s=round(abs(frame - out), 4), highlight=pick.highlight))
    items.sort(key=lambda i: (i.start, i.message_id))
    if not items:
        return None
    final = settings.pipeline.edit.render.final
    letterbox = settings.styles.identity.letterbox
    height = final.height if letterbox is None else letterbox.band(final.height)[1]
    region = style.chat_region
    key = chat_key(items, region, final.width, height, style.chat_max_visible, style.chat_font_px, duration)
    asset = settings.hardware.paths.assets_dir / CACHE_DIR / f"chat_{key}.webm"
    return ChatFeedSpec(items=tuple(items), dropped=tuple(dropped),
                        region=Region(x=region[0], y=region[1], w=region[2], h=region[3]),
                        max_visible=style.chat_max_visible, width=final.width, height=height, asset=str(asset), key=key)


def profile_settings(project_dir: Path, settings: Settings) -> Settings:
    """Projet GTA en plein cadre (config/gta.yaml, render.full_frame) : l'image remplit le 9:16, sans les barres
    noires de l'identité des podcasts. Projet podcast (ou réglage absent) : réglages rendus tels quels."""
    if settings.styles.identity.letterbox is None:
        return settings
    try:
        gta_project = is_gta(load_project(project_dir))
    except ProjectError:
        return settings
    if not gta_project or not load_gta_config(config_dir_of(settings)).render.full_frame:
        return settings
    identity = settings.styles.identity.model_copy(update={"letterbox": None})
    return settings.model_copy(update={"styles": settings.styles.model_copy(update={"identity": identity})})


def extend_render(render: RenderPlan, edit: EditPlan, project_dir: Path, clip_id: str, settings: Settings,
                  context: ClipContext) -> RenderPlan:
    uses_gta = any(s.layout in GTA_LAYOUTS for s in render.layouts) or edit.chat is not None or bool(edit.blur)
    try:
        gta_project = is_gta(load_project(project_dir))
    except ProjectError:
        gta_project = False  # dossier d'édition sans project.json : traité comme un projet podcast
    if not gta_project:
        if uses_gta:
            raise ResolveError(["mises en page GTA, fil de chat et zones floutées réservés au profil "
                                "GTA6_LIVESTREAM (`clipper gta use <projet>`)"])
        return render
    config = load_gta_config(config_dir_of(settings))
    # Censure : sur tout clip GTA, quelle que soit la mise en page (règles des plateformes).
    spans = censor_spans(context.words, render.timeline, config.censor)
    spans = cover_caption_words(spans, render.captions, config.censor, render.timeline.duration)
    captions, masked = masked_captions(render.captions, config.censor)
    render = render.model_copy(update={"captions": captions})
    censorship = {"censored": tuple(spans), "censor": settings_of(config.censor), "masked_words": tuple(masked),
                  "blurred": tuple(Region(x=z.x, y=z.y, w=z.w, h=z.h) for z in edit.blur if z.style == "blur"),
                  "mosaic": tuple(Region(x=z.x, y=z.y, w=z.w, h=z.h) for z in edit.blur if z.style == "mosaic"),
                  "full_frame": config.render.full_frame}
    if not (any(s.layout in GTA_LAYOUTS for s in render.layouts) or edit.chat is not None):
        geometry = GtaGeometry(pip_width=config.render.pip_width, pip_margin=config.render.pip_margin,
                               stack_facecam_share=config.render.stack_facecam_share,
                               reaction_facecam_share=config.render.reaction_facecam_share)
        spec = GtaRenderSpec(facecam=None, gameplay=Region(x=0, y=0, w=1, h=1), geometry=geometry, action=(),
                             fallback_share=0.0, chat=None, **censorship)
        return render.model_copy(update={"gta": spec})
    meta = raw_meta(project_dir, clip_id)
    clip_start = meta.get("start", meta["key"].get("start"))
    clip_end = meta.get("end", meta["key"].get("end"))
    errors: list[str] = []
    facecam = _facecam(project_dir)
    layouts = {s.layout for s in render.layouts}
    if layouts & set(FACECAM_LAYOUTS):
        if facecam is None:
            errors.append("pas de facecam trouvée et validée (`clipper gta layout`, puis `gta layout-approve`) : "
                          "gameplay_pip, gameplay_facecam_stack et reaction_stack refusés")
        else:
            share = facecam_presence(context, facecam)
            if share is None:
                errors.append("suivi des visages absent : lancer `clipper edit prepare` avant de valider")
            elif share < config.source_layout.clip_min_presence:
                errors.append(f"facecam vide dans ce clip ({share:.0%} des images avec un visage, minimum "
                              f"{config.source_layout.clip_min_presence:.0%}) : mises en page avec facecam refusées")
    if layouts & set(STACKED) and config.render.stack_requires_reaction \
            and not reaction_in(project_dir, clip_start, clip_end, config):
        errors.append("gameplay_facecam_stack et reaction_stack seulement si une réaction du streamer est mesurée "
                      "dans le clip (`clipper gta reactions`)")
    points, tracked = _action(project_dir, render, clip_start, clip_end, config)
    spans, fallback = _split_full(render.layouts, tracked)
    chat = _chat(project_dir, edit, render, clip_start, config, settings, errors)
    if errors:
        raise ResolveError(errors)
    geometry = GtaGeometry(pip_width=config.render.pip_width, pip_margin=config.render.pip_margin,
                           stack_facecam_share=config.render.stack_facecam_share,
                           reaction_facecam_share=config.render.reaction_facecam_share)
    spec = GtaRenderSpec(facecam=facecam, gameplay=gameplay_region(facecam), geometry=geometry,
                         action=tuple(points), fallback_share=round(float(np.clip(fallback, 0, 1)), 3), chat=chat,
                         facecam_focus=_facecam_focus(project_dir) if facecam is not None else None, **censorship)
    return render.model_copy(update={"layouts": tuple(spans), "gta": spec})
