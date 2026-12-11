import re
import shutil
from pathlib import Path

import numpy as np
import pytest

from clipper.assets import AssetError, generate_missing, load_library
from clipper.config import load_settings
from clipper.edit_schema import EditPlan
from clipper.jsonio import read_json
from clipper.motion_catalog import CatalogError, load_catalog
from clipper.motion_mockups import MOCKUP_FILE, MockupSample, load_mockup_file
from clipper.motion_verify import (
    _camera_window,
    _presence,
    _real_cut,
    _stage_window,
    run_verify,
    update_motion_statuses,
)
from clipper.render import validate_clip
from clipper.render_models import RenderPlan
from clipper.resolve import ClipContext, resolve_edit
from clipper.timeline import frame_time
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan

REPO = Path(__file__).resolve().parents[1]
CATALOG = Path("config") / "motions.yaml"

VOICE_TEXT = """backdrop_a: {clip: clip_001, at_s: 3.0, x: 0.5, y: 0.45}
backdrop_b: {clip: clip_001, at_s: 5.0, x: 0.5, y: 0.45}
motions:
  digital_zoom:
    duration_s: 3.0
    params: {at_s: 1.0, hold_s: 0.9, factor: 1.35}
  zoom_through:
    duration_s: 2.6
    params: {at_s: 1.1}
  checklist:
    duration_s: 2.0
    params:
      title: Sunday reset
      items:
        - {label: Stretch, at_s: 0.3, mark: cross}
        - {label: Hydrate, at_s: 0.8, mark: check}
"""


@pytest.fixture(scope="module")
def library_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("assets_verify")
    for kind in ("sfx", "music", "broll"):
        (root / kind).mkdir()
        shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
    generate_missing(load_library(root), 48000)
    return root


@pytest.fixture(scope="module")
def settings(library_root: Path):
    base = load_settings(REPO / "config")
    edit = base.pipeline.edit.model_copy(update={
        "timeline": base.pipeline.edit.timeline.model_copy(update={"min_output_s": 3})})
    pipeline = base.pipeline.model_copy(update={"edit": edit,
                                                "plan": base.pipeline.plan.model_copy(update={"min_words": 3})})
    paths = base.hardware.paths.model_copy(update={"assets_dir": library_root})
    return base.model_copy(update={"pipeline": pipeline, "hardware": base.hardware.model_copy(update={"paths": paths})})


@pytest.fixture(scope="module")
def library(library_root: Path):
    return load_library(library_root)


@pytest.fixture(scope="module")
def resolved(settings, library) -> RenderPlan:
    context = ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                          duration=CLIP_DURATION, words=WORDS, gaps=GAPS, samples=())
    return resolve_edit(EditPlan.model_validate(base_plan()), context, settings, library, "e", "s")[0]


def _pristine_catalog(source: Path, target: Path) -> None:
    """Copie du catalogue réel remise à neuf : à l'intérieur de « motions », chaque block (masque compris) garde son
    statut quand il est « planned » ; les autres repassent à « available » sans date de vérification, pour que les
    tests portent sur un changement de statut indépendant des runs réels. Une motion laissée « verified » garde sa
    date : le catalogue reste chargeable."""
    lines = source.read_text(encoding="utf-8").splitlines()
    begin = next(i for i, line in enumerate(lines) if line == "motions:")
    after = [i for i in range(begin + 1, len(lines))
             if lines[i] and not lines[i].startswith((" ", "#", "-"))]
    end = after[0] if after else len(lines)
    rebuilt = list(lines[:begin + 1])
    starts = [i for i in range(begin + 1, end) if re.match(r"^  [a-z][a-z_]*:$", lines[i])]
    starts.append(end)
    for first, last in zip(starts, starts[1:]):
        is_mask = "family: mask" in {line.strip() for line in lines[first:last]}
        source_status = next((line.split(":", 1)[1].strip() for line in lines[first:last]
                              if line.lstrip().startswith("status:")), "planned")
        status = source_status if is_mask else "available"
        for line in lines[first:last]:
            stripped = line.lstrip()
            if stripped.startswith("status:"):
                rebuilt.append(f"    status: {status}")
                continue
            if stripped.startswith("verified_at:"):
                if status == "verified":
                    rebuilt.append(line)
                continue
            rebuilt.append(line)
    rebuilt.extend(lines[end:])
    target.write_text("\n".join(rebuilt) + "\n", encoding="utf-8")


@pytest.fixture(scope="module")
def catalog(tmp_path_factory: pytest.TempPathFactory):
    frozen = tmp_path_factory.mktemp("catalog") / "motions.yaml"
    _pristine_catalog(REPO / CATALOG, frozen)
    return load_catalog(frozen)


