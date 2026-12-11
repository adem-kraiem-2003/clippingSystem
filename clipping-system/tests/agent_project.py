from pathlib import Path

from clipper.jsonio import write_json_atomic
from clipper.project import MediaInfo, Project, Rights, SourceInfo, now_iso, save_project, with_stage

DURATION, WINDOW = 600.0, 10.0
FILLER = "we keep talking about the game and the plan for today"
BUSINESS = ["If you want funding fix your credit first", "Banks look at your utilization before anything else",
            "Keep it under ten percent and pay before the statement", "That is how I got my first business loan"]
JOKE = ["So my uncle tried to sell me a car with no engine", "He looked me dead in the eye and said it is aerodynamic",
        "Bro I laughed for ten minutes haha no way"]


def segments() -> list[dict]:
    special = {100 + 5 * i: text for i, text in enumerate(BUSINESS)} | {300 + 5 * i: text for i, text in enumerate(JOKE)}
    return [{"start": float(t), "end": t + 4.5, "text": special.get(t, FILLER)} for t in range(0, int(DURATION), 5)]


def words_of(lines: list[dict]) -> list[dict]:
    words = []
    for line in lines:
        tokens = line["text"].split()
        step = (line["end"] - line["start"]) / len(tokens)
        for i, token in enumerate(tokens):
            words.append({"id": f"w_{len(words) + 1:06d}", "word": f" {token}", "start": round(line["start"] + i * step, 3),
                          "end": round(line["start"] + (i + 1) * step - 0.02, 3), "probability": 0.9})
    return words


def signals() -> dict:
    windows = [{"start": i * WINDOW, "end": (i + 1) * WINDOW, "heat": 0.95 if 30 <= i <= 32 else 0.2, "replay": None,
                "mentions": None, "energy_db": -10.0 if i == 31 else -30.0 - (i % 3), "words": 20, "chat": None}
               for i in range(int(DURATION / WINDOW))]
    zones = [{"rank": 1, "start": 300.0, "end": 330.0, "windows": [30, 32], "heat": 0.95}]
    return {"window_s": WINDOW, "duration_s": DURATION, "windows": windows, "hot_zones": zones,
            "sources": {"replay": False, "comments": None, "energy": True, "chat": False}}


def build_project(root: Path) -> Path:
    project_dir = root / "demo"
    for sub in ("transcript", "signals", "clip-plan", "logs", "source"):
        (project_dir / sub).mkdir(parents=True, exist_ok=True)
    lines = segments()
    gaps = [{"start": line["end"], "end": line["end"] + 0.5} for line in lines]
    write_json_atomic(project_dir / "transcript" / "segments.json", lines)
    write_json_atomic(project_dir / "transcript" / "words.json", words_of(lines))
    write_json_atomic(project_dir / "transcript" / "gaps.json", gaps)
    write_json_atomic(project_dir / "signals" / "signals.json", signals())
    media = MediaInfo(path=str(project_dir / "source" / "source.mp4"), container="mp4", duration_s=DURATION, width=1920,
                      height=1080, fps=30.0, video_codec="h264", audio_codec="aac", audio_channels=2,
                      audio_sample_rate=48000, size_bytes=1, modified_ns=1)
    project = Project(name="demo", created_at=now_iso(), media=media, rights=Rights(status="permission"),
                      source=SourceInfo(kind="file", reference="x.mp4", title="Hoodrich stream"))
    save_project(project_dir, with_stage(project, "transcribed", {}))
    return project_dir
