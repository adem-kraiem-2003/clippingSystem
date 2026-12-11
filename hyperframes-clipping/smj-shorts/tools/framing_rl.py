"""Cadres calculés depuis les visages du master 4K : chaque bloc garde un cadre fixe, comme sur un trépied.

Un cadre se définit par le grossissement (`zoom`, 1 = un pixel du master pour un pixel de sortie) et par la place des yeux dans
la sortie. Plus le cadre est serré, plus le visage grandit ; au-delà de MAX_ZOOM, l'image agrandie perd trop de netteté.
"""
import subprocess
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

MODEL = "D:/tools/models/face_detection_yunet_2023mar.onnx"
SOURCE_W, SOURCE_H = 1920, 1080
SCAN_W, SCAN_H = 1920, 1080
SCAN_STEP_S = 1.0
MIN_SCORE = 0.7
MAX_ZOOM = 2.6
LOGO_SIDE_PERCENTILE = 25  # le logo est à gauche : on cadre l'hôte sur ses positions basses, pas sur sa moyenne
HEADROOM = 0.30           # part de la hauteur du cadre qu'on peut prendre au-dessus du haut de l'image (fond répété)
MAX_EYE_Y = 800           # dans ce décor, tout « visage » plus bas est une couverture ou une photo, pas une personne


class Frame(NamedTuple):
    width: int
    height: int
    zoom: float
    eye_x: float
    eye_y: float


FRAMES = {
    "split_top": Frame(1080, 960, 1.25, 0.74, 0.52),
    "split_bottom": Frame(1080, 960, 1.30, 0.56, 0.36),
    "split_bottom_tight": Frame(1080, 960, 1.45, 0.56, 0.38),
    "solo_ms": Frame(1080, 1920, 1.78, 0.50, 0.42),
    "solo_cu": Frame(1080, 1920, 2.0, 0.50, 0.42),
    "host_full": Frame(1080, 1920, 1.45, 0.74, 0.30),
    "john_full": Frame(1080, 1920, 1.50, 0.60, 0.30),
}


def scan_frame(master: Path, at: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.3f}", "-i", str(master), "-frames:v", "1",
                          "-vf", f"scale={SCAN_W}:{SCAN_H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(SCAN_H, SCAN_W, 3)


def eyes_in(image: np.ndarray, expected: int) -> list:
    """Milieu des yeux des `expected` plus grands visages, en pixels du master, de gauche à droite.
    Le décor en contient d'autres : la couverture du livre, un buste, des photos."""
    detector = cv2.FaceDetectorYN.create(MODEL, "", (SCAN_W, SCAN_H), MIN_SCORE)
    _status, faces = detector.detect(image)
    if faces is None:
        return []
    ratio = SOURCE_W / SCAN_W
    people = [f for f in faces if (f[5] + f[7]) / 2 * ratio < MAX_EYE_Y]
    largest = sorted(people, key=lambda f: f[3], reverse=True)[:expected]
    return sorted(((f[4] + f[6]) / 2 * ratio, (f[5] + f[7]) / 2 * ratio) for f in largest)


def median_eyes(master: Path, start: float, end: float, expected: int) -> list:
    """Position médiane des yeux sur le bloc, ou [] si aucune image ne montre `expected` visages (profil, main devant)."""
    samples = []
    times = [t for t in np.arange(start + .2, max(end - .1, start + .3), SCAN_STEP_S) if t < end - .02] or [(start + end) / 2]     # un bloc court se mesure en son milieu, jamais après sa fin (autre caméra)
    for at in times:
        eyes = eyes_in(scan_frame(master, float(at)), expected)
        if len(eyes) == expected:
            samples.append(eyes)
    if not samples:
        return []
    eyes = [tuple(np.median([s[i] for s in samples], axis=0)) for i in range(expected)]
    if expected == 2:
        eyes[0] = (float(np.percentile([s[0][0] for s in samples], LOGO_SIDE_PERCENTILE)), eyes[0][1])
    return eyes


def crop_box(eye: tuple, frame: Frame) -> tuple:
    """(x, y, largeur, hauteur) dans le master, en nombres pairs, sans sortir de l'image."""
    if frame.zoom > MAX_ZOOM:
        raise ValueError(f"grossissement {frame.zoom} au-delà de {MAX_ZOOM}")
    width = int(frame.width / frame.zoom) // 2 * 2
    height = int(frame.height / frame.zoom) // 2 * 2
    x = int(min(max(eye[0] - frame.eye_x * width, 0), SOURCE_W - width)) // 2 * 2
    y = int(min(max(eye[1] - frame.eye_y * height, -HEADROOM * height), SOURCE_H - height)) // 2 * 2
    return x, y, width, height
