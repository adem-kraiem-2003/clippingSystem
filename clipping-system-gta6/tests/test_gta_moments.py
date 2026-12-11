"""Module gta_moment_intelligence : les 10 tests de la conception (vidéos synthétiques, évaluateur scripté)."""
import ast
import json
from pathlib import Path

import numpy as np
import pytest

from clipper.gta_config import load_gta_config
from clipper.gta_moment_intelligence import ClaudeSkillAssessor, FakeAssessor, analyze_moments, measures, pipeline
from clipper.gta_moment_intelligence.assessor import Dossier, validate
from clipper.gta_moment_intelligence.contracts import (
    AssessedFactors,
    CandidateWindow,
    SignalEvidence,
    VisualAssessment,
    VisualEvidence,
)
from clipper.gta_moment_intelligence.ranking import build_moments
from clipper.gta_moment_intelligence.windows import detect_windows
from tests.gta_synth import HEIGHT, WIDTH, alive, calm_scene, make_project, square, texture, write_video, write_wav

REPO = Path(__file__).resolve().parents[1]
DURATION = 40.0
CONFIG = load_gta_config(REPO / "config").moments
BIG, CALM = texture(), calm_scene()
FACECAM = (0.7, 0.55, 0.3, 0.45)


def pan(t: float) -> np.ndarray:
    x = int(t * 30) % (BIG.shape[1] - WIDTH)
    return alive(BIG[:, x:x + WIDTH], t)


def flash_at(*moments: float):
    def frame(t: float) -> np.ndarray:
        f = CALM.copy()
        if any(m <= t < m + 0.3 for m in moments):
            f[:] = (40, 140, 255)
        return alive(f, t)
    return frame


def crossing(t: float) -> np.ndarray:
    f = CALM.copy()
    if 15 <= t < 22:
        square(f, int((t - 15) * 40), 60, 40, (255, 255, 255))
    return alive(f, t)


def police(t: float) -> np.ndarray:
    f = CALM.copy()
    if 15 <= t < 25:
        square(f, 140, 10, 30, (0, 0, 255) if int(t * 6) % 2 == 0 else (255, 0, 0))
        square(f, int((t - 15) * 25), 100, 40, (255, 255, 255))
    return alive(f, t)


def black_then_menu(t: float) -> np.ndarray:
    if t < 10:
        return np.zeros((HEIGHT, WIDTH, 3), np.uint8)
    f = np.full((HEIGHT, WIDTH, 3), 60, np.uint8)
    return square(f, 100, 60, 120, (200, 200, 200))


def agitated_face(t: float) -> np.ndarray:
    f = CALM.copy()
    if 20 <= t < 23:
        square(f, 235 + int(25 * np.sin(t * 9)), 110 + int(20 * np.cos(t * 11)), 40, (255, 0, 255))
    else:
        square(f, 250, 125, 40, (255, 0, 255))
    return alive(f, t)


