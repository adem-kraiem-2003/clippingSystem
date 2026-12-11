"""Timeline unifiée d'un clip monté : motions, effets sonores, zooms, transitions, textes, sous-titres, B-roll et
musique sur un seul axe, en temps du clip final (edit/<clip>.timeline.json, plus un tableau .timeline.md à relire)."""
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from clipper.render_models import RenderPlan

EventKind = Literal["motion", "sfx", "zoom", "transition", "caption", "overlay", "broll", "music"]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Segment(_Frozen):
    text: str = ""


class Resource(_Frozen):
    asset: str | None = None
    hash: str | None = None
    license: str | None = None


class Audio(_Frozen):
    gain_db: float
    fade_in_s: float = 0.0
    fade_out_s: float = 0.0
    impact_s: float = 0.0
    voice_cap_db: float | None = None


class TimelineEvent(_Frozen):
    id: str
    kind: EventKind
    type: str
    start: float
    end: float
    layer: str | None = None
    segment: Segment = Segment()
    resource: Resource = Resource()
    params: dict[str, Any] = Field(default_factory=dict)
    audio: Audio | None = None
    parent: str | None = None
    reason: str = ""
    priority: int = Field(default=2, ge=1, le=3)
    confidence: float | None = None
    fallback: str | None = None
    origin: Literal["spec", "auto"] = "spec"


class TimelineFile(_Frozen):
    clip_id: str
    duration_s: float
    events: tuple[TimelineEvent, ...]


def _spoken(plan: RenderPlan, start: float, end: float) -> str:
    return " ".join(w.text for e in plan.captions.events for w in e.words if w.start < end and w.end > start)


def _motion_events(plan: RenderPlan) -> list[TimelineEvent]:
    return [TimelineEvent(id=m.id, kind="motion", type=m.type, start=m.start, end=m.end, layer=m.layer,
                          segment=Segment(text=_spoken(plan, m.start, m.end)),
                          resource=Resource(asset=m.asset, hash=m.asset_hash, license="original" if m.asset else None),
                          params=m.params, reason=f"{m.beat} : {m.reason}", priority=m.priority,
                          confidence=m.confidence, fallback=m.fallback_from) for m in plan.motions]


def _sound_events(plan: RenderPlan) -> list[TimelineEvent]:
    events = []
    for index, effect in enumerate(sorted(plan.sfx, key=lambda e: e.at), 1):
        motion = effect.origin.removeprefix("motion:") if effect.origin.startswith("motion:") else None
        events.append(TimelineEvent(
            id=f"s{index:02d}", kind="sfx", type=effect.role or effect.category, start=effect.at,
            end=round(effect.at + (effect.duration_s or 0.3), 3), parent=motion,
            resource=Resource(asset=effect.asset.asset_id, license=effect.asset.license),
            audio=Audio(gain_db=effect.gain_db, fade_in_s=effect.fade_in_s, fade_out_s=effect.fade_out_s,
                        impact_s=effect.impact_s, voice_cap_db=effect.voice_cap_db),
            reason=f"son de la motion {motion}" if motion else (effect.reason or "effet du plan"),
            priority=effect.priority, origin="auto" if motion else "spec"))
    return events


def _other_events(plan: RenderPlan) -> list[TimelineEvent]:
    events = [TimelineEvent(id=f"z{i:02d}", kind="zoom", type=f"x{z.factor:g}", start=z.start, end=z.end,
                            reason=z.reason) for i, z in enumerate(plan.zooms, 1)]
    segments = plan.timeline.segments
    events += [TimelineEvent(id=f"t{i:02d}", kind="transition", type="punch_in", start=segments[s].out_start,
                             end=segments[s].out_end, reason="coupe masquée")
               for i, s in enumerate(plan.punch_segments, 1)]
    events += [TimelineEvent(id=f"f{i:02d}", kind="transition", type="flash", start=t, end=round(t + 0.1, 3),
                             reason="changement brutal") for i, t in enumerate(plan.flashes, 1)]
    events += [TimelineEvent(id=f"o{i:02d}", kind="overlay", type=o.style, start=o.start, end=o.end, layer=o.position,
                             segment=Segment(text=o.text), reason=o.purpose) for i, o in enumerate(plan.overlays, 1)]
    events += [TimelineEvent(id=f"b{i:02d}", kind="broll", type=b.kind, start=b.start, end=b.end, layer=b.layout,
                             resource=Resource(asset=b.asset.asset_id, license=b.asset.license), reason=b.reason)
               for i, b in enumerate(plan.broll, 1)]
    events += [TimelineEvent(id=f"card{i:02d}", kind="broll", type="card", start=c.start, end=c.end, layer=c.layout,
                             segment=Segment(text=c.title), reason=c.reason)
               for i, c in enumerate(plan.cards, 1)]
    events += [TimelineEvent(id=f"c{i:02d}", kind="caption", type=plan.captions.preset, start=e.start, end=e.end,
                             layer=e.position or plan.captions.position,
                             segment=Segment(text=" ".join(w.text for w in e.words)))
               for i, e in enumerate(plan.captions.events, 1)]
    if plan.music is not None:
        events.append(TimelineEvent(id="music", kind="music", type=plan.music.volume, start=0.0,
                                    end=plan.timeline.duration,
                                    resource=Resource(asset=plan.music.asset.asset_id, license=plan.music.asset.license),
                                    audio=Audio(gain_db=plan.music.level_db, fade_in_s=plan.music.fade_in_s,
                                                fade_out_s=plan.music.fade_out_s),
                                    reason=f"{len(plan.music_dips)} silence(s) après un impact"))
    return events


def clip_timeline(plan: RenderPlan) -> TimelineFile:
    events = [*_motion_events(plan), *_sound_events(plan), *_other_events(plan)]
    return TimelineFile(clip_id=plan.clip_id, duration_s=plan.timeline.duration,
                        events=tuple(sorted(events, key=lambda e: (e.start, e.kind, e.id))))


def timeline_markdown(timeline: TimelineFile) -> str:
    lines = [f"# Timeline : {timeline.clip_id} ({timeline.duration_s:.1f} s)", "",
             "Temps du clip monté. Les sous-titres sont dans le JSON (trop nombreux pour ce tableau).", "",
             "| Début | Fin | Événement | Détail | Ressource | Raison |", "|---|---|---|---|---|---|"]
    for event in timeline.events:
        if event.kind == "caption":
            continue
        detail = event.type + (f" ({event.layer})" if event.layer else "")
        if event.audio is not None:
            detail += f", {event.audio.gain_db:+g} dB"
        if event.parent:
            detail += f", motion {event.parent}"
        resource = event.resource.asset or ""
        resource = resource.rsplit("\\", 1)[-1].rsplit("/", 1)[-1]
        lines.append(f"| {event.start:.2f} | {event.end:.2f} | {event.kind} {event.id} | {detail} | {resource} | "
                     f"{(event.reason or event.segment.text)[:60]} |")
    return "\n".join(lines) + "\n"


def timeline_json_schema() -> dict:
    schema = TimelineFile.model_json_schema()
    schema["$id"] = "clipper/timeline.schema.json"
    schema["title"] = "Timeline unifiée d'un clip monté (edit/clip_XXX.timeline.json)"
    return schema
