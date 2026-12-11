"""Détourage de la personne en vidéo transparente (WebM VP9 avec alpha) pour Couch Wall, Green Screen et Frame Break.

À lancer avec le Python de clipper (onnxruntime) :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/matte.py <source.mp4> <début s> <fin s> <sortie.webm>
Le modèle u2net_human_seg est local (D:\\tools\\models). La sortie garde la taille de la source : dans HyperFrames,
la vidéo détourée se pose dans la même enveloppe caméra que la vidéo d'origine et suit donc exactement son cadrage."""
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

MODEL = Path(r"D:\tools\models\u2net_human_seg.onnx")
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
FPS = "24000/1001"


def frames(src: Path, start: float, end: float, size: tuple) -> list:
    w, h = size
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", str(src), "-t", f"{end - start:.3f}",
                          "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True,
                         check=True).stdout
    n = len(raw) // (w * h * 3)
    return [np.frombuffer(raw, np.uint8, w * h * 3, i * w * h * 3).reshape(h, w, 3) for i in range(n)]


def soft_masks(images: list) -> list:
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    out = []
    for img in images:
        small = cv2.resize(img, (320, 320))[:, :, ::-1] / 255.0
        batch = ((small - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)
        prob = sess.run(None, {name: batch})[0][0, 0]
        out.append(cv2.resize(prob.astype(np.float32), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC))
    smoothed = []
    for i in range(len(out)):
        window = out[max(0, i - 1):i + 2]
        smoothed.append(np.mean(window, axis=0))
    return smoothed


def alpha_of(prob: np.ndarray) -> np.ndarray:
    hard = np.clip((prob - .35) / .3, 0, 1)
    n, labels, stats, _ = cv2.connectedComponentsWithStats((hard > .5).astype(np.uint8))
    if n > 1:
        keep = np.zeros_like(hard)
        areas = stats[1:, cv2.CC_STAT_AREA]
        for k in np.where(areas >= .15 * areas.max())[0]:
            keep[labels == k + 1] = 1
        hard = hard * cv2.dilate(keep, np.ones((15, 15), np.uint8))
    hard = cv2.erode(hard, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(hard, (0, 0), 1.6)


def still(src: Path, at: float, dst: Path, size: tuple) -> None:
    """Autocollant : une image détourée, recadrée sur la personne (marge 24 px) ; affiche la boîte dans la source."""
    img = frames(src, at, at + 0.05, size)[0]
    alpha = alpha_of(soft_masks([img])[0])
    ys, xs = np.where(alpha > .5)
    x0, x1 = max(0, xs.min() - 24), min(img.shape[1], xs.max() + 24)
    y0, y1 = max(0, ys.min() - 24), min(img.shape[0], ys.max() + 24)
    rgba = np.dstack([img, (alpha * 255).astype(np.uint8)])[y0:y1, x0:x1]
    dst.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dst), rgba)
    print(f"{dst.name} : boîte {x0},{y0},{x1},{y1}")


def main() -> None:
    src, start, end, dst = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
    cap = cv2.VideoCapture(str(src))
    size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    cap.release()
    if dst.suffix == ".png":
        still(src, start, dst, size)
        return
    images = frames(src, start, end, size)
    probs = soft_masks(images)
    with tempfile.TemporaryDirectory() as tmp:
        for i, (img, prob) in enumerate(zip(images, probs)):
            rgba = np.dstack([img, (alpha_of(prob) * 255).astype(np.uint8)])
            cv2.imwrite(str(Path(tmp) / f"{i:05d}.png"), rgba)
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", str(Path(tmp) / "%05d.png"),
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-auto-alt-ref", "0",
                        "-row-mt", "1", str(dst)], check=True)
    print(f"{dst.name} : {len(images)} images, {size[0]}x{size[1]}")


if __name__ == "__main__":
    main()