@pytest.fixture(scope="module")
def media(toolchain, tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("gta_media")


def stage1(toolchain, media: Path, name: str, frame, clicks=(), masked=()):
    video = media / f"{name}.mp4"
    if not video.is_file():
        write_video(video, frame, DURATION, ffmpeg=str(toolchain.ffmpeg))
    wav = write_wav(media / f"{name}.wav", DURATION, clicks)
    signals = measures.measure_source(toolchain.ffmpeg, video, (WIDTH, HEIGHT), CONFIG.sample_fps, CONFIG.width, None,
                                      masked, wav, [{"start": 0.0, "end": DURATION}], (0.0, DURATION))
    windows, _ = detect_windows(signals, CONFIG)
    return windows, signals


def project_with(toolchain, tmp_path: Path, frame, clicks=(), name="live") -> Path:
    video = write_video(tmp_path / f"{name}.mp4", frame, DURATION, ffmpeg=str(toolchain.ffmpeg))
    return make_project(tmp_path, name, video, DURATION, clicks)


def good_reply(category: str = "crash_explosion"):
    def script(dossier: Dossier, errors) -> dict:
        frames, window = dossier.frames, dossier.window
        name, t = frames[len(frames) // 2]
        return {"category": category, "description": "A car slams into a wall and bursts into flames.",
                "visual_evidence": [{"t": t, "frame": name, "observation": "Orange fireball over the car."}],
                "gameplay_interest_score": 0.9, "visual_potential_score": 0.8, "confidence": 0.8,
                "factors": {"unexpectedness": 0.8, "visual_clarity": 0.7, "intensity": 0.9,
                            "narrative_completeness": 0.6, "standalone_value": 0.7},
                "setup_start": frames[0][1], "event_start": max(frames[0][1], window.start), "peak_time": window.peak,
                "resolution_end": frames[-1][1], "before": "Driving fast.", "after": "The car is on fire.",
                "recommended_clip_format": "CRAZY_GAMEPLAY", "reason": "A sudden, clearly visible crash."}
    return script


# 1
def test_a_camera_pan_alone_opens_no_window(toolchain, media: Path) -> None:
    windows, signals = stage1(toolchain, media, "pan", pan)
    assert np.abs(signals.cam_dx).max() > 0.02
    assert windows == []


# 2
def test_a_warm_flash_with_a_bang_opens_a_crash_window(toolchain, media: Path) -> None:
    windows, _ = stage1(toolchain, media, "flash", flash_at(20.0), clicks=(20.0,))
    assert len(windows) == 1
    window = windows[0]
    assert window.start <= 20.0 <= window.end and {"shock", "audio"} <= set(window.families)
    assert window.hint == "crash_explosion"
    assert {e.signal for e in window.evidence} >= {"warm_flash", "audio_transient"}


# 3
def test_an_object_crossing_a_still_camera_is_local_motion(toolchain, media: Path) -> None:
    windows, signals = stage1(toolchain, media, "crossing", crossing)
    during = (signals.t >= 15.5) & (signals.t < 21.5)
    assert signals.moving_share[during].min() > 0.01 > signals.moving_share[signals.t < 14].max()
    assert np.abs(signals.cam_dx).max() < 0.005
    assert windows == []  # une seule famille de signaux : pas de fenêtre


# 4
def test_alternating_red_and_blue_lights_with_motion_hint_a_police_chase(toolchain, media: Path) -> None:
    windows, _ = stage1(toolchain, media, "police", police)
    assert [w.hint for w in windows] == ["police_chase"]
    assert {"police", "motion"} <= set(windows[0].families) and 15 <= windows[0].peak <= 25


# 5
def test_a_black_screen_then_a_frozen_menu_is_excluded(toolchain, media: Path) -> None:
    windows, _ = stage1(toolchain, media, "menu", black_then_menu, clicks=(10.0,))
    assert windows == []


# 6
def test_two_peaks_four_seconds_apart_make_one_moment(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0, 24.0), clicks=(20.0, 24.0))

    result = analyze_moments(project, CONFIG, toolchain, FakeAssessor(good_reply()))

    assert result.windows_detected == 1 and len(result.moments) == 1
    moment = result.moments[0]
    assert moment.category == "crash_explosion" and moment.assessor == "fake"
    assert moment.start_time <= 20.0 and moment.end_time >= 24.0


# 7
def test_an_assessment_citing_a_missing_frame_is_refused(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0), clicks=(20.0,))

    def invented(dossier, errors):
        reply = good_reply()(dossier, errors)
        reply["visual_evidence"] = [{"t": 20.0, "frame": "frame_99.jpg", "observation": "A fireball."}]
        return reply

    assessor = FakeAssessor(invented)
    result = analyze_moments(project, CONFIG, toolchain, assessor)

    assert len(assessor.calls) == 2  # une correction, puis refus
    assert result.rejected and "frame_99.jpg absente" in " ".join(result.rejected[0].errors)
    assert result.moments[0].category == "unclassified" and result.moments[0].assessor == "none"


def test_a_corrected_assessment_is_accepted_on_the_retry(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0), clicks=(20.0,))

    def corrected(dossier, errors):
        reply = good_reply()(dossier, errors)
        if not errors:
            reply["description"] = "You can hear a loud explosion."
        return reply

    assessor = FakeAssessor(corrected)
    result = analyze_moments(project, CONFIG, toolchain, assessor)

    assert len(assessor.calls) == 2 and not result.rejected and result.moments[0].assessor == "fake"


# 8
def test_a_strong_gameplay_moment_needs_no_chat_or_speech(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, police, name="silent")
    assert not (project / "signals" / "chat.jsonl").exists() and not (project / "transcript" / "words.json").exists()

    result = analyze_moments(project, CONFIG, toolchain, FakeAssessor(good_reply("police_chase")))

    best = result.moments[0]
    assert best.rank == 1 and best.category == "police_chase" and best.gameplay_interest_score >= 0.8


# 9
def test_a_second_run_neither_decodes_nor_reassesses(toolchain, tmp_path: Path, monkeypatch) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0), clicks=(20.0,))
    first = analyze_moments(project, CONFIG, toolchain, FakeAssessor(good_reply()))

    def forbidden(*args, **kwargs):
        raise AssertionError("aucun décodage ni extraction attendu à la seconde exécution")

    monkeypatch.setattr(measures, "decode_frames", forbidden)
    monkeypatch.setattr(pipeline, "_extract_frame", forbidden)
    second_assessor = FakeAssessor(lambda dossier, errors: pytest.fail("aucune évaluation attendue"))
    second = analyze_moments(project, CONFIG, toolchain, second_assessor)

    assert second_assessor.calls == [] and second.moments == first.moments


# 10
def test_a_moving_face_inside_the_masked_facecam_opens_no_window(toolchain, media: Path) -> None:
    unmasked, _ = stage1(toolchain, media, "facecam", agitated_face, clicks=(20.5,))
    masked, _ = stage1(toolchain, media, "facecam", agitated_face, clicks=(20.5,), masked=(FACECAM,))

    assert unmasked and masked == []


