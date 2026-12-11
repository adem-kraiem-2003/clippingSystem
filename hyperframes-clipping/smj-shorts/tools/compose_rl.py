"""Image de base d'un clip : chaque image est recadrée depuis le master 4K avec une caméra calculée au sous-pixel.

Un bloc est un morceau de montage dans un seul cadre. La caméra y ajoute une dérive lente et les moments de la carte
(poussée, punch), avec les courbes de `camera_lhm`, sans en changer les réglages.
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

import framing_rl as FR

sys.path.insert(0, "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools")
import beats_lhm as BT  # noqa: E402
import camera_lhm as CAM  # noqa: E402

FPS = 30
SOURCE_FPS = 30000 / 1001
OUT_W, OUT_H = 1080, 1920
PANEL_H = 960
DRIFT = 0.025
MAX_SOURCE_ZOOM = 2.6     # au-delà, l'image agrandie du master devient trop molle
FRAME_BYTES = FR.SOURCE_W * FR.SOURCE_H * 3
INTENSITY_DEFAULT = 2
GRADE = None             # fonction appliquée à chaque image finale, si le style en demande une
TAIL_S = 0.0             # durée pendant laquelle la dernière image reste à l'écran après le dernier bloc
LAST_IMAGE = None


def beats_from(rows: list) -> list:
    """Moments de caméra de la carte, au format de `camera_lhm`."""
    beats = []
    for row in rows:
        level = row.get("intensite", INTENSITY_DEFAULT)
        if row.get("camera") == "punch":
            beats.append(BT.Beat("payoff", level, row["phrase"], row["t0"], row["t0"], row["t1"]))
        elif row.get("camera") == "humour":
            beats.append(BT.Beat("humor", level, row["phrase"], row["t0"], row["t0"], row["t1"]))
        elif row.get("camera") == "poussee":
            beats.append(BT.Beat("statement", level, row["phrase"], row["t0"], max(row["t1"] - CAM.PUSH_TAIL, row["t0"]), row["t1"]))
    return beats


def anchor(box: tuple, frame: FR.Frame) -> tuple:
    x, y, w, h = box
    return x + frame.eye_x * w, y + frame.eye_y * h


def panel(image: np.ndarray, view: dict, height: int, zoom: float) -> np.ndarray:
    """Recadre la vue en se rapprochant des yeux de `zoom`, sans sortir du master."""
    x, y, w, h = view["box"]
    eyes = view["eyes"]
    zoom = min(zoom, MAX_SOURCE_ZOOM * w / OUT_W)
    width_z, height_z = w / zoom, h / zoom
    left = min(max(eyes[0] - (eyes[0] - x) / zoom, 0), FR.SOURCE_W - width_z)
    top = min(max(eyes[1] - (eyes[1] - y) / zoom, -FR.HEADROOM * height_z), FR.SOURCE_H - height_z)
    scale = OUT_W / width_z
    matrix = np.float32([[scale, 0, -left * scale], [0, scale, -top * scale]])
    return cv2.warpAffine(image, matrix, (OUT_W, height), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def drift_at(block: dict, at: float) -> float:
    progress = CAM.ease((at - block["t0"]) / max(block["t1"] - block["t0"], .01))
    return 1 + DRIFT * (progress if block["drift"] > 0 else 1 - progress)


def finish(image: np.ndarray) -> np.ndarray:
    return GRADE(image) if GRADE else image


def compose(image: np.ndarray, block: dict, at: float, beats: list) -> np.ndarray:
    moment = CAM.beat_factor(at, beats)
    drift = drift_at(block, at) * block["step"]
    views = block["views"]
    if len(views) == 1:
        return finish(panel(image, views[0], OUT_H, drift * moment))
    speaking = 0 if block["who"] == "host" else 1
    panels = [panel(image, view, PANEL_H, drift * (moment if i == speaking else 1))
              for i, view in enumerate(views)]
    return finish(np.vstack(panels))


def source_reader(master: Path, start: float, length: float) -> subprocess.Popen:
    return subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "cuda", "-ss", f"{start:.4f}", "-t", f"{length + .2:.4f}",
                             "-i", str(master), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            bufsize=FRAME_BYTES)


def next_frame(reader: subprocess.Popen) -> np.ndarray:
    raw = reader.stdout.read(FRAME_BYTES)
    if len(raw) < FRAME_BYTES:
        return None
    return np.frombuffer(raw, np.uint8).reshape(FR.SOURCE_H, FR.SOURCE_W, 3)


def write_block(encoder: subprocess.Popen, master: Path, block: dict, beats: list) -> int:
    """Écrit les images du bloc ; chaque image de sortie reprend l'image du master la plus proche."""
    first, last = round(block["t0"] * FPS), round(block["t1"] * FPS)
    reader = source_reader(master, block["src"], block["t1"] - block["t0"])
    current, index = next_frame(reader), 0
    for number in range(first, last):
        at = number / FPS
        wanted = round((at - block["t0"]) * SOURCE_FPS)
        while index < wanted:
            following = next_frame(reader)
            if following is None:
                break
            current, index = following, index + 1
        global LAST_IMAGE
        LAST_IMAGE = compose(current, block, at, beats)
        encoder.stdin.write(LAST_IMAGE.tobytes())
    reader.stdout.close()
    reader.wait()
    return last - first


def render(master: Path, blocks: list, beats: list, target: Path) -> int:
    encoder = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OUT_W}x{OUT_H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                                "-pix_fmt", "yuv420p", str(target)], stdin=subprocess.PIPE)
    frames = sum(write_block(encoder, master, block, beats) for block in blocks)
    for _extra in range(round(TAIL_S * FPS)):
        encoder.stdin.write(LAST_IMAGE.tobytes())
    encoder.stdin.close()
    encoder.wait()
    return frames
