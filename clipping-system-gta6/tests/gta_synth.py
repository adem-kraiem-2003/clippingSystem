"""Vidéos synthétiques pour les tests GTA : images fabriquées en numpy, encodées par FFmpeg, son en WAV 16 kHz."""
import subprocess
import wave
from collections.abc import Callable
from pathlib import Path

import numpy as np

from clipper.jsonio import write_json_atomic
from clipper.project import MediaInfo, Project, Rights, SourceInfo, now_iso, save_project, with_stage

WIDTH, HEIGHT, FPS = 320, 180, 8
RATE = 16000


def texture(width: int = 1600, height: int = HEIGHT, seed: int = 3) -> np.ndarray:
    """Grande image texturée (pour simuler un panoramique sans action)."""
    rng = np.random.default_rng(seed)
    small = rng.integers(40, 200, (height // 6 + 1, width // 6 + 1, 3), dtype=np.uint8)
    return np.repeat(np.repeat(small, 6, axis=0), 6, axis=1)[:height, :width].copy()


def calm_scene(seed: int = 5) -> np.ndarray:
    return texture(WIDTH, HEIGHT, seed)


def alive(frame: np.ndarray, t: float, sigma: float = 3.0) -> np.ndarray:
    """Léger bruit vidéo, différent à chaque image : une scène de jeu n'est jamais figée comme un menu."""
    rng = np.random.default_rng(int(t * 1000) + 11)
    return np.clip(frame.astype(np.int16) + rng.normal(0, sigma, frame.shape).astype(np.int16), 0, 255).astype(np.uint8)


def write_video(path: Path, frame_at: Callable[[float], np.ndarray], duration: float, fps: int = FPS,
                ffmpeg: str = "ffmpeg") -> Path:
    command = [ffmpeg, "-y", "-hide_banner", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{WIDTH}x{HEIGHT}", "-r", str(fps), "-i", "pipe:0", "-c:v", "libx264", "-preset", "ultrafast",
               "-qp", "0", "-pix_fmt", "yuv444p", str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for index in range(int(duration * fps)):
            process.stdin.write(np.ascontiguousarray(frame_at(index / fps), np.uint8).tobytes())
        process.stdin.close()
        process.wait()
    return path


def write_wav(path: Path, duration: float, clicks: tuple[float, ...] = (), level: float = 0.01) -> Path:
    rng = np.random.default_rng(1)
    audio = rng.normal(0, level, int(duration * RATE))
    for t in clicks:
        start = int(t * RATE)
        burst = rng.normal(0, 0.6, int(0.15 * RATE)) * np.exp(-np.linspace(0, 6, int(0.15 * RATE)))
        audio[start:start + len(burst)] += burst[: len(audio) - start]
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    return path


def make_project(root: Path, name: str, video: Path, duration: float, clicks: tuple[float, ...] = ()) -> Path:
    project_dir = root / name
    for sub in ("transcript", "signals", "logs", "source"):
        (project_dir / sub).mkdir(parents=True, exist_ok=True)
    write_wav(project_dir / "transcript" / "audio_16k.wav", duration, clicks)
    write_json_atomic(project_dir / "transcript" / "gaps.json", [{"start": 0.0, "end": duration}])
    media = MediaInfo(path=str(video), container="mp4", duration_s=duration, width=WIDTH, height=HEIGHT, fps=float(FPS),
                      video_codec="h264", audio_codec="none", audio_channels=0, audio_sample_rate=0,
                      size_bytes=video.stat().st_size, modified_ns=video.stat().st_mtime_ns)
    project = Project(name=name, created_at=now_iso(), media=media, rights=Rights(status="permission"),
                      source=SourceInfo(kind="file", reference=str(video), title="GTA test"))
    save_project(project_dir, with_stage(project, "transcribed", {}))
    return project_dir


def square(frame: np.ndarray, x: int, y: int, size: int, colour: tuple[int, int, int]) -> np.ndarray:
    frame[max(0, y):max(0, y + size), max(0, x):max(0, x + size)] = colour
    return frame
