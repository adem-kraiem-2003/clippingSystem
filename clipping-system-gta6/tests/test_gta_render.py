"""Phase 4 : mises en page à deux régions (pixels), règles de choix, repli fit_blur, fil de chat à l'instant mesuré."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.assets import generate_missing, load_library
from clipper.chat_feed import chat_page, positions, visible_until
from clipper.chat_ingest import CHAT_FILE
from clipper.chat_models import ChatMessage
from clipper.compositor import Composer, frame_plan
from clipper.config import load_settings
from clipper.edit_schema import EditPlan
from clipper.gta_config import load_gta_config
from clipper.gta_moment_intelligence.measures import FrameSignals
from clipper.gta_render import extend_render, gameplay_region
from clipper.jsonio import write_json_atomic
from clipper.plan_profiles import GTA_STAGE
from clipper.project import Project, Rights, SourceInfo, now_iso, save_project, with_stage
from clipper.reaction_signals import CUES_FILE, ReactionCue, ReactionCues
from clipper.render_models import ChatFeedSpec, ChatItem, GtaGeometry, GtaRenderSpec, LayoutSpan, Region
from clipper.resolve import ClipContext, ResolveError, resolve_edit
from clipper.timeline import map_source_time
from clipper.tracking import TrackingSample
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan

REPO = Path(__file__).resolve().parents[1]
CLIP_START = 100.0
FACE_INSIDE = Region(x=0.4, y=0.25, w=0.2, h=0.3)    # contient le visage suivi (centre 0,5 ; 0,385)
FACE_ELSEWHERE = Region(x=0.75, y=0.6, w=0.2, h=0.3)
GREEN, MAGENTA = (0, 160, 0), (255, 0, 255)


@pytest.fixture(scope="module")
def settings():
    base = load_settings(REPO / "config")
    timeline = base.pipeline.edit.timeline.model_copy(update={"min_output_s": 4})
    edit = base.pipeline.edit.model_copy(update={"timeline": timeline})
    plan = base.pipeline.plan.model_copy(update={"min_words": 3})
    return base.model_copy(update={"pipeline": base.pipeline.model_copy(update={"edit": edit, "plan": plan})})


@pytest.fixture(scope="module")
def library(tmp_path_factory):
    root = tmp_path_factory.mktemp("assets")
    for kind in ("sfx", "music", "broll"):
        (root / kind).mkdir()
        shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
    generate_missing(load_library(root), 48000)
    return load_library(root)


def context(with_faces: bool = True) -> ClipContext:
    faces = ((0.45, 0.3, 0.1, 0.17, 0.95),) if with_faces else ()
    samples = tuple(TrackingSample(t=i / 5, faces=faces, shot_change=False) for i in range(int(CLIP_DURATION * 5)))
    return ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=WORDS, gaps=GAPS, samples=samples)


def edit_plan(layout: str = "gameplay_full", chat: list[str] | None = None) -> EditPlan:
    changes = {"reframe": {"layout": layout, "no_face": "hold", "shots": []}}
    if chat:
        changes["chat"] = {"messages": [{"message_id": mid, "reason": "réaction"} for mid in chat]}
    return EditPlan.model_validate(base_plan(**changes))


def resolved(settings, library, plan: EditPlan):
    return resolve_edit(plan, context(), settings, library, "e", "s")[0]


def project(root: Path, gta: bool = True, facecam: Region | None = None, approved: bool = True) -> Path:
    for folder in ("clips_raw", "signals", "layout", "gta/moments", "transcript"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    item = Project(name="live", created_at=now_iso(), rights=Rights(status="permission"),
                   source=SourceInfo(kind="file", reference="live.mp4", title="GTA live"))
    save_project(root, with_stage(item, GTA_STAGE, {}) if gta else item)
    write_json_atomic(root / "clips_raw" / "clip_001.meta.json", {"status": "ok", "start": CLIP_START,
                                                                  "end": CLIP_START + CLIP_DURATION, "key": {}})
    if facecam is not None:
        region = [facecam.x, facecam.y, facecam.w, facecam.h]
        write_json_atomic(root / "layout" / "source_layout.json", {
            "facecam": {"region": region}, "approved": approved, "extra_masks": []})
    return root


def cue(root: Path, t: float) -> None:
    item = ReactionCue(cue_id="rc_0001", start=t, end=t + 2, peak=t + 1, markers=("no way",), loud_words=5,
                       energy_z=5.0, words_per_s=3.0, first_word="w_000001", last_word="w_000002")
    write_json_atomic(root / "signals" / CUES_FILE, ReactionCues(available=True, cues=(item,)).model_dump(mode="json"))


# --- Règles de choix -------------------------------------------------------------------------------------------------

def test_gta_layouts_are_refused_on_a_podcast_project(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path, gta=False)
    plan = edit_plan("gameplay_full")
    with pytest.raises(ResolveError, match="GTA6_LIVESTREAM"):
        extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def test_a_podcast_render_plan_is_returned_unchanged(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path, gta=False)
    plan = EditPlan.model_validate(base_plan())
    render = resolved(settings, library, plan)
    assert extend_render(render, plan, root, "clip_001", settings, context()) is render
    assert "gta" not in render.model_dump(mode="json")


@pytest.mark.parametrize("layout", ["gameplay_pip", "gameplay_facecam_stack", "reaction_stack"])
def test_without_a_validated_facecam_facecam_layouts_are_refused(tmp_path: Path, settings, library, layout) -> None:
    for approved, folder in ((False, "unapproved"), (None, "none")):
        root = project(tmp_path / folder, facecam=FACE_INSIDE if approved is False else None,
                       approved=bool(approved))
        cue(root, CLIP_START + 2)
        plan = edit_plan(layout)
        with pytest.raises(ResolveError, match="pas de facecam"):
            extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def test_a_facecam_that_is_empty_in_this_clip_is_refused(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path, facecam=FACE_ELSEWHERE)
    plan = edit_plan("gameplay_pip")
    with pytest.raises(ResolveError, match="facecam vide dans ce clip"):
        extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def test_stacked_layouts_need_a_measured_reaction_when_the_rule_is_on(tmp_path: Path, settings, library,
                                                                      monkeypatch) -> None:
    import clipper.gta_render as gta_render

    config = load_gta_config(REPO / "config")
    strict = config.model_copy(update={"render": config.render.model_copy(update={"stack_requires_reaction": True})})
    monkeypatch.setattr(gta_render, "load_gta_config", lambda _: strict)
    root = project(tmp_path, facecam=FACE_INSIDE)
    plan = edit_plan("reaction_stack")
    render = resolved(settings, library, plan)
    with pytest.raises(ResolveError, match="réaction du streamer"):
        extend_render(render, plan, root, "clip_001", settings, context())

    cue(root, CLIP_START + 2)
    extended = extend_render(render, plan, root, "clip_001", settings, context())
    assert extended.gta.facecam == FACE_INSIDE and [s.layout for s in extended.layouts] == ["reaction_stack"]
    pip = edit_plan("gameplay_pip")
    assert extend_render(resolved(settings, library, pip), pip, root, "clip_001", settings, context()).gta


def test_the_example_format_stacks_the_facecam_without_a_measured_reaction(tmp_path: Path, settings,
                                                                           library) -> None:
    # config/gta.yaml : format d'exemple du brief RUCKUS (pile sur tout le clip, plein cadre).
    root = project(tmp_path, facecam=FACE_INSIDE)
    plan = edit_plan("gameplay_facecam_stack")

    extended = extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())

    assert [s.layout for s in extended.layouts] == ["gameplay_facecam_stack"] and extended.gta.full_frame


def test_the_facecam_crop_follows_the_face_with_room_above_the_head(settings, library) -> None:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    duration = render.timeline.duration
    frame = source_frame()
    x, y, w, h = (int(v * s) for v, s in zip((FACE_ELSEWHERE.x, FACE_ELSEWHERE.y, FACE_ELSEWHERE.w, FACE_ELSEWHERE.h),
                                              (1920, 1080, 1920, 1080)))
    frame[y:y + h // 4, x:x + w] = (0, 0, 255)  # haut de la région facecam : rouge (BGR)

    def top_band(focus) -> np.ndarray:
        spec = GtaRenderSpec(facecam=FACE_ELSEWHERE, gameplay=gameplay_region(FACE_ELSEWHERE),
                             geometry=GtaGeometry(pip_width=0.3, pip_margin=0.03, stack_facecam_share=0.3,
                                                  reaction_facecam_share=0.6), action=(), fallback_share=0.0,
                             chat=None, facecam_focus=focus)
        plan = render.model_copy(update={"layouts": (LayoutSpan(start=0, end=duration, layout="gameplay_facecam_stack",
                                                                reason="test"),), "gta": spec})
        composer = Composer(plan, settings.styles, 540, 960, cv2.INTER_LINEAR, 0.5, Path("ffmpeg"))
        out = composer.compose(frame, frame_plan(plan, None, settings.styles.zoom.max_factor), 5)
        letterbox = settings.styles.identity.letterbox
        top, height = (0, 960) if letterbox is None else letterbox.band(960)
        return out[top:top + int(height * 0.3) - 4]

    def red(image: np.ndarray) -> float:
        return float(((image[..., 2] > 200) & (image[..., 1] < 60) & (image[..., 0] < 60)).mean())

    near_top = (FACE_ELSEWHERE.x + FACE_ELSEWHERE.w / 2, FACE_ELSEWHERE.y + 0.25 * FACE_ELSEWHERE.h)
    assert red(top_band(near_top)) > red(top_band(None)) + 0.05


def test_the_title_style_is_dark_text_on_a_light_box(settings) -> None:
    from clipper.ass import _overlay_colours, ass_color

    colors = settings.styles.profiles["DEFAULT"]
    text, box, border_style, _ = _overlay_colours(settings.styles.overlay_styles["title"], colors, 0)

    assert border_style == 3 and text == ass_color(colors.box) and box == ass_color(colors.primary, 0)


def test_a_gta_project_renders_full_frame_and_a_podcast_keeps_its_letterbox(tmp_path: Path, settings) -> None:
    from clipper.gta_render import profile_settings

    gta, podcast = project(tmp_path / "gta"), project(tmp_path / "podcast", gta=False)

    assert profile_settings(gta, settings).styles.identity.letterbox is None
    assert profile_settings(podcast, settings) is settings


# --- Repli fit_blur (R2)---------------------------------------------------------------------------------------------

def test_gameplay_full_falls_back_to_fit_blur_without_confident_action(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    plan = edit_plan("gameplay_full")
    extended = extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())

    assert {s.layout for s in extended.layouts} == {"fit_blur"} and extended.gta.fallback_share == 1.0


def test_gameplay_full_follows_the_action_where_it_is_confident(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    t = np.arange(0, 200, 0.25)
    steady = (t >= CLIP_START) & (t < CLIP_START + CLIP_DURATION)
    zeros = np.zeros(len(t))
    FrameSignals(t=t, cam_dx=zeros, cam_dy=zeros, cam_response=np.ones(len(t)), local_motion=np.full(len(t), 5.0),
                 moving_share=np.where(steady, 0.05, 0.0), centroid_x=np.where(steady, 0.3, np.nan),
                 centroid_y=np.where(steady, 0.6, np.nan), global_diff=np.full(len(t), 5.0),
                 luma=np.full(len(t), 100.0), warm_share=zeros, red_share=zeros, blue_share=zeros,
                 audio_flux=zeros, audio_db=np.full(len(t), -30.0), speech=np.zeros(len(t), bool)
                 ).save(root / "gta" / "moments" / "signals_test_x.npz")
    plan = edit_plan("gameplay_full")

    extended = extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())

    assert "gameplay_full" in {s.layout for s in extended.layouts} and extended.gta.fallback_share < 0.5
    assert extended.gta.action and all(abs(p.x - 0.3) < 1e-6 for p in extended.gta.action)


# --- Chat à l'instant mesuré (R3) ------------------------------------------------------------------------------------

def write_chat(root: Path, rows: list[tuple[str, float, str]]) -> None:
    lines = [ChatMessage(id=mid, t=t, t_precision_s=0.001, author="viewer_0000000001", text=text,
                         platform="youtube").model_dump_json() for mid, t, text in rows]
    (root / "signals" / CHAT_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_chat_messages_keep_their_measured_time_and_are_removed_inside_cuts(tmp_path: Path, settings,
                                                                            library) -> None:
    root = project(tmp_path)
    plan = edit_plan("gameplay_full", chat=["c_000001", "c_000002", "c_000003"])
    render = resolved(settings, library, plan)
    cut = next(t for t in np.arange(0, CLIP_DURATION, 0.05) if map_source_time(t, render.timeline) is None)
    write_chat(root, [("c_000001", CLIP_START + 1.0, "LMAO <he> & \"really\" 😂"),
                      ("c_000002", CLIP_START + cut, "inside the cut"),
                      ("c_000003", CLIP_START + 5.0, "no way")])

    chat = extend_render(render, plan, root, "clip_001", settings, context()).gta.chat

    assert [i.message_id for i in chat.items] == ["c_000001", "c_000003"] and chat.dropped == ("c_000002",)
    first = chat.items[0]
    assert first.text == "LMAO <he> & \"really\" 😂"
    assert first.start == pytest.approx(map_source_time(1.0, render.timeline), abs=1e-3)
    assert all(i.placement_error_s <= i.precision_s + 1 / render.timeline.fps for i in chat.items)
    assert all(i.start <= j.start for i, j in zip(chat.items, chat.items[1:]))


def test_an_unknown_chat_message_is_refused(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    write_chat(root, [("c_000001", CLIP_START + 1.0, "hello")])
    plan = edit_plan("gameplay_full", chat=["c_000009"])
    with pytest.raises(ResolveError, match="c_000009 absent"):
        extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def items(times: list[float], duration: float = 3.0) -> list[ChatItem]:
    return [ChatItem(message_id=f"c_{i:06d}", text=f"message {i}", source_t=t, precision_s=0.001, start=t,
                     end=t + duration, placement_error_s=0.0, highlight=False) for i, t in enumerate(times, start=1)]


def test_at_most_three_messages_are_visible_and_the_newest_is_at_the_bottom() -> None:
    feed = items([1.0, 1.5, 2.0, 2.5])
    ends = visible_until(feed, 3)
    assert ends[0] == 2.5  # poussé hors du fil par le quatrième message
    tracks = positions(feed, [40.0] * 4, ends, 10.0)
    at_two = {i: dict(track).get(2.0) for i, track in enumerate(tracks)}
    assert at_two[2] == 0.0 and at_two[1] == 50.0 and at_two[0] == 100.0


def test_the_chat_page_shows_each_message_at_its_time_with_escaped_text() -> None:
    feed = items([1.0, 4.0])
    feed[0] = feed[0].model_copy(update={"text": "<b>LMAO</b> & co"})
    spec = ChatFeedSpec(items=tuple(feed), dropped=(), region=Region(x=0.05, y=0.4, w=0.7, h=0.25), max_visible=3,
                        width=1080, height=1920, asset="x.webm", key="k")

    page = chat_page(spec, 44, 10.0)

    assert "&lt;b&gt;LMAO&lt;/b&gt; &amp; co" in page and "<b>LMAO" not in page
    assert re.search(r"10\.0000% \{ opacity: 0;", page) and re.search(r"11\.8000% \{ opacity: 1;", page)
    assert 'data-composition-id="chat-feed"' in page and "data-no-timeline" in page


# --- Pixels : chaque région au bon endroit ---------------------------------------------------------------------------

def source_frame() -> np.ndarray:
    frame = np.zeros((1080, 1920, 3), np.uint8)
    frame[:] = GREEN
    x, y, w, h = (int(v * s) for v, s in zip((FACE_ELSEWHERE.x, FACE_ELSEWHERE.y, FACE_ELSEWHERE.w, FACE_ELSEWHERE.h),
                                              (1920, 1080, 1920, 1080)))
    frame[y:y + h, x:x + w] = MAGENTA
    return frame


def magenta_share(image: np.ndarray) -> float:
    return float(((image[..., 0] > 200) & (image[..., 1] < 60) & (image[..., 2] > 200)).mean())


def composed(settings, library, layout: str) -> tuple[np.ndarray, int, int]:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    duration = render.timeline.duration
    spec = GtaRenderSpec(facecam=FACE_ELSEWHERE, gameplay=gameplay_region(FACE_ELSEWHERE),
                         geometry=GtaGeometry(pip_width=0.3, pip_margin=0.03, stack_facecam_share=0.35,
                                              reaction_facecam_share=0.6), action=(), fallback_share=0.0, chat=None)
    plan = render.model_copy(update={"layouts": (LayoutSpan(start=0, end=duration, layout=layout, reason="test"),),
                                     "gta": spec})
    composer = Composer(plan, settings.styles, 540, 960, cv2.INTER_LINEAR, 0.5, Path("ffmpeg"))
    out = composer.compose(source_frame(), frame_plan(plan, None, settings.styles.zoom.max_factor), 5)
    letterbox = settings.styles.identity.letterbox
    top, height = (0, 960) if letterbox is None else letterbox.band(960)
    return out[top:top + height], top, height


def test_gameplay_full_shows_only_the_gameplay(settings, library) -> None:
    box, _, _ = composed(settings, library, "gameplay_full")
    assert magenta_share(box) < 0.01


def test_gameplay_pip_puts_the_facecam_in_the_corner_away_from_the_action(settings, library) -> None:
    box, _, height = composed(settings, library, "gameplay_pip")  # action au centre (0,5) : coin gauche
    width = box.shape[1]
    margin, pip = int(0.03 * width) + 2, int(0.3 * width) - 4
    inset = box[margin:margin + int(pip * 0.6), margin:margin + pip]
    assert magenta_share(inset) > 0.95 and magenta_share(box[height // 2:]) < 0.01
    assert magenta_share(box[margin:margin + int(pip * 0.6), width - pip - margin:width - margin]) < 0.01


def test_the_pip_stays_in_one_corner_while_the_action_crosses_the_middle(settings, library) -> None:
    from clipper.render_models import ActionPoint

    render = resolved(settings, library, edit_plan("gameplay_full"))
    duration = render.timeline.duration
    # L'action passe d'un côté à l'autre toutes les 1,5 s, surtout à droite (médiane 0,7).
    action = tuple(ActionPoint(t=round(i * 0.25, 3), x=0.3 if (i // 6) % 3 == 0 else 0.7, y=0.5)
                   for i in range(int(duration * 4) + 1))
    spec = GtaRenderSpec(facecam=FACE_ELSEWHERE, gameplay=gameplay_region(FACE_ELSEWHERE),
                         geometry=GtaGeometry(pip_width=0.3, pip_margin=0.03, stack_facecam_share=0.35,
                                              reaction_facecam_share=0.6), action=action, fallback_share=0.0,
                         chat=None)
    plan = render.model_copy(update={"layouts": (LayoutSpan(start=0, end=duration, layout="gameplay_pip",
                                                            reason="test"),), "gta": spec})
    composer = Composer(plan, settings.styles, 540, 960, cv2.INTER_LINEAR, 0.5, Path("ffmpeg"))
    frames = frame_plan(plan, None, settings.styles.zoom.max_factor)
    letterbox = settings.styles.identity.letterbox
    top, height = (0, 960) if letterbox is None else letterbox.band(960)
    margin, pip = int(0.03 * 540) + 2, int(0.3 * 540) - 4

    sides = set()
    for index in range(0, len(frames.layout), 5):
        box = composer.compose(source_frame(), frames, index)[top:top + height]
        rows = slice(margin, margin + int(pip * 0.6))
        left, right = magenta_share(box[rows, margin:margin + pip]), magenta_share(box[rows, 540 - pip - margin:540 - margin])
        sides.add("left" if left > right else "right")

    assert sides == {"left"}  # opposé à la position médiane de l'action (à droite)


def test_the_gameplay_region_excludes_the_burned_in_facecam() -> None:
    assert gameplay_region(FACE_ELSEWHERE) == Region(x=0, y=0, w=0.75, h=1)
    assert gameplay_region(None) == Region(x=0, y=0, w=1, h=1)


@pytest.mark.parametrize(("layout", "share"), [("gameplay_facecam_stack", 0.35), ("reaction_stack", 0.6)])
def test_stacked_layouts_put_the_facecam_on_top_and_the_gameplay_below(settings, library, layout, share) -> None:
    box, _, height = composed(settings, library, layout)
    split = int(height * share)
    assert magenta_share(box[:split - 4]) > 0.95 and magenta_share(box[split + 4:]) < 0.05


# --- Rendu de démonstration (HyperFrames réel) ----------------------------------------------------------------------

@pytest.mark.slow
def test_demo_render_of_a_gta_clip_with_a_hyperframes_chat_feed(mini_project, edit_settings, toolchain,
                                                                library_root) -> None:
    from clipper.render import render_clip
    from tests.conftest import MINI_PLAN

    hyperframes = edit_settings.hardware.paths.hyperframes_bin
    if hyperframes is None or not Path(hyperframes).is_file():
        pytest.skip("HyperFrames absent")
    for folder in ("signals", "layout"):
        (mini_project / folder).mkdir(exist_ok=True)
    item = Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                   source=SourceInfo(kind="file", reference="x.mp4", title="GTA demo"))
    save_project(mini_project, with_stage(item, GTA_STAGE, {}))
    write_chat(mini_project, [("c_000001", 0.6, "LMAO he really did that"), ("c_000002", 2.7, "no way 😂")])
    plan = {**MINI_PLAN, "reframe": {"layout": "gameplay_full", "no_face": "hold", "shots": []},
            "chat": {"messages": [{"message_id": "c_000001", "reason": "rire"},
                                  {"message_id": "c_000002", "highlight": True, "reason": "surprise"}]}}
    (mini_project / "edit" / "clip_001.edit.json").write_text(json.dumps(plan), encoding="utf-8")

    result = render_clip(mini_project, "clip_001", "preview", edit_settings, toolchain, load_library(library_root))

    assert result.status == "ok", result.problems
    render = json.loads((mini_project / "edit" / "clip_001.render.json").read_text(encoding="utf-8"))
    first = render["gta"]["chat"]["items"][0]["start"]
    letterbox = edit_settings.styles.identity.letterbox
    top, height = (0, 960) if letterbox is None else letterbox.band(960)
    region = render["gta"]["chat"]["region"]
    y0, y1 = top + int(region["y"] * height), top + int((region["y"] + region["h"]) * height)

    def frame_at(t: float) -> np.ndarray:
        data = subprocess.run([str(toolchain.ffmpeg), "-v", "error", "-ss", f"{t:.3f}", "-i", str(result.path),
                               "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"],
                              capture_output=True).stdout
        return np.frombuffer(data, np.uint8).reshape(960, 540, 3)

    before = frame_at(max(0.0, first - 0.3))[y0:y1, 30:380].astype(int)
    after = frame_at(first + 0.6)[y0:y1, 30:380].astype(int)
    assert np.abs(after - before).mean() > 8  # le cartouche du chat est apparu à son instant
