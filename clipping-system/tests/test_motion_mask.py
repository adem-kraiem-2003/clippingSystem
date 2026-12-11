"""Vérification du détourage (lot 2 : frame_break, green_screen, couch_wall) : module motion_mask branché dans
motion_verify par le vrai chemin de production (compositeur, encodage, mesures). Les tests rapides injectent un
segmenteur factice (masque géométrique constant) ; les tests lents utilisent le vrai modèle u2net_human_seg."""
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.assets import load_library
from clipper.motion_mask import (
    BINARY,
    MaskError,
    MaskModel,
    checks_for,
    compose_couch_wall,
    compose_frame_break,
    compose_green_screen,
    effect_weight,
    green_background,
    prepare_masks,
    quality_report,
)
from clipper.motion_mockups import MOCKUP_FILE
from clipper.motion_verify import run_verify
from clipper.render import validate_clip

from tests.test_motion_verify import catalog as catalog  # noqa: F401

REPO = Path(__file__).resolve().parents[1]

FRAME_BREAK_SAMPLE = """backdrop_a: {clip: clip_001, at_s: 3.0}
backdrop_b: {clip: clip_001, at_s: 5.0}
motions:
  frame_break:
    duration_s: 2.5
    params: {at_s: 1.0, hold_s: 0.9, factor: 1.35}
"""

GREEN_SCREEN_SAMPLE = """backdrop_a: {clip: clip_001, at_s: 3.0}
backdrop_b: {clip: clip_001, at_s: 5.0}
motions:
  green_screen:
    duration_s: 3.2
    params: {at_s: 1.0, hold_s: 1.6, image: web_nba_game}
"""

COUCH_WALL_SAMPLE = """backdrop_a: {clip: clip_001, at_s: 3.0}
backdrop_b: {clip: clip_001, at_s: 5.0}
motions:
  couch_wall:
    duration_s: 4.0
    params: {at_s: 1.0, hold_s: 2.0, text: NBA or bust}
"""


@pytest.fixture(scope="module")
def broll_root(library_root: Path) -> Path:
    """L'image de fond du green screen, copiée dans la bibliothèque d'essai (la bibliothèque réelle ne copie que le
    yaml, jamais les fichiers)."""
    shutil.copy(REPO / "assets" / "broll" / "web_nba_game.jpg", library_root / "broll" / "web_nba_game.jpg")
    return library_root


