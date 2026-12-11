"""Contrôles qualité GTA d'un clip rendu (s'ajoutent au QC existant quand le plan de rendu porte `gta`).

facecam (présente dans la région prévue du rendu), part de gameplay, repli fit_blur, synchro et fidélité du chat,
lisibilité du chat, chronologie (pas de teaser, ordre de la source), textes publics (allégations interdites),
rien d'inventé (messages et moments cités existent, moments regardés), effets (stratégie GTA, musique déclarée).
Les contrôles mesurent ; ils ne notent pas le clip : la note reste celle de l'utilisateur.
"""
import subprocess
from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np

from clipper.chat_ingest import load_messages
from clipper.editorial import EDITORIAL_FILE, claim_violations, load_editorial
from clipper.gta_config import GtaConfig
from clipper.gta_moment_intelligence.contracts import MomentSet
from clipper.gta_moment_intelligence.pipeline import MOMENTS_DIR, MOMENTS_FILE
from clipper.gta_plan import GTA_PLAN_FILE, load_gta_plan
from clipper.jsonio import read_json
from clipper.qc import Check
from clipper.render_models import RenderPlan
from clipper.vocab import FACECAM_LAYOUTS

GAMEPLAY_SHARE = {"gameplay_full": 1.0, "fit_blur": 1.0, "gameplay_pip": 0.9, "gameplay_facecam_stack": 0.65,
                  "reaction_stack": 0.4, "center": 1.0, "track_face": 0.0}
GTA_STRATEGIES = ("GTA_RAW", "GTA_STANDARD", "GTA_ADVANCED")
MIN_GAMEPLAY_SHARE = 0.5
MAX_FALLBACK_SHARE = 0.5
READING_CHARS_PER_S = 15.0
MIN_FONT_PX = 32
MAX_MESSAGE_CHARS = 140
BUBBLE_DARKENING = 12.0
FACE_SAMPLES = 6
FACE_MIN_SHARE = 0.5


def _frame(ffmpeg: Path, video: Path, t: float, width: int, height: int) -> np.ndarray | None:
    data = subprocess.run([str(ffmpeg), "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(video), "-frames:v", "1",
                           "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"], capture_output=True).stdout
    return np.frombuffer(data, np.uint8).reshape(height, width, 3) if len(data) == width * height * 3 else None


def gameplay_check(plan: RenderPlan, clip_format: str | None) -> Check:
    duration = plan.timeline.duration
    share = sum(GAMEPLAY_SHARE.get(s.layout, 0.0) * (s.end - s.start) for s in plan.layouts) / max(duration, 1e-6)
    expected = 0.2 if clip_format == "STREAMER_REACTION" else MIN_GAMEPLAY_SHARE
    status = "ok" if share >= expected else "warn"
    return Check("gta_gameplay", status, f"gameplay visible sur {share:.0%} du clip (attendu ≥ {expected:.0%})")


def fallback_check(plan: RenderPlan) -> Check:
    share = plan.gta.fallback_share
    status = "ok" if share <= MAX_FALLBACK_SHARE else "warn"
    return Check("gta_fallback", status, f"{share:.0%} du gameplay suivi demandé en fit_blur (action peu sûre, R2)")


def chat_checks(project_dir: Path, plan: RenderPlan, video: Path | None, ffmpeg: Path, size: tuple[int, int],
                box: tuple[int, int], config: GtaConfig) -> list[Check]:
    chat = plan.gta.chat
    if chat is None:
        return [Check("gta_chat", "ok", "aucun chat affiché")]
    fps = plan.timeline.fps
    messages = {m.id: m for m in (load_messages(project_dir / "signals") or [])}
    rewritten = [i.message_id for i in chat.items if i.message_id not in messages or messages[i.message_id].text != i.text]
    late = [f"{i.message_id} ({i.placement_error_s * 1000:.0f} ms)" for i in chat.items
            if i.placement_error_s > i.precision_s + 1 / fps]
    checks = [
        Check("gta_chat_fidelity", "fail" if rewritten else "ok",
              f"texte différent de chat.jsonl : {', '.join(rewritten)}" if rewritten else
              f"{len(chat.items)} messages affichés tels qu'écrits ; retirés (dans une coupe) : "
              f"{', '.join(chat.dropped) or 'aucun'}"),
        Check("gta_chat_sync", "fail" if late else "ok",
              f"écart au-delà de la précision + 1 image : {', '.join(late)}" if late else
              "chaque message à son instant d'origine (écart ≤ précision de la source + 1 image)"),
    ]
    font = config.render.chat_font_px
    short = [i.message_id for i in chat.items if (i.end - i.start) < len(i.text) / READING_CHARS_PER_S]
    long = [i.message_id for i in chat.items if len(i.text) > MAX_MESSAGE_CHARS]
    problems = ([f"police {font} px < {MIN_FONT_PX} px"] if font < MIN_FONT_PX else []) + \
        ([f"trop court pour être lu : {', '.join(short)}"] if short else []) + \
        ([f"message trop long : {', '.join(long)}"] if long else [])
    checks.append(Check("gta_chat_readability", "warn" if problems else "ok",
                        "; ".join(problems) or f"{chat.max_visible} messages visibles au plus, police {font} px"))
    if video is not None and chat.items:
        width, height = size
        top, box_height = box
        region = chat.region
        y1 = top + int((region.y + region.h) * box_height)
        y0 = max(top, y1 - int(0.08 * box_height))
        x0, x1 = int(region.x * width), int((region.x + region.w * 0.5) * width)
        missing = []
        for item in chat.items:
            before = _frame(ffmpeg, video, item.start - 0.25, width, height)
            after = _frame(ffmpeg, video, min(item.start + 0.5, item.end - 0.05), width, height)
            if before is None or after is None:
                continue
            darker = float(before[y0:y1, x0:x1].mean()) - float(after[y0:y1, x0:x1].mean())
            if darker < BUBBLE_DARKENING and np.abs(after[y0:y1, x0:x1].astype(int) -
                                                    before[y0:y1, x0:x1].astype(int)).mean() < BUBBLE_DARKENING:
                missing.append(item.message_id)
        checks.append(Check("gta_chat_visible", "warn" if missing else "ok",
                            f"cartouche non repéré à l'image : {', '.join(missing)} (à regarder)" if missing
                            else "chaque cartouche apparaît dans le rendu à son instant"))
    return checks


