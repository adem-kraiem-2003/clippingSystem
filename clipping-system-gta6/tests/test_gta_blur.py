"""Zones floutées (profil GTA) : le chat des spectateurs incrusté dans l'image source devient illisible, quel que soit
le cadrage ; rien d'autre ne change ; section absente des plans podcast."""
from pathlib import Path

import cv2
import numpy as np
import pytest
from pydantic import ValidationError

from clipper.compositor import ZONE_FEATHER, Composer, blur_zones, frame_plan
from clipper.edit_schema import EditPlan
from clipper.gta_render import extend_render, gameplay_region
from clipper.render_models import ActionPoint, GtaGeometry, GtaRenderSpec, LayoutSpan, Region
from clipper.resolve import ResolveError
from tests.edit_fixtures import base_plan
from tests.test_gta_render import (  # noqa: F401  (fixtures réutilisées)
    FACE_ELSEWHERE,
    context,
    library,
    project,
    resolved,
    settings,
)

CHAT = Region(x=0.0, y=0.63, w=0.27, h=0.37)


def chat_frame() -> np.ndarray:
    """Image grise avec, en bas à gauche, des lignes de texte blanc (comme un chat incrusté)."""
    frame = np.full((1080, 1920, 3), 90, np.uint8)
    for i, y in enumerate(range(720, 1070, 24)):
        cv2.putText(frame, f"user{i}: NIGGA FUCK YO LEG {i}", (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(frame, "GAMEPLAY", (900, 300), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    return frame


def detail(image: np.ndarray) -> float:
    """Netteté (variance du laplacien) : élevée pour du texte lisible, quasi nulle une fois flouté."""
    return float(cv2.Laplacian(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())


def zone_pixels(image: np.ndarray, zone: Region) -> np.ndarray:
    h, w = image.shape[:2]
    return image[round(zone.y * h):round((zone.y + zone.h) * h), round(zone.x * w):round((zone.x + zone.w) * w)]


def test_the_burned_in_chat_becomes_unreadable_and_the_rest_is_untouched() -> None:
    frame = chat_frame()

    out = blur_zones(frame, (CHAT,))

    assert detail(zone_pixels(out, CHAT)) < 0.02 * detail(zone_pixels(frame, CHAT))
    feather = round(ZONE_FEATHER * 1920)
    right = round((CHAT.x + CHAT.w) * 1920) + feather
    top = round(CHAT.y * 1080) - feather
    assert np.array_equal(out[:, right:], frame[:, right:])  # le jeu à droite du chat
    assert np.array_equal(out[:top], frame[:top])            # le jeu au-dessus du chat
    assert np.array_equal(frame, chat_frame())               # l'image source n'est pas modifiée


def test_a_mosaic_zone_erases_the_shape_and_leaves_the_rest_untouched() -> None:
    from clipper.compositor import MOSAIC_CELL, mosaic_zones

    frame = chat_frame()
    zone = Region(x=0.30, y=0.66, w=0.40, h=0.34)

    out = mosaic_zones(frame, (zone,))

    inside = zone_pixels(out, zone)
    cell = round(MOSAIC_CELL * 1920)
    block = inside[:cell, :cell]
    assert np.all(block == block[0, 0])  # chaque case est d'une seule couleur
    x0, y0 = round(zone.x * 1920), round(zone.y * 1080)
    assert np.array_equal(out[:y0], frame[:y0]) and np.array_equal(out[:, :x0], frame[:, :x0])


def test_mosaic_zones_reach_the_render_plan_and_blur_zones_keep_their_form(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    zones = [{"x": 0, "y": 0.63, "w": 0.27, "h": 0.37, "reason": "chat"},
             {"x": 0.3, "y": 0.66, "w": 0.4, "h": 0.34, "reason": "nudité", "style": "mosaic"}]
    plan = EditPlan.model_validate(base_plan(blur=zones))

    extended = extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())

    assert extended.gta.blurred == (CHAT,)
    assert extended.gta.mosaic == (Region(x=0.3, y=0.66, w=0.4, h=0.34),)
    dumped = plan.model_dump(mode="json")["blur"]
    assert "style" not in dumped[0] and dumped[1]["style"] == "mosaic"  # empreinte des anciens plans inchangée


def test_no_zone_returns_the_frame_itself() -> None:
    frame = chat_frame()
    assert blur_zones(frame, ()) is frame


def test_a_zone_outside_the_image_is_refused() -> None:
    with pytest.raises(ValidationError, match="hors de l'image"):
        EditPlan.model_validate(base_plan(blur=[{"x": 0.8, "y": 0.6, "w": 0.3, "h": 0.4, "reason": "chat"}]))


def test_a_plan_without_zone_keeps_its_exact_podcast_form() -> None:
    plan = EditPlan.model_validate(base_plan())
    assert "blur" not in plan.model_dump(mode="json")


def test_zones_are_refused_on_a_podcast_project(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path, gta=False)
    plan = EditPlan.model_validate(base_plan(blur=[{"x": 0, "y": 0.63, "w": 0.27, "h": 0.37, "reason": "chat"}]))
    with pytest.raises(ResolveError, match="zones floutées"):
        extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def test_zones_reach_the_render_plan_of_a_gta_clip(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    plan = EditPlan.model_validate(base_plan(blur=[{"x": 0, "y": 0.63, "w": 0.27, "h": 0.37, "reason": "chat"}]))

    extended = extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())

    assert extended.gta.blurred == (CHAT,)
    assert [s.layout for s in extended.layouts] == [s.layout for s in resolved(settings, library, plan).layouts]


@pytest.mark.parametrize("layout", ["gameplay_full", "fit_blur"])
def test_the_chat_stays_blurred_whatever_the_layout(settings, library, layout) -> None:
    render = resolved(settings, library, EditPlan.model_validate(base_plan()))
    # Action en bas à gauche : le cadre 9:16 du plein cadre contient alors le chat.
    action = tuple(ActionPoint(t=i / 10, x=0.1, y=0.8) for i in range(int(render.timeline.duration * 10)))
    spec = GtaRenderSpec(facecam=None, gameplay=gameplay_region(None),
                         geometry=GtaGeometry(pip_width=0.3, pip_margin=0.03, stack_facecam_share=0.35,
                                              reaction_facecam_share=0.6), action=action, fallback_share=0.0,
                         chat=None)
    full = (LayoutSpan(start=0, end=render.timeline.duration, layout=layout, reason="test"),)
    plain = render.model_copy(update={"layouts": full, "gta": spec})
    zoned = render.model_copy(update={"layouts": full, "gta": spec.model_copy(update={"blurred": (CHAT,)})})

    def compose(plan) -> np.ndarray:
        composer = Composer(plan, settings.styles, 1080, 1920, cv2.INTER_LINEAR, 0.5, Path("ffmpeg"))
        return composer.compose(chat_frame(), frame_plan(plan, None, settings.styles.zoom.max_factor), 5)

    sharp, soft = compose(plain), compose(zoned)
    changed = np.abs(sharp.astype(int) - soft.astype(int)).sum(axis=2) > 0
    assert changed.any()  # le chat est dans le cadre, et il a changé
    rows, cols = np.nonzero(changed)
    assert detail(soft[rows.min():rows.max() + 1, cols.min():cols.max() + 1]) < \
        0.1 * detail(sharp[rows.min():rows.max() + 1, cols.min():cols.max() + 1])
