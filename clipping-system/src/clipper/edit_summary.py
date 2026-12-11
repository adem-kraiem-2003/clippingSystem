from collections.abc import Sequence

from clipper.render_models import CaptionSpec, RenderPlan
from clipper.transcribe import format_timestamp

ENDING_LABELS = {"cut": "coupe franche", "fade_out": "fondu au noir", "freeze": "image figée"}


def _clock(seconds: float) -> str:
    minutes, rest = divmod(seconds, 60)
    return f"{int(minutes)}:{rest:04.1f}"


def captions_text(captions: CaptionSpec) -> str:
    lines = [f"{event.start:6.1f} s  " + " ".join(f"*{w.text}*" if w.emphasized else w.text for w in event.words)
             for event in captions.events]
    return "\n".join(lines) + "\n" if lines else ""


def format_render_summary(plan: RenderPlan, warnings: Sequence[str]) -> str:
    timeline = plan.timeline
    removed = sum(r.end - r.start for r in timeline.removals)
    lines = [f"{plan.clip_id}  {plan.strategy} / {plan.profile}   {plan.source_duration:.1f} s bruts → "
             f"{timeline.duration:.1f} s ({removed:.1f} s retirés en {len(timeline.removals)} coupe(s))",
             f"  {plan.transformation_facts[0]}"]
    if any(s.kind == "teaser" for s in timeline.segments):
        teaser = next(s for s in timeline.segments if s.kind == "teaser")
        lines.append(f"  teaser : {teaser.src_start:.1f}-{teaser.src_end:.1f} s du brut rejoués en ouverture")
    captions = plan.captions
    emphasis = sum(w.emphasized for e in captions.events for w in e.words)
    lines.append(f"  sous-titres : {len(captions.events)} groupes ({captions.preset}, {captions.position}), "
                 f"{emphasis} mot(s) mis en avant" if captions.enabled else "  sous-titres : aucun")
    lines += [f"  texte {_clock(o.start)}-{_clock(o.end)} [{o.position}/{o.style}, {o.purpose}] "
              f"{o.text.replace(chr(10), ' / ')}" for o in plan.overlays]
    if plan.zooms:
        lines.append("  zooms : " + ", ".join(f"{_clock(z.start)} ×{z.factor:g}" for z in plan.zooms))
    if plan.punch_segments or plan.flashes:
        lines.append(f"  transitions : {len(plan.punch_segments)} punch-in, {len(plan.flashes)} flash")
    lines += [f"  carte {_clock(c.start)}-{_clock(c.end)} [{c.layout}] {c.title}"
              + (f" / {c.subtitle}" if c.subtitle else "") for c in plan.cards]
    lines += [f"  B-roll {_clock(b.start)}-{_clock(b.end)} [{b.layout}] {b.asset.asset_id} ({b.asset.license})"
              for b in plan.broll]
    lines += [f"  B-roll à fournir {_clock(m.start)}-{_clock(m.end)} : {m.suggestion} ({m.reason})"
              for m in plan.missing_broll]
    lines += [f"  motion {m.id} {_clock(m.start)}-{_clock(m.end)} [{m.layer}] {m.type} ({m.beat}) : {m.reason}"
              for m in plan.motions]
    if plan.sfx:
        lines.append("  effets : " + ", ".join(
            f"{s.role or s.category} {_clock(s.at + s.impact_s)} ({s.level}"
            + (f", {s.origin.removeprefix('motion:')}" if s.origin.startswith("motion:") else "") + ")"
            for s in plan.sfx))
    music = plan.music
    lines.append(f"  musique : {music.asset.asset_id} ({music.volume}, "
                 f"{'baisse sous la voix' if music.ducking_db else 'sans ducking'})" if music else "  musique : aucune")
    ending = plan.ending
    lines.append(f"  fin : {ENDING_LABELS[ending.type]}"
                 + (f" {ending.duration_s:g} s" if ending.type != "cut" else "")
                 + f" · barre de progression : {'oui' if plan.progress_bar else 'non'}"
                 + f" · fin du brut à {format_timestamp(timeline.keep_end)}")
    if plan.watermark is not None:
        mark = plan.watermark
        lines.append(f"  campagne {plan.campaign} : filigrane {mark.origin}, x {mark.left:.0%}-{mark.right:.0%}, "
                     f"y {mark.top:.0%}-{mark.bottom:.0%} de l'image, sur toute la durée")
    elif plan.campaign is not None:
        lines.append(f"  campagne {plan.campaign} : aucun filigrane exigé")
    lines += [f"  attention : {w}" for w in warnings]
    return "\n".join(lines)
