"""Empreintes de non-régression des profils podcast (phase 0 du plan GTA6_LIVESTREAM).

Calcule une empreinte de ce que le travail GTA ne doit jamais changer : réglages chargés (sans les chemins de la
machine), profils éditoriaux, schémas existants, et plans de rendu résolus pour chaque stratégie sur la fixture de
montage. Référence enregistrée dans tests/fixtures/podcast_fingerprint.json.

Réécrire la référence (seulement pour un changement podcast voulu et validé) :
    python -m tests.podcast_fingerprint --write
"""
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

from clipper.assets import generate_missing, load_library
from clipper.config import load_settings
from clipper.edit_schema import EditPlan
from clipper.editorial import EDITORIAL_FILE, load_editorial
from clipper.resolve import ClipContext, ResolveError, resolve_edit
from clipper.tracking import TrackingSample
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan

REPO = Path(__file__).resolve().parents[1]
REFERENCE = REPO / "tests" / "fixtures" / "podcast_fingerprint.json"
PHASE0_OVERLAY_STYLES = ("headline", "label", "context", "stat", "question", "bar")
PHASE0_SCHEMAS = ("business_assessment.json", "candidate_map.json", "clip_plan.json", "clip_review.json",
                  "clip_selection.json", "humor_candidate.json", "humor_event.json", "story_assessment.json")


def _digest(value: Any) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _context() -> ClipContext:
    faces = ((0.45, 0.3, 0.1, 0.17, 0.95),)
    samples = tuple(TrackingSample(t=i / 5, faces=faces, shot_change=False) for i in range(int(CLIP_DURATION * 5)))
    return ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=WORDS, gaps=GAPS, samples=samples)


def _render_plans(settings) -> dict[str, str]:
    timeline = settings.pipeline.edit.timeline.model_copy(update={"min_output_s": 4})
    edit = settings.pipeline.edit.model_copy(update={"timeline": timeline})
    plan_config = settings.pipeline.plan.model_copy(update={"min_words": 3})
    settings = settings.model_copy(update={"pipeline": settings.pipeline.model_copy(
        update={"edit": edit, "plan": plan_config})})
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "assets"
        for kind in ("sfx", "music", "broll"):
            (root / kind).mkdir(parents=True)
            shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
        generate_missing(load_library(root), 48000)
        library = load_library(root)
        for strategy, rules in sorted(settings.styles.strategies.items()):
            raw = base_plan()
            preset = raw["captions"]["preset"]
            captions = {**raw["captions"], "preset": preset if preset in rules.caption_presets
                        else rules.caption_presets[0]}
            plan = {**raw, "style": {**raw["style"], "strategy": strategy}, "captions": captions}
            try:
                render, warnings = resolve_edit(EditPlan.model_validate(plan), _context(), settings, library, "e", "s")
                text = render.model_dump_json() + json.dumps(list(warnings), ensure_ascii=False)
            except ResolveError as exc:
                text = f"ResolveError: {exc}"
            for path in (str(root), root.as_posix(), str(root).replace("\\", "\\\\")):
                text = text.replace(path, "<assets>")
            results[strategy] = _digest(text)
    return results


def compute() -> dict[str, Any]:
    settings = load_settings(REPO / "config")
    dumped = settings.model_dump(mode="json")
    # Une empreinte par clé (et par stratégie) : un ajout (stratégie GTA) se voit comme un ajout, une modification
    # d'une entrée podcast comme une modification.
    sections = {}
    for name, value in dumped.items():
        if name in ("hardware", "styles_path"):
            continue
        for key, item in (value.items() if isinstance(value, dict) else [("", value)]):
            if name == "styles" and key == "strategies":
                sections.update({f"styles.strategies.{s}": _digest(v) for s, v in item.items()})
            elif name == "styles" and key == "overlay_styles":
                # Empreinte de phase 0 sur les styles de texte podcast seulement ; un style ajouté (titre GTA) a la
                # sienne, à part.
                sections["styles.overlay_styles"] = _digest({s: v for s, v in item.items()
                                                             if s in PHASE0_OVERLAY_STYLES})
                sections.update({f"styles.overlay_styles.{s}": _digest(v) for s, v in item.items()
                                 if s not in PHASE0_OVERLAY_STYLES})
            else:
                sections[f"{name}.{key}" if key else name] = _digest(item)
    hardware = {name: _digest(value) for name, value in dumped["hardware"].items() if name != "paths"}
    editorial = {name: _digest(profile.model_dump(mode="json"))
                 for name, profile in sorted(load_editorial(REPO / "config" / EDITORIAL_FILE).items())}
    schemas = {file: _digest((REPO / "schemas" / file).read_text(encoding="utf-8")) for file in PHASE0_SCHEMAS}
    return {"settings": sections, "hardware_without_paths": hardware, "editorial_profiles": editorial,
            "schemas": schemas, "render_plans": _render_plans(settings)}


if __name__ == "__main__":
    if "--write" not in sys.argv:
        print(json.dumps(compute(), indent=2, ensure_ascii=False))
        sys.exit(0)
    REFERENCE.parent.mkdir(parents=True, exist_ok=True)
    REFERENCE.write_text(json.dumps(compute(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"référence écrite : {REFERENCE}")
