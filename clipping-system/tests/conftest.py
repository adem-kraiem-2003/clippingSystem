import json
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.assets import generate_missing, load_library
from clipper.campaigns import DurationRule
from clipper.config import Settings, load_hardware_config, load_settings
from clipper.edit_store import edit_file
from clipper.env import Toolchain, configure_environment
from clipper.jsonio import write_json_atomic
from clipper.project import Project, Rights, SourceInfo, now_iso, save_project
from clipper.watermark import install_watermark
from tests.edit_fixtures import w

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def make_settings() -> Callable[[Path], Settings]:
    base = load_settings(REPO / "config")

    def with_projects_dir(projects_dir: Path) -> Settings:
        paths = base.hardware.paths.model_copy(update={"projects_dir": projects_dir})
        hardware = base.hardware.model_copy(update={"paths": paths})
        return base.model_copy(update={"hardware": hardware})

    return with_projects_dir


@pytest.fixture(scope="session")
def toolchain() -> Toolchain:
    config = load_hardware_config(REPO / "config" / "hardware.yaml")
    if not config.paths.ffmpeg_bin.is_dir():
        pytest.skip("FFmpeg absent de cette machine")
    return configure_environment(config.paths)


@pytest.fixture(scope="session")
def sample_video(toolchain: Toolchain, tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("media") / "sample.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25:duration=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=6",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(path)], check=True)
    return path


MINI_WORDS = [w(1, "So", 0.2, 0.4), w(2, "the", 0.45, 0.6), w(3, "plan", 0.65, 1.0), w(4, "is", 1.05, 1.2),
         w(5, "simple.", 1.25, 1.8), w(6, "We", 2.6, 2.8), w(7, "go", 2.85, 3.0), w(8, "up", 3.05, 3.3),
         w(9, "and", 3.35, 3.5), w(10, "fly.", 3.55, 4.1), w(11, "Nobody", 4.6, 4.9), w(12, "believed", 4.95, 5.3),
         w(13, "me.", 5.35, 5.8)]
MINI_GAPS = [{"start": 0.0, "end": 0.18}, {"start": 1.85, "end": 2.55}, {"start": 4.15, "end": 4.55},
        {"start": 5.85, "end": 6.0}]
MINI_PLAN = {
    "schema_version": 1, "clip_id": "clip_001",
    "analysis": {"types": ["story"], "emotion": "excited", "pace": "medium", "summary": "plan puis chute",
                 "moments": [{"at": "w_000011", "kind": "payoff", "note": "personne ne l'a cru"}]},
    "style": {"strategy": "FAST_PACED", "profile": "ENERGETIC", "reason": "rapide"},
    "structure": {"start": "w_000001", "end": "w_000013:end", "teaser": None,
                  "payoff": {"start": "w_000011", "end": "w_000013:end"},
                  "ending": {"type": "fade_out", "duration_s": 0.5}},
    "cuts": [],
    "pauses": {"tighten_over_s": 0.5, "keep_s": 0.2, "keep_after": [], "reason": "rythme"},
    "reframe": {"layout": "center", "no_face": "center",
                "shots": [{"at": "w_000011", "layout": "fit_blur", "reason": "montrer tout le cadre"}]},
    "zooms": [{"at": "w_000011", "until": "w_000013:end", "strength": "medium", "ease": "smooth", "reason": "chute"}],
    "captions": {"enabled": True, "preset": "bold_highlight", "position": "lower_middle",
                 "emphasis": ["w_000010"], "hide": [], "corrections": {}},
    "text_overlays": [{"text": "THE PLAN", "at": "@start", "until": "w_000005:end", "style": "headline",
                       "position": "top", "animation": "pop", "purpose": "hook"}],
    "broll": [{"at": "w_000006", "until": "w_000010:end", "reason": "chiffre", "suggestion": "ciel",
               "source": {"kind": "card", "title": "WE GO UP", "subtitle": "and we fly"}, "layout": "top_half"}],
    "sfx": [{"at": "w_000011", "sound": "whoosh", "variant": None, "level": "subtle", "reason": "entrée"}],
    "music": {"enabled": True, "track": "pulse_upbeat", "volume": "low", "offset_s": 0, "ducking": True,
              "fade_in_s": 0.3, "fade_out_s": 0.5, "reason": "énergie"},
    "audio": {"noise_reduction": "light", "normalize": True},
    "graphics": {"progress_bar": True},
    "transformation": {"original": "extrait de test", "added_value": "accroche, carte, rythme"},
}


@pytest.fixture(scope="module")
def library_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("assets")
    for kind in ("sfx", "music", "broll"):
        (root / kind).mkdir()
        shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
    generate_missing(load_library(root), 48000)
    return root


@pytest.fixture
def edit_settings(library_root: Path):
    base = load_settings(REPO / "config")
    edit = base.pipeline.edit.model_copy(update={
        "timeline": base.pipeline.edit.timeline.model_copy(update={"min_output_s": 3})})
    pipeline = base.pipeline.model_copy(update={"edit": edit,
                                                "plan": base.pipeline.plan.model_copy(update={"min_words": 3})})
    paths = base.hardware.paths.model_copy(update={"assets_dir": library_root})
    return base.model_copy(update={"pipeline": pipeline,
                                   "hardware": base.hardware.model_copy(update={"paths": paths})})


@pytest.fixture
def mini_project(tmp_path: Path, sample_video: Path) -> Path:
    root = tmp_path / "demo"
    for folder in ("clips_raw", "transcript", "edit"):
        (root / folder).mkdir(parents=True)
    shutil.copy(sample_video, root / "clips_raw" / "clip_001_source.mp4")
    write_json_atomic(root / "clips_raw" / "clip_001.meta.json", {"status": "ok", "start": 0.0, "end": 6.0,
                                                                 "key": {"test": 1}})
    write_json_atomic(root / "clips_raw" / "clip_001_words.json", MINI_WORDS)
    write_json_atomic(root / "transcript" / "gaps.json", MINI_GAPS)
    edit_file(root, "clip_001").write_text(json.dumps(MINI_PLAN), encoding="utf-8")
    return root


CAMPAIGN = "curious_mike"


def compliant_plan() -> dict:
    return {**MINI_PLAN, "sfx": [], "broll": [], "music": {"enabled": False, "reason": "audio du podcast seul"}}


@pytest.fixture
def campaign_settings(edit_settings, library_root: Path):
    campaign = edit_settings.campaigns[CAMPAIGN].model_copy(update={
        "duration": DurationRule(min_s=3, max_s=60, aim_min_s=3, aim_max_s=50)})
    image = np.zeros((250, 1000, 4), np.uint8)
    image[:, :, :3] = 255
    image[60:190, 60:940, 3] = 255
    supplied = library_root / "supplied_mark.png"
    cv2.imencode(".png", image)[1].tofile(str(supplied))
    install_watermark(library_root, campaign.watermark, supplied)
    return edit_settings.model_copy(update={"campaigns": {CAMPAIGN: campaign}})


@pytest.fixture
def campaign_project(mini_project: Path) -> Path:
    edit_file(mini_project, "clip_001").write_text(json.dumps(compliant_plan()), encoding="utf-8")
    save_project(mini_project, Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                                       source=SourceInfo(kind="file", reference="x.mp4", title="Trae Young Opens Up"),
                                       campaign=CAMPAIGN))
    return mini_project
