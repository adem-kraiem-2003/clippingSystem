from pathlib import Path
from types import SimpleNamespace

import pytest

from clipper.transcribe import (
    build_transcript,
    compact_transcript,
    format_timestamp,
    is_implausible,
    speech_to_gaps,
    write_srt,
)


def word(text: str, start: float, end: float, probability: float = 0.9) -> SimpleNamespace:
    return SimpleNamespace(word=f" {text}", start=start, end=end, probability=probability)


def segment(start: float, end: float, words: list[SimpleNamespace]) -> SimpleNamespace:
    return SimpleNamespace(start=start, end=end, text=" " + " ".join(w.word.strip() for w in words),
                           words=words, avg_logprob=-0.2, no_speech_prob=0.01, compression_ratio=1.4)


SPOKEN = segment(0.0, 3.0, [word("Today", 0.0, 0.4), word("I", 0.5, 0.6), word("want", 0.6, 0.9),
                            word("to", 0.9, 1.0), word("tell", 1.0, 1.3), word("you", 1.3, 1.5)])
FAREWELL = segment(97.3, 101.7, [word("Thank", 97.3, 97.5), word("you", 97.5, 97.6), word("for", 97.6, 97.7),
                                 word("listening,", 97.7, 98.2), word("see", 98.4, 98.6), word("you", 98.6, 98.7),
                                 word("soon.", 98.7, 99.1)])
HALLUCINATED = segment(101.70, 101.78, [word("Thank", 101.70, 101.70), word("you", 101.70, 101.70),
                                        word("for", 101.70, 101.78), word("listening.", 101.78, 101.78)])
SQUEEZED_BUT_NEW = segment(1400.06, 1400.08, [word("We're", 1400.06, 1400.06), word("still", 1400.06, 1400.07),
                                              word("alive", 1400.07, 1400.08), word("here.", 1400.08, 1400.08)])


def test_is_implausible_flags_many_words_squeezed_into_a_blip() -> None:
    assert is_implausible(HALLUCINATED.words, HALLUCINATED.start, HALLUCINATED.end, max_words_per_second=12)


def test_is_implausible_keeps_normal_speech() -> None:
    assert not is_implausible(SPOKEN.words, SPOKEN.start, SPOKEN.end, max_words_per_second=12)


def test_is_implausible_keeps_a_short_exclamation() -> None:
    words = [word("Oh", 5.0, 5.05), word("no", 5.05, 5.1)]

    assert not is_implausible(words, 5.0, 5.1, max_words_per_second=12)


def test_is_implausible_flags_segments_whose_words_all_last_zero_seconds() -> None:
    words = [word("Subscribe", 9.0, 9.0), word("now", 9.0, 9.0)]

    assert is_implausible(words, 9.0, 9.4, max_words_per_second=12)


def test_build_transcript_numbers_words_and_segments() -> None:
    built = build_transcript([SPOKEN], max_words_per_second=12)

    assert [w["id"] for w in built.words] == [f"w_{i:06d}" for i in range(1, 7)]
    assert built.words[0] == {"id": "w_000001", "word": "Today", "start": 0.0, "end": 0.4, "probability": 0.9,
                              "segment": "s_00001"}
    assert built.segments[0]["first_word"] == "w_000001" and built.segments[0]["last_word"] == "w_000006"
    assert built.segments[0]["text"] == "Today I want to tell you"


def test_build_transcript_drops_a_squeezed_segment_that_repeats_what_was_just_said() -> None:
    built = build_transcript([SPOKEN, FAREWELL, HALLUCINATED], max_words_per_second=12)

    assert built.dropped == [{"start": 101.7, "end": 101.78, "text": "Thank you for listening."}]
    assert [s["text"] for s in built.segments][-1] == "Thank you for listening, see you soon."


def test_build_transcript_keeps_squeezed_new_speech_and_reports_it() -> None:
    built = build_transcript([SPOKEN, SQUEEZED_BUT_NEW], max_words_per_second=12)

    assert built.dropped == []
    assert built.segments[-1]["text"] == "We're still alive here."
    assert built.compressed == [{"start": 1400.06, "end": 1400.08, "text": "We're still alive here."}]


def test_speech_to_gaps_returns_the_silences_around_speech() -> None:
    speech = [(1.0, 2.0), (2.5, 4.0), (3.5, 5.0)]

    assert speech_to_gaps(speech, duration=6.0) == [(0.0, 1.0), (2.0, 2.5), (5.0, 6.0)]


def test_speech_to_gaps_ignores_silences_shorter_than_the_minimum() -> None:
    assert speech_to_gaps([(0.0, 2.0), (2.05, 3.0)], duration=3.0, min_gap_s=0.1) == []


def test_format_timestamp_uses_hours_minutes_seconds_and_tenths() -> None:
    assert format_timestamp(3606.04) == "1:00:06.0"
    assert format_timestamp(4.26) == "0:00:04.3"


def test_compact_transcript_starts_a_paragraph_after_a_long_pause() -> None:
    segments = [{"start": 0.0, "end": 2.0, "text": "First idea."},
                {"start": 2.2, "end": 4.0, "text": "Same idea."},
                {"start": 7.0, "end": 9.0, "text": "New idea."}]

    text = compact_transcript(segments, paragraph_gap_s=1.5)

    assert text == ("[0:00:00.0-0:00:02.0] First idea.\n"
                    "[0:00:02.2-0:00:04.0] Same idea.\n"
                    "\n"
                    "[0:00:07.0-0:00:09.0] New idea.\n")


def test_write_srt_uses_segment_times(tmp_path: Path) -> None:
    path = tmp_path / "source.srt"

    write_srt([{"start": 1.0, "end": 2.5, "text": "Hello there."}], path)

    content = path.read_text(encoding="utf-8")
    assert "00:00:01,000 --> 00:00:02,500" in content
    assert "Hello there." in content


@pytest.mark.slow
def test_transcribe_project_on_real_speech(tmp_path: Path, toolchain, make_settings) -> None:
    from datetime import date

    from clipper.ingest import ingest
    from clipper.transcribe import transcribe_project
    from tests.conftest import REPO

    speech = REPO / "projects" / "_phase0" / "speech_en.wav"
    if not speech.is_file():
        pytest.skip("lancer d'abord `scripts/phase0_check.py fixtures`")
    video = tmp_path / "speech.mp4"
    import subprocess
    subprocess.run([str(toolchain.ffmpeg), "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:size=320x180:rate=25",
                    "-t", "12", "-i", str(speech), "-t", "12", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", str(video)], check=True)
    settings = make_settings(tmp_path / "projects")
    project_dir, _ = ingest(str(video), settings, toolchain, date(2026, 9, 29))

    project = transcribe_project(project_dir, settings, toolchain)

    details = project.stages["transcribed"].details
    assert details["words"] >= 20
    assert (project_dir / "transcript" / "words.json").is_file()
    assert (project_dir / "transcript" / "transcript.txt").read_text(encoding="utf-8").count("Today") == 1
    assert transcribe_project(project_dir, settings, toolchain).stages["transcribed"] == project.stages["transcribed"]
