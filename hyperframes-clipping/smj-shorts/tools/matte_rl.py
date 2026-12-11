"""Détoure la personne sur les passages à effet d'un clip, depuis l'image de base déjà cadrée.

À lancer avec le Python de clipper (onnxruntime) :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/matte_rl.py a14s
Lit clips/<id>/windows.json et écrit assets/video/person_<n>.webm (VP9 avec alpha).
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools")
import matte  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = "D:/tools/ffmpeg/bin/ffmpeg.exe"
WIDTH, HEIGHT, FPS = 1080, 1920, 30
SKIN_IMAGE = ROOT / "assets" / "ia" / "a14s" / "alligator_peau.jpg"


def read_frames(video: Path, start: float, end: float) -> list:
    raw = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(video),
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    size = WIDTH * HEIGHT * 3
    return [np.frombuffer(raw, np.uint8, size, i * size).reshape(HEIGHT, WIDTH, 3) for i in range(len(raw) // size)]


def scale_texture() -> np.ndarray:
    """Peau d'alligator de la carte, à la taille du clip."""
    image = cv2.imread(str(SKIN_IMAGE))
    return cv2.resize(image, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA).astype(np.float32)


SCALES = scale_texture() if SKIN_IMAGE.is_file() else None


def with_scales(image: np.ndarray, faces: list) -> np.ndarray:
    """Le corps prend la texture, le visage reste intact pour qu'on continue de voir qui parle."""
    light = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    covered = np.clip(SCALES * (.7 + .9 * light), 0, 255)      # les plis, les mains et les ombres restent visibles
    keep = np.zeros((HEIGHT, WIDTH), np.float32)
    for face in faces:
        cv2.ellipse(keep, (int(face["x"]), int(face["y"])), (int(face["h"] * .72), int(face["h"] * .95)), 0, 0, 360, 1.0, -1)
    keep = cv2.GaussianBlur(keep, (0, 0), 24)[..., None]
    return (covered * (1 - keep) + image.astype(np.float32) * keep).astype(np.uint8)


def encode(frames: list, alphas: list, target: Path) -> None:
    process = subprocess.Popen([FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
                                "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "22", "-deadline", "realtime",
                                "-cpu-used", "4", "-auto-alt-ref", "0", "-row-mt", "1", str(target)], stdin=subprocess.PIPE)
    for image, alpha in zip(frames, alphas):
        process.stdin.write(np.dstack([image, (alpha * 255).astype(np.uint8)]).tobytes())
    process.stdin.close()
    if process.wait() != 0:
        raise RuntimeError(f"encodage en échec : {target}")


def main(clip: str) -> None:
    clip_dir = ROOT / "clips" / clip
    windows = json.loads((clip_dir / "windows.json").read_text(encoding="utf-8"))
    faces = json.loads((clip_dir / "faces.json").read_text(encoding="utf-8"))
    base = clip_dir / "assets" / "video" / "base.mp4"
    for window in [w for w in windows if w.get("matte", True)]:
        began = time.time()
        frames = read_frames(base, window["start"], window["end"])
        alphas = [matte.alpha_of(prob) for prob in matte.soft_masks(frames)]
        if window["kind"] == "ecailles":
            frames = [with_scales(image, [f for f in faces if abs(f["t"] - (window["start"] + i / FPS)) < .2][:1])
                      for i, image in enumerate(frames)]
        encode(frames, alphas, clip_dir / "assets" / "video" / f"person_{window['id']}.webm")
        print(f"person_{window['id']} ({window['kind']}) : {len(frames)} images en {time.time() - began:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
