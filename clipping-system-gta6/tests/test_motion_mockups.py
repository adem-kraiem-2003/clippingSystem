import sys
from pathlib import Path

import pytest

from clipper.assets import AssetError
from clipper.motion_catalog import load_catalog
from clipper.motion_mockups import (
    Backdrop,
    Mockup,
    MockupFile,
    MockupSample,
    face_crop,
    mockup_html,
    render_mockups,
    sheet_times,
)
from clipper.motion_templates import FONT_FILES, MotionEvent, MotionPage, build_motion
from clipper.styles import load_styles
from tests.test_motion_catalog import CATALOG, REPO
from tests.test_motion_templates import SAMPLES

STYLES = load_styles(REPO / "config" / "styles.yaml")
FAKE_RENDER = """import pathlib, sys
assert pathlib.Path("index.html").is_file() and pathlib.Path("backdrop_a.jpg").is_file()
pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"mp4")
"""


def mockup_file(*motion_ids: str) -> MockupFile:
    return MockupFile(backdrop_a=Backdrop(clip="clip_001", at_s=1.0, x=0.5, y=0.3),
                      backdrop_b=Backdrop(clip="clip_001", at_s=3.0), caption="MONEY",
                      motions={m: MockupSample(duration_s=SAMPLES[m][0], params=SAMPLES[m][1]) for m in motion_ids})


@pytest.fixture
def fake_hyperframes(tmp_path: Path) -> Path:
    script = tmp_path / "fake_hf.py"
    script.write_text(FAKE_RENDER, encoding="utf-8")
    if sys.platform == "win32":
        binary = tmp_path / "hyperframes.cmd"
        binary.write_text(f'@"{sys.executable}" "{script}" %*\n', encoding="utf-8")
    else:
        binary = tmp_path / "hyperframes"
        binary.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        binary.chmod(0o755)
    return binary


@pytest.fixture
def fonts(tmp_path: Path) -> Path:
    directory = tmp_path / "fonts"
    directory.mkdir()
    for name in FONT_FILES:
        (directory / name).write_bytes(b"font")
    return directory


def test_the_face_crop_keeps_the_target_aspect_and_stays_inside_the_source() -> None:
    assert face_crop((1920, 1080), (1080, 1090), 0.361, 0.28) == (1070, 1080, 158, 0)
    assert face_crop((1920, 1080), (1080, 545), 0.5, 0.28) == (1920, 969, 0, 0)
    assert face_crop((1920, 1080), (1080, 1090), 0.99, 0.5)[2] == 1920 - 1070


def test_a_half_band_mockup_shows_the_presenter_below_and_one_tick_per_sound_event() -> None:
    catalog = load_catalog(CATALOG)
    page = build_motion("checklist", SAMPLES["checklist"][1], 4.6)

    document = mockup_html("checklist", catalog.motions["checklist"], page, 4.6, 4, 13, STYLES.tones,
                           STYLES.identity.letterbox, "MONEY")

    assert 'class="mk-upper"' in document and "backdrop_low.jpg" in document
    assert document.count('class="mk-tick"') == len(page.events) and "item → text.tick / data.tick" in document
    assert "Checklist" in document and "LOT 1A · 4/13" in document and ">MONEY<" in document
    assert "top: 410px" in document and "height: 1090px" in document


def test_a_camera_mockup_uses_the_two_backdrops_and_no_overlay_backdrop() -> None:
    catalog = load_catalog(CATALOG)
    page = build_motion("zoom_through", {"at_s": 1.1}, 2.6)

    document = mockup_html("zoom_through", catalog.motions["zoom_through"], page, 2.6, 1, 13, STYLES.tones,
                           STYLES.identity.letterbox, "")

    assert 'src="backdrop_b.jpg"' in document and 'class="mk-backdrop"' not in document


def test_the_sheet_picks_four_spaced_moments_inside_each_mockup() -> None:
    page = MotionPage("", (MotionEvent("start", 0.0), MotionEvent("item", 0.85), MotionEvent("item", 1.0),
                           MotionEvent("item", 2.85), MotionEvent("end", 3.25)))

    times = sheet_times(Mockup("checklist", Path("x.mp4"), 4.6, page))

    assert len(times) == 4 and times == sorted(times)
    assert all(0.2 <= t <= 4.4 for t in times) and all(b - a >= 0.3 for a, b in zip(times, times[1:]))


def test_mockups_render_in_catalog_order_from_stills_of_the_raw_clip(mini_project: Path, toolchain, fake_hyperframes,
                                                                    fonts) -> None:
    catalog = load_catalog(CATALOG)

    mockups = render_mockups(mini_project, mockup_file("paper_cut", "checklist", "digital_zoom"), catalog, None,
                             fake_hyperframes, toolchain.ffmpeg, toolchain.ffprobe, fonts, STYLES.tones,
                             STYLES.identity.letterbox)

    assert [m.motion_id for m in mockups] == ["digital_zoom", "checklist", "paper_cut"]
    assert all(m.video.read_bytes() == b"mp4" for m in mockups)
    work = mini_project / "previews" / "motion_mockups" / "work"
    assert {p.name for p in work.glob("*.jpg")} == {"backdrop_a.jpg", "backdrop_b.jpg", "backdrop_low.jpg",
                                                   "backdrop_pix.jpg"}
    assert (work / "checklist" / "fonts" / "ariblk.ttf").is_file()


def test_unknown_motions_or_a_missing_clip_are_reported(mini_project: Path, toolchain, fake_hyperframes, fonts
                                                        ) -> None:
    catalog = load_catalog(CATALOG)
    args = (catalog, None, fake_hyperframes, toolchain.ffmpeg, toolchain.ffprobe, fonts, STYLES.tones,
            STYLES.identity.letterbox)

    with pytest.raises(AssetError, match="sans exemple : orbit"):
        render_mockups(mini_project, mockup_file("checklist"), catalog, ["orbit"], *args[2:])
    missing = mockup_file("checklist").model_copy(update={"backdrop_a": Backdrop(clip="clip_009", at_s=0)})
    with pytest.raises(AssetError, match="clip brut introuvable"):
        render_mockups(mini_project, missing, *args)