def block_of(text: str, motion_id: str) -> str:
    body = text.split(f"\n  {motion_id}:\n", 1)[1]
    lines = body.splitlines()
    end = next((no for no, line in enumerate(lines) if line and not line.startswith("    ")), len(lines))
    return "\n".join(lines[:end])


def test_text_presence_measures_both_polarities() -> None:
    """Texte clair sur fond sombre ou sombre sur carte claire : la lisibilité se mesure dans les deux sens."""
    dark_ground = np.full((60, 220, 3), 60, np.uint8)
    dark_ground[20:44, 30:190] = 255
    light_ground = np.full((60, 220, 3), 235, np.uint8)
    light_ground[20:44, 30:190] = 19

    bright = _presence(dark_ground)
    dark = _presence(light_ground)

    assert bright[0] > 0.08 and bright[1] >= 60
    assert dark[0] > 0.08 and dark[1] >= 60


def test_digital_zoom_window_rebases_the_event_and_keeps_the_hold(resolved: RenderPlan, catalog) -> None:
    sample = MockupSample(duration_s=3.0, params={"at_s": 1.0, "hold_s": 0.9, "factor": 1.35})

    window, params, failure = _camera_window("digital_zoom", catalog.motions["digital_zoom"], sample, resolved, 3.0)

    assert failure is None
    assert params["at_s"] == pytest.approx(0.07, abs=0.02)
    assert params["hold_s"] == pytest.approx(0.9, abs=0.02)
    assert window[0] == pytest.approx(frame_time(3.0 - params["at_s"], resolved.timeline.fps), abs=0.02)
    assert window[1] - window[0] == pytest.approx(1.5, abs=0.05)


def test_pull_back_reveal_window_leaves_room_for_the_hold(resolved: RenderPlan, catalog) -> None:
    sample = MockupSample(duration_s=3.4, params={"at_s": 0.3, "factor": 1.8, "hold_s": 2.0})

    window, params, failure = _camera_window("pull_back_reveal", catalog.motions["pull_back_reveal"], sample,
                                             resolved, 3.0)

    assert failure is None
    assert params["at_s"] == pytest.approx(0.3, abs=0.02)
    assert params["hold_s"] == pytest.approx(2.0)
    assert window[0] == pytest.approx(frame_time(3.0 - 0.3, resolved.timeline.fps), abs=0.02)
    assert window[1] - window[0] == pytest.approx(2.55, abs=0.05)


def test_zoom_through_anchors_its_peak_on_the_first_real_cut(resolved: RenderPlan, catalog) -> None:
    cut = _real_cut(resolved)
    sample = MockupSample(duration_s=2.6, params={"at_s": 1.1})

    window, params, failure = _camera_window("zoom_through", catalog.motions["zoom_through"], sample, resolved, 3.0)

    assert cut is not None and failure is None
    assert window[0] == pytest.approx(frame_time(cut - 0.5, resolved.timeline.fps), abs=0.02)
    assert window[1] - window[0] == pytest.approx(1.2, abs=0.05)
    assert params["at_s"] == pytest.approx(0.5, abs=0.05)


def test_a_plan_whose_cuts_hug_the_edges_refuses_the_zoom_through(resolved: RenderPlan, catalog) -> None:
    segments = [resolved.timeline.segments[0].model_copy(update={"out_start": 0.0})] + [
        segment.model_copy(update={"out_start": 0.3}) for segment in resolved.timeline.segments[1:]]
    tampered = resolved.model_copy(update={"timeline": resolved.timeline.model_copy(update={"segments": segments})})

    assert _real_cut(tampered) is None
    _, _, failure = _camera_window("zoom_through", catalog.motions["zoom_through"],
                                   MockupSample(duration_s=1.0, params={}), tampered, 3.0)
    assert failure and "2 segments" in failure


def test_the_checklist_window_starts_before_the_backdrop(resolved: RenderPlan, catalog) -> None:
    sample = MockupSample(duration_s=3.0, params={
        "title": "Puerto Rico plan",
        "items": [{"label": "Swim", "at_s": 0.4, "mark": "cross"},
                  {"label": "Plan", "at_s": 1.0, "mark": "check"}]})
    fps = resolved.timeline.fps
    distance = resolved.timeline.duration

    window, failure = _stage_window(catalog.motions["checklist"], sample, resolved, 3.0)

    assert failure is None
    start = max(0.2, min(3.0 - 0.4, distance - 3.0 - 0.05))
    assert window == pytest.approx((frame_time(start, fps), frame_time(start + 3.0, fps)), abs=0.02)