def test_the_module_imports_no_other_agent() -> None:
    forbidden = ("clipper.humor", "clipper.chat", "clipper.reaction", "clipper.value_agents",
                 "clipper.candidate_fusion", "clipper.clip_strategy", "clipper.agent_orchestrator", "clipper.llm")
    package = REPO / "src" / "clipper" / "gta_moment_intelligence"
    for path in package.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else (
                [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            assert not any(n.startswith(forbidden) for n in names), f"{path.name} importe {names}"


def test_without_an_assessment_a_window_stays_unclassified_and_pending(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0), clicks=(20.0,))

    result = analyze_moments(project, CONFIG, toolchain, ClaudeSkillAssessor())

    moment = result.moments[0]
    assert result.pending == (moment.window_id,) and moment.category == "unclassified"
    assert moment.confidence <= CONFIG.unassessed_max_confidence and moment.visual_evidence == ()
    dossier = project / "gta" / "moments" / "dossiers" / moment.window_id
    assert len(list(dossier.glob("frame_*.jpg"))) == CONFIG.frames_per_dossier
    assert (dossier / "sheet.jpg").is_file() and (dossier / "request.json").is_file()


def test_the_skill_answer_is_checked_corrected_once_then_cached(toolchain, tmp_path: Path) -> None:
    project = project_with(toolchain, tmp_path, flash_at(20.0), clicks=(20.0,))
    first = analyze_moments(project, CONFIG, toolchain, ClaudeSkillAssessor())
    window_id = first.pending[0]
    folder = project / "gta" / "moments" / "dossiers" / window_id
    request = json.loads((folder / "request.json").read_text(encoding="utf-8"))
    window = CandidateWindow.model_validate(request["window"])
    dossier = Dossier(window, folder, tuple((f["frame"], f["t"]) for f in request["frames"]), request["sheet"])
    answer = good_reply()(dossier, ())

    (folder / "assessment.json").write_text(json.dumps({**answer, "reason": "We hear the crash."}), encoding="utf-8")
    refused = analyze_moments(project, CONFIG, toolchain, ClaudeSkillAssessor())
    assert refused.pending == (window_id,) and (folder / "errors.json").is_file()
    assert (folder / "assessment.rejected.json").is_file() and not (folder / "assessment.json").exists()

    (folder / "assessment.json").write_text(json.dumps(answer), encoding="utf-8")
    accepted = analyze_moments(project, CONFIG, toolchain, ClaudeSkillAssessor())
    assert not accepted.pending and accepted.moments[0].assessor == "claude_skill"
    assert accepted.moments[0].category == "crash_explosion"


def _window(window_id: str, start: float, peak: float, end: float, hint=None) -> CandidateWindow:
    evidence = (SignalEvidence(signal="local_motion", t=peak, value=10.0, z=6.0),)
    return CandidateWindow(window_id=window_id, start=start, end=end, peak=peak, families=("motion", "audio"),
                           primary="motion", strength=8.0, hint=hint, evidence=evidence)


def _assessment(category: str, setup: float, event: float, peak: float, end: float) -> VisualAssessment:
    return VisualAssessment(category=category, description="d", visual_evidence=(
        VisualEvidence(t=peak, frame="frame_06.jpg", observation="o"),), gameplay_interest_score=0.8,
        visual_potential_score=0.7, confidence=0.8, factors=AssessedFactors(
            unexpectedness=0.7, visual_clarity=0.7, intensity=0.8, narrative_completeness=0.6, standalone_value=0.7),
        setup_start=setup, event_start=event, peak_time=peak, resolution_end=end, recommended_clip_format=None,
        reason="r")


def test_a_chase_that_ends_in_a_crash_stays_one_chase_with_the_crash_as_peak() -> None:
    chase, crash = _window("gtw_0001", 10, 15, 30), _window("gtw_0002", 25, 27, 32)
    judged = [(chase, _assessment("police_chase", 5, 10, 15, 30), "fake"),
              (crash, _assessment("crash_explosion", 24, 26, 27, 34), "fake")]

    moments = build_moments(judged, [chase, crash], CONFIG, 120.0)

    assert len(moments) == 1
    assert moments[0].category == "police_chase" and moments[0].narrative_context.peak_time == 27
    assert moments[0].start_time == 5 and moments[0].end_time == 34


def test_claims_about_sound_are_refused(tmp_path: Path) -> None:
    (tmp_path / "frame_06.jpg").write_bytes(b"x")
    dossier = Dossier(_window("gtw_0001", 10, 15, 20), tmp_path, (("frame_06.jpg", 15.0),), None)
    reply = _assessment("crash_explosion", 10, 12, 15, 20).model_copy(update={"reason": "We hear a loud bang."})

    assessment, errors = validate(reply, dossier, 120.0)

    assert assessment is None and "son ou la parole" in errors[0]