def facecam_check(plan: RenderPlan, video: Path | None, ffmpeg: Path, size: tuple[int, int], box: tuple[int, int],
                  detect) -> Check:
    spans = [s for s in plan.layouts if s.layout in FACECAM_LAYOUTS]
    if not spans:
        return Check("gta_facecam", "ok", "aucune mise en page avec facecam")
    if video is None or detect is None:
        return Check("gta_facecam", "warn", "facecam non vérifiée dans le rendu (détecteur absent)")
    width, height = size
    top, box_height = box
    geometry = plan.gta.geometry
    times = np.linspace(spans[0].start + 0.2, spans[-1].end - 0.2, FACE_SAMPLES)
    found = total = 0
    for t in times:
        span = next((s for s in spans if s.start <= t < s.end), None)
        frame = _frame(ffmpeg, video, float(t), width, height) if span else None
        if frame is None:
            continue
        if span.layout == "gameplay_pip":
            area = frame[top:top + int(box_height * 0.35)]
        else:
            share = geometry.stack_facecam_share if span.layout == "gameplay_facecam_stack" \
                else geometry.reaction_facecam_share
            area = frame[top:top + int(box_height * share)]
        total += 1
        found += bool(detect(np.ascontiguousarray(area)))
    if not total:
        return Check("gta_facecam", "warn", "aucune image lisible pour vérifier la facecam")
    share = found / total
    return Check("gta_facecam", "ok" if share >= FACE_MIN_SHARE else "fail",
                 f"visage dans la région facecam du rendu sur {found}/{total} images")


def chronology_check(project_dir: Path, plan: RenderPlan, clip_id: str) -> Check:
    edit = project_dir / "edit" / f"{clip_id}.edit.json"
    teaser = edit.is_file() and bool((read_json(edit).get("structure") or {}).get("teaser"))
    main = [s for s in plan.timeline.segments if s.kind == "main"]
    reordered = any(b.src_start < a.src_start for a, b in zip(main, main[1:]))
    problems = (["teaser (interdit dans le profil GTA)"] if teaser else []) + \
        (["passages remis dans le désordre"] if reordered else [])
    return Check("gta_chronology", "fail" if problems else "ok",
                 "; ".join(problems) or "le moment se raconte dans l'ordre de la source")


def editorial_checks(project_dir: Path, plan: RenderPlan, clip_id: str, config: GtaConfig, config_dir: Path
                     ) -> tuple[list[Check], str | None]:
    gta_plan, problems = load_gta_plan(project_dir / "clip-plan" / GTA_PLAN_FILE)
    entry = next((e for e in gta_plan.clips if e.clip_id == clip_id), None) if gta_plan else None
    checks = []
    profile = load_editorial(config_dir / EDITORIAL_FILE).get(config.selection.profile)
    texts = [o.text for o in plan.overlays]
    clip_plan = project_dir / "clip-plan" / "clip_plan.json"
    if clip_plan.is_file():
        clip = next((c for c in read_json(clip_plan)["clips"] if c["id"] == clip_id), None)
        texts += [clip[k] for k in ("hook", "title", "caption", "text_overlay")] if clip else []
    claims = claim_violations(profile, texts) if profile else []
    checks.append(Check("gta_claims", "fail" if claims else "ok",
                        f"allégations interdites : {', '.join(claims)}" if claims else "aucune allégation interdite"))
    invented = []
    if entry is None:
        invented.append(f"pas d'entrée éditoriale dans {GTA_PLAN_FILE}")
    else:
        moments_path = project_dir / MOMENTS_DIR / MOMENTS_FILE
        moments = {m.moment_id: m for m in MomentSet.model_validate(read_json(moments_path)).moments} \
            if moments_path.is_file() else {}
        for moment_id in entry.moment_ids:
            moment = moments.get(moment_id)
            if moment is None:
                invented.append(f"moment {moment_id} inconnu")
            elif moment.assessor == "none":
                invented.append(f"moment {moment_id} jamais regardé (/gta-moments)")
    checks.append(Check("gta_evidence", "warn" if invented else "ok",
                        "; ".join(invented) or "chaque moment cité existe et a été regardé"))
    return checks, entry.clip_format if entry else None


