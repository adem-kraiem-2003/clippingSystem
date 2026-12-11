import re
from collections.abc import Mapping, Sequence

from clipper.agent_contracts import HumorCandidate, TranscriptLine

SYSTEM = ("You are one analysis agent in a local video clipping pipeline. You read a timestamped transcript excerpt "
          "and answer with one JSON object that follows the given schema. Base every judgement on the transcript "
          "only. Never invent words, facts or timestamps.")
BLOCK_VERSION = "candidate-block-v1"
TIME_TOLERANCE_S = 1.0


def transcript_lines(lines: Sequence[TranscriptLine]) -> str:
    return "\n".join(f"[{line.start:.1f}-{line.end:.1f}] {line.text}" for line in lines)


def _hint(name: str, value: float | None) -> str | None:
    return f"{name} {value:.2f}" if value is not None else None


def candidate_block(candidate: HumorCandidate) -> str:
    signals = candidate.signals
    hints = [h for h in (_hint("hot zone", signals.hot_zone_score), _hint("audience", signals.audience_score),
                         _hint("audio energy", signals.audio_score), _hint("laughter", signals.laughter_score)) if h]
    return (f"Excerpt from {candidate.start:.1f} s to {candidate.end:.1f} s of the video. The passage that triggered "
            f"the analysis runs from {candidate.focus_start:.1f} s to {candidate.focus_end:.1f} s.\n"
            f"Signals (0 to 1, hints only, never proof): {', '.join(hints) or 'none'}.\n"
            f"Transcript, one line per segment as [start-end] text, in seconds:\n{transcript_lines(candidate.transcript)}")


def messages(block: str, task: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"{block}\n\n{task}"}]


def normalise(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9']+", text.lower().replace("’", "'")))


def timed_words(lines: Sequence[TranscriptLine]) -> list[tuple[str, float]]:
    timed = []
    for line in lines:
        words = normalise(line.text).split()
        timed += [(word, line.start + (line.end - line.start) * i / len(words)) for i, word in enumerate(words)]
    return timed


def quote_time(quote: str, lines: Sequence[TranscriptLine]) -> float | None:
    wanted, timed = normalise(quote).split(), timed_words(lines)
    for index in range(len(timed) - len(wanted) + 1 if wanted else 0):
        if [word for word, _ in timed[index:index + len(wanted)]] == wanted:
            return timed[index][1]
    return None


def quote_in_transcript(quote: str, lines: Sequence[TranscriptLine]) -> bool:
    return quote_time(quote, lines) is not None


def time_problems(times: Mapping[str, float | None], low: float, high: float, duration: float) -> list[str]:
    problems = []
    for name, value in times.items():
        if value is not None and not low - TIME_TOLERANCE_S <= value <= min(high + TIME_TOLERANCE_S, duration):
            problems.append(f"{name} = {value:.1f} s est hors de l'extrait ({low:.1f} à {high:.1f} s)")
    known = [(name, value) for name, value in times.items() if value is not None]
    for (first, a), (second, b) in zip(known, known[1:]):
        if a > b:
            problems.append(f"{first} ({a:.1f} s) doit précéder {second} ({b:.1f} s)")
    return problems
