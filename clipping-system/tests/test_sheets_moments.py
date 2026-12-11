from tests.test_motion_plan import CHECKLIST, resolve_with, with_available
from tests.test_resolve import library, settings  # noqa: F401  (fixtures)

from clipper.sheets import key_moments


def test_every_motion_gets_a_frame_on_the_contact_sheet_before_the_other_moments(settings, library):
    render, _ = resolve_with(with_available(settings, "checklist"), library, [CHECKLIST])
    [motion] = render.motions

    moments = key_moments(render, 9)

    assert any(abs(m - (motion.start + motion.end) / 2) < 0.06 for m in moments)
    assert len(moments) == 9 and moments == sorted(moments)
    assert all(0 <= m < render.timeline.duration for m in moments)
