import json

from clipper.edit_timeline import TimelineFile, clip_timeline, timeline_json_schema, timeline_markdown
from tests.test_motion_plan import CHECKLIST, resolve_with, with_available
from tests.test_resolve import library, settings  # noqa: F401  (fixtures)


def test_the_timeline_puts_motions_their_sounds_and_the_rest_on_one_axis(settings, library):
    render, _ = resolve_with(with_available(settings, "checklist"), library, [{**CHECKLIST, "sfx": "on"}])

    timeline = clip_timeline(render)

    kinds = {e.kind for e in timeline.events}
    assert {"motion", "sfx", "overlay", "caption"} <= kinds
    [motion] = [e for e in timeline.events if e.kind == "motion"]
    assert motion.layer == "half" and motion.resource.asset.endswith(".webm") and "enumeration" in motion.reason
    sounds = [e for e in timeline.events if e.kind == "sfx" and e.parent == "m01"]
    assert sounds and all(e.origin == "auto" and e.audio.voice_cap_db == -6.0 for e in sounds)
    assert [e.start for e in timeline.events] == sorted(e.start for e in timeline.events)
    TimelineFile.model_validate(json.loads(timeline.model_dump_json()))


def test_the_markdown_lists_everything_but_the_captions(settings, library):
    render, _ = resolve_with(with_available(settings, "checklist"), library, [CHECKLIST])

    text = timeline_markdown(clip_timeline(render))

    assert "| motion m01 | checklist (half)" in text and "caption c01" not in text


def test_the_timeline_schema_names_its_file():
    schema = timeline_json_schema()

    assert schema["$id"] == "clipper/timeline.schema.json" and "events" in schema["properties"]