def test_catalog_status_updates_are_surgical(tmp_path: Path) -> None:
    target = tmp_path / "motions.yaml"
    moment = "2026-10-25T10:00:00+00:00"
    target.write_text((REPO / CATALOG).read_text(encoding="utf-8"), encoding="utf-8")

    update_motion_statuses(target, {"digital_zoom": ("verified", moment)})

    text = target.read_text(encoding="utf-8")
    assert "status: verified" in block_of(text, "digital_zoom")
    assert f'verified_at: "{moment}"' in block_of(text, "digital_zoom")
    assert "# ---- Lot 1a" in text
    updated = load_catalog(target)
    assert updated.motions["digital_zoom"].status == "verified"
    assert updated.motions["digital_zoom"].verified_at == moment

    update_motion_statuses(target, {"digital_zoom": ("available", None)})

    text = target.read_text(encoding="utf-8")
    assert "status: available" in block_of(text, "digital_zoom")
    assert "verified_at" not in block_of(text, "digital_zoom")

    with pytest.raises(CatalogError):
        update_motion_statuses(target, {"sans_base": ("verified", moment)})


@pytest.fixture
def mockup_project(tmp_path: Path) -> Path:
    root = tmp_path / "demo"
    (root / "edit").mkdir(parents=True)
    (root / MOCKUP_FILE).write_text(
        "backdrop_a: {clip: clip_001, at_s: 3.0}\n"
        "backdrop_b: {clip: clip_001, at_s: 5.0}\n"
        "motions:\n  green_screen:\n    duration_s: 2.0\n    params: {}\n", encoding="utf-8")
    return root


def test_a_mask_motion_fails_honestly_before_any_render(mockup_project: Path, edit_settings, toolchain,
                                                        catalog) -> None:
    status = catalog.motions["green_screen"].status
    result = run_verify(edit_settings, toolchain, catalog, mockup_project, only=("green_screen",))
    outcome = result["outcomes"]["green_screen"]

    assert outcome.status_before == status
    assert outcome.status_after == ("partial" if status == "verified" else status)
    assert outcome.render is None and outcome.composed is None and outcome.verified_at is None
    assert "plan rendu introuvable" in outcome.failure and "clip_001" in outcome.failure

    report = read_json(mockup_project / "assets" / "motion_cache" / "verification.json")
    assert report["schema_version"] == 1
    assert report["outcomes"]["green_screen"]["failure"] == outcome.failure
    assert result["reel"] is None
    # Une échec laisse le statut intact… sauf un essai déjà « verified », qui rétrograde vers « partial » (et ce
    # changement est ce que le run propose d'écrire, jamais écrit sans --catalog-update).
    assert result["updated"] == ([]
                                 if outcome.status_after == outcome.status_before else ["green_screen"])


def test_verify_refuses_a_motion_without_a_mockup_sample(mockup_project: Path, edit_settings, toolchain,
                                                         catalog) -> None:
    load_mockup_file(mockup_project / MOCKUP_FILE)

    with pytest.raises(AssetError, match="digital_zoom"):
        run_verify(edit_settings, toolchain, catalog, mockup_project, only=("digital_zoom",))


def test_verify_composes_real_windows_and_verifies_the_motions(mini_project: Path, edit_settings, toolchain,
                                                               library_root: Path, catalog) -> None:
    validate_clip(mini_project, "clip_001", edit_settings, toolchain, load_library(library_root))
    (mini_project / MOCKUP_FILE).write_text(VOICE_TEXT, encoding="utf-8")

    result = run_verify(edit_settings, toolchain, catalog, mini_project,
                        only=("digital_zoom", "checklist", "zoom_through"))
    outcomes = result["outcomes"]

    digital = outcomes["digital_zoom"]
    assert digital.status_after == "verified", digital.failure
    assert {check["name"] for check in digital.checks} == {"composé", "dépassement", "coupure", "retour"}
    assert (mini_project / "assets" / "motion_cache" / "verify" / "digital_zoom.mp4").is_file()

    checklist = outcomes["checklist"]
    assert checklist.status_after == "verified", checklist.failure
    assert {check["name"] for check in checklist.checks} == {"rendu", "composé", "signature", "lisibilité",
                                                             "cases cochées"}
    assert (mini_project / "assets" / "motion_cache" / "verify" / "checklist.mp4").is_file()

    through = outcomes["zoom_through"]
    assert through.status_after == "verified", through.failure
    assert {check["name"] for check in through.checks} == {"composé", "dépassement", "rendez-vous", "atterrissage",
                                                           "netteté", "saut de coupe"}
    assert (mini_project / "assets" / "motion_cache" / "verify" / "zoom_through.mp4").is_file()

    assert sorted(result["updated"]) == ["checklist", "digital_zoom", "zoom_through"]
    assert not (mini_project / "config").exists()
    assert result["reel"] is not None and result["reel"].is_file()
    assert result["sheets"] and all(sheet.is_file() for sheet in result["sheets"])