def effects_check(plan: RenderPlan) -> Check:
    minutes = max(plan.timeline.duration / 60, 1e-6)
    problems = []
    if plan.strategy not in GTA_STRATEGIES:
        problems.append(f"stratégie podcast {plan.strategy} sur un clip GTA")
    if plan.music is not None and not plan.music.asset.license:
        problems.append("musique sans licence déclarée")
    counts = (f"{len(plan.zooms) / minutes:.1f} zooms/min, {len(plan.flashes)} flash, {len(plan.sfx)} effets, "
              f"{len(plan.motions)} motions, musique {'oui' if plan.music else 'non'}")
    return Check("gta_effects", "warn" if problems else "ok", "; ".join(problems + [counts]))


def _audio(ffmpeg: Path, video: Path, start: float, duration: float, rate: int = 16000) -> np.ndarray:
    data = subprocess.run([str(ffmpeg), "-v", "error", "-ss", f"{max(start, 0):.3f}", "-t", f"{duration:.3f}", "-i",
                           str(video), "-vn", "-ac", "1", "-ar", str(rate), "-f", "f32le", "pipe:1"],
                          capture_output=True).stdout
    return np.frombuffer(data, np.float32)


def censor_checks(plan: RenderPlan, video: Path | None, ffmpeg: Path, config: GtaConfig) -> list[Check]:
    from clipper.censor import matches

    gta = plan.gta
    shown = [w.text for e in plan.captions.events for w in e.words] + [o.text for o in plan.overlays]
    visible = sorted({t for t in shown if matches(config.censor.audio + config.censor.captions, t)})
    checks = [Check("gta_censor_text", "fail" if visible else "ok",
                    f"mots interdits affichés en clair : {', '.join(visible)}" if visible else
                    f"{len(gta.masked_words)} mot(s) masqué(s) à l'écran, aucun en clair")]
    if not gta.censored:
        checks.append(Check("gta_censor_audio", "ok", "aucun mot à couper au son"))
        return checks
    if video is None:
        checks.append(Check("gta_censor_audio", "warn", f"{len(gta.censored)} coupure(s) non vérifiées (pas de rendu)"))
        return checks
    rate, missed = 16000, []
    for span in gta.censored:
        inner = 0.04
        sound = _audio(ffmpeg, video, span.start + inner, max(span.end - span.start - 2 * inner, 0.05), rate)
        if not len(sound):
            missed.append(f"{span.word_id} ({span.start:.2f} s, son illisible)")
            continue
        if span.mode == "mute":
            ok = float(np.sqrt(np.mean(sound ** 2))) < 0.01
        else:
            spectrum = np.abs(np.fft.rfft(sound * np.hanning(len(sound)))) ** 2
            freqs = np.fft.rfftfreq(len(sound), 1 / rate)
            band = (freqs > gta.censor.bleep_hz * 0.9) & (freqs < gta.censor.bleep_hz * 1.1)
            ok = spectrum[band].sum() / max(spectrum.sum(), 1e-12) > 0.5
        if not ok:
            missed.append(f"{span.word_id} ({span.start:.2f} s)")
    checks.append(Check("gta_censor_audio", "fail" if missed else "ok",
                        f"mot encore audible : {', '.join(missed)}" if missed else
                        f"{len(gta.censored)} mot(s) coupé(s) au son ({gta.censored[0].mode}), vérifié(s) dans le rendu"))
    return checks


def gta_checks(project_dir: Path, clip_id: str, plan: RenderPlan, video: Path | None, ffmpeg: Path,
               size: tuple[int, int], box: tuple[int, int], config: GtaConfig, config_dir: Path,
               detect=None) -> list[Check]:
    editorial, clip_format = editorial_checks(project_dir, plan, clip_id, config, config_dir)
    return [facecam_check(plan, video, ffmpeg, size, box, detect), gameplay_check(plan, clip_format),
            fallback_check(plan), *chat_checks(project_dir, plan, video, ffmpeg, size, box, config),
            chronology_check(project_dir, plan, clip_id), *editorial, effects_check(plan),
            *censor_checks(plan, video, ffmpeg, config)]


def summary(rows: Sequence[dict]) -> str:
    lines = ["# Contrôle qualité GTA (mesures ; la note reste la vôtre)", "",
             "| Clip | Mode | État | Contrôles GTA en alerte ou en échec |", "|---|---|---|---|"]
    for row in rows:
        flagged = [f"{c['name']} ({c['status']}) : {c['detail']}" for c in row["checks"]
                   if c["name"].startswith("gta_") and c["status"] != "ok"]
        lines.append(f"| {row['clip_id']} | {row['mode']} | {row['status']} | {'<br>'.join(flagged) or '-'} |")
    return "\n".join(lines) + "\n"