@pytest.fixture(scope="module")
def mask_video(toolchain, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Vidéo d'épreuve : dégradés lents (contenus réguliers à l'échelle de la fenêtre), comme un vrai décor."""
    path = tmp_path_factory.mktemp("motion_mask") / "mask.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error",
                    "-f", "lavfi", "-i", "gradients=size=320x180:speed=0.01:duration=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=6",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(path)], check=True)
    return path


@pytest.fixture
def mask_project(tmp_path: Path, mask_video: Path, mini_project: Path) -> Path:
    shutil.copy(mask_video, mini_project / "clips_raw" / "clip_001_source.mp4")
    return mini_project


class FakeSegmenter:
    """Segmenteur factice : la personne est une colonne du cadre, identique image par image (la part du haut et du bas
    se règle : frame_break demande une tête près du haut de la bande, couch_wall un mur libre au-dessus)."""

    def __init__(self, top: float = 0.35, bottom: float = 0.93) -> None:
        self.top = top
        self.bottom = bottom
        self.calls = 0

    def __call__(self, bands) -> list[np.ndarray]:
        self.calls += 1
        masks = []
        for band in bands:
            mask = np.zeros(band.shape[:2], np.uint8)
            mask[round(self.top * band.shape[0]):round(self.bottom * band.shape[0]),
                 round(0.35 * band.shape[1]):round(0.65 * band.shape[1])] = 255
            masks.append(mask)
        return masks


def _write_trigger(mockup: Path, text: str) -> None:
    mockup.write_text(text, encoding="utf-8")


def _gradient_canvas() -> np.ndarray:
    rows = np.linspace(0, 255, 1920, dtype=np.uint8)[:, None]
    return np.broadcast_to(rows[:, :, None], (1920, 1080, 3)).copy()


def test_effect_weight_rises_holds_and_fades() -> None:
    at, hold, total, ramp = 1.0, 0.9, 2.15, 0.3

    assert effect_weight(0.0, at, hold, total, ramp) == 0.0
    assert effect_weight(0.85, at, hold, total, ramp) == pytest.approx(0.5)
    assert effect_weight(0.7, at, hold, total, ramp) == 0.0
    assert effect_weight(1.0, at, hold, total, ramp) == 1.0
    assert effect_weight(1.4, at, hold, total, ramp) == 1.0
    assert effect_weight(2.025, at, hold, total, ramp) == pytest.approx(0.5)
    assert effect_weight(2.15, at, hold, total, ramp) == pytest.approx(0.0)


def test_quality_report_refuses_empty_and_unstable_masks() -> None:
    solid = np.zeros((40, 60), np.uint8)
    solid[12:30, 18:40] = 255

    metrics, problems = quality_report([solid, solid, solid])

    assert not problems and metrics["empty_share"] == 0.0

    _, problems = quality_report([np.zeros((40, 60), np.uint8) for _ in range(3)])

    assert problems

    left = np.zeros((40, 60), np.uint8)
    left[:, :30] = 255
    right = np.zeros((40, 60), np.uint8)
    right[:, 30:] = 255

    metrics, problems = quality_report([left, right, left])

    assert problems and metrics["stable_share"] == 0.0


def test_prepare_masks_is_cached_by_key_and_reused(tmp_path: Path) -> None:
    bands = [np.full((8, 12, 3), 40 + 10 * i, np.uint8) for i in range(3)]
    calls = []

    def segment(items):
        calls.append(len(items))
        return [np.full((8, 12), 255, np.uint8) for _ in items]

    key = prepare_masks(tmp_path / "masks", "frame_break", "sha-test", "fp", bands, segment).key

    assert calls == [3]

    def refuse(_bands):
        raise AssertionError("segmentation relancée alors que le cache suffit")

    again = prepare_masks(tmp_path / "masks", "frame_break", "sha-test", "fp", bands, refuse)

    assert again.key == key and (again.masks[0] > BINARY).all()

    other = prepare_masks(tmp_path / "masks", "frame_break", "sha-test", "fp2", bands, segment)

    assert other.key != key and calls == [3, 3]


def test_composites_are_clean_at_the_pixel_level() -> None:
    band = (410, 1200)
    canvas = np.full((1920, 1080, 3), 20, np.uint8)
    background = np.full((band[1], 1080, 3), 200, np.uint8)

    laid = compose_green_screen(canvas, band, np.zeros((band[1], 1080), np.uint8), background, 1.0, 1.0)

    assert (np.abs(laid[band[0]:band[0] + band[1], :350].astype(np.int16) - 200) <= 2).all()

    mask = np.zeros((band[1], 1080), np.uint8)
    mask[:, 400:700] = 255

    swapped = compose_green_screen(np.full((1920, 1080, 3), 20, np.uint8), band, mask, background, 1.0, 1.0)

    assert (np.abs(swapped[band[0]:band[0] + band[1], 400:700].astype(np.int16) - 20) <= 2).all()
    assert (np.abs(swapped[band[0]:band[0] + band[1], :350].astype(np.int16) - 200) <= 2).all()

    canvas = _gradient_canvas()
    person = np.zeros((band[1], 1080), np.uint8)
    person[:, 380:720] = 255

    assert np.array_equal(compose_frame_break(canvas.copy(), band, person, {}, 0.0), canvas)

    grown = compose_frame_break(canvas.copy(), band, person, {"factor": 1.35}, 1.0)

    assert int(np.count_nonzero(np.any(
        grown[band[0]:band[0] + band[1]] != canvas[band[0]:band[0] + band[1]], axis=2))) > 5000
    assert np.array_equal(grown[band[0]:band[0] + band[1], :320], canvas[band[0]:band[0] + band[1], :320])
    assert np.array_equal(grown[band[0]:band[0] + band[1], 781:], canvas[band[0]:band[0] + band[1], 781:])

    canvas = _gradient_canvas()
    person = np.zeros((band[1], 1080), np.uint8)
    person[420:1116, 380:700] = 255
    rect = (65, 410, 540, 770)

    painted = compose_couch_wall(canvas, band, person, {"text": "NBA"}, 1.0, rect)

    assert np.any(painted[rect[1]:rect[3], rect[0]:rect[2]] > 140)
    assert np.array_equal(painted[band[0]:band[0] + band[1], :, 900:], canvas[band[0]:band[0] + band[1], :, 900:])

    with pytest.raises(MaskError, match="texte absent"):
        compose_couch_wall(canvas, band, person, {}, 1.0, rect)


def test_green_background_requires_a_known_image(library_root: Path) -> None:
    with pytest.raises(MaskError, match="absente"):
        green_background({"image": "unknown_id"}, library_root, (410, 1200))

    with pytest.raises(MaskError, match="vidéo"):
        green_background({"image": "pr_street_drive"}, library_root, (410, 1200))


def test_frame_break_verifies_with_a_fake_segmenter(mask_project: Path, edit_settings, toolchain, broll_root,
                                                    catalog) -> None:
    validate_clip(mask_project, "clip_001", edit_settings, toolchain, load_library(broll_root))
    _write_trigger(mask_project / MOCKUP_FILE, FRAME_BREAK_SAMPLE)

    result = run_verify(edit_settings, toolchain, catalog, mask_project, only=("frame_break",),
                        segmenter=FakeSegmenter(top=0.02, bottom=0.88))
    outcome = result["outcomes"]["frame_break"]

    assert outcome.status_after == "verified", outcome.failure
    assert {check["name"] for check in outcome.checks} == {"composé", "détourage", "dépassement", "atterrissage",
                                                           "visage au poste"}
    assert (mask_project / "assets" / "motion_cache" / "verify" / "frame_break.mp4").is_file()
    cache = mask_project / "assets" / "motion_cache" / "masks" / "frame_break"
    assert cache.is_dir() and len(list(cache.iterdir())) == 1
    assert result["reel"] is not None and result["sheets"]


def test_green_screen_verifies_with_a_fake_segmenter(mask_project: Path, edit_settings, toolchain, broll_root,
                                                     catalog) -> None:
    validate_clip(mask_project, "clip_001", edit_settings, toolchain, load_library(broll_root))
    _write_trigger(mask_project / MOCKUP_FILE, GREEN_SCREEN_SAMPLE)

    result = run_verify(edit_settings, toolchain, catalog, mask_project, only=("green_screen",),
                        segmenter=FakeSegmenter())
    outcome = result["outcomes"]["green_screen"]

    assert outcome.status_after == "verified", outcome.failure
    assert {check["name"] for check in outcome.checks} == {"composé", "détourage", "personne préservée",
                                                           "fond remplacé", "sous-titres lisibles", "retour"}
    assert (mask_project / "assets" / "motion_cache" / "verify" / "green_screen.mp4").is_file()


def test_couch_wall_verifies_with_a_fake_segmenter(mask_project: Path, edit_settings, toolchain, broll_root,
                                                   catalog) -> None:
    validate_clip(mask_project, "clip_001", edit_settings, toolchain, load_library(broll_root))
    _write_trigger(mask_project / MOCKUP_FILE, COUCH_WALL_SAMPLE)

    result = run_verify(edit_settings, toolchain, catalog, mask_project, only=("couch_wall",),
                        segmenter=FakeSegmenter())
    outcome = result["outcomes"]["couch_wall"]

    assert outcome.status_after == "verified", outcome.failure
    assert {check["name"] for check in outcome.checks} == {"composé", "détourage", "texte posé", "visage dégagé",
                                                           "mur assez uni", "retour"}
    assert (mask_project / "assets" / "motion_cache" / "verify" / "couch_wall.mp4").is_file()


def test_mask_motion_without_a_model_fails_honestly(mask_project: Path, edit_settings, toolchain, broll_root,
                                                    catalog) -> None:
    validate_clip(mask_project, "clip_001", edit_settings, toolchain, load_library(broll_root))
    _write_trigger(mask_project / MOCKUP_FILE, FRAME_BREAK_SAMPLE)
    settings = edit_settings.model_copy(update={"hardware": edit_settings.hardware.model_copy(
        update={"paths": edit_settings.hardware.paths.model_copy(update={"mask_model": None})})})
    status = catalog.motions["frame_break"].status

    result = run_verify(settings, toolchain, catalog, mask_project, only=("frame_break",))
    outcome = result["outcomes"]["frame_break"]

    assert outcome.status_before == status
    assert outcome.status_after == ("partial" if status == "verified" else status)
    assert "paths.mask_model" in outcome.failure
    assert "plan rendu introuvable" not in outcome.failure


def test_checks_for_refuses_an_unknown_technique(tmp_path: Path) -> None:
    video = tmp_path / "hopeful.mp4"
    video.write_bytes(b"")
    bands = [np.zeros((1200, 1080, 3), np.uint8)]
    masks = [np.zeros((1200, 1080), np.uint8)]

    with pytest.raises(MaskError, match="inconnues"):
        checks_for("unknow", video, 30.0, (410, 1200), masks, bands, {}, None, (0.0, 1.0))


@pytest.mark.slow
def test_the_real_model_cuts_a_person_from_a_band(edit_settings) -> None:
    model_path = edit_settings.hardware.paths.mask_model
    if model_path is None or not model_path.is_file():
        pytest.skip("modèle de détourage absent de cette machine")

    band = np.full((1200, 1080, 3), 235, np.uint8)
    band[360:1080, 380:720] = (80, 140, 60)
    masks = MaskModel(model_path).masks([band, band])

    assert len(masks) == 2
    for mask in masks:
        assert set(np.unique(mask)) <= {0, 255}
        # Un rectangle synthétique ne promet pas une personne ; la borne haute évite un détourage délirant.
        assert float(np.mean(mask > BINARY)) < 0.97
    # Deux bandes identiques donnent le même détourage : le modèle est déterministe sur son entrée.
    assert np.array_equal(masks[0], masks[1])
