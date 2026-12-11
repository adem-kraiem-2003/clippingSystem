"""Suit la taille du visage dans des images capturées : plus fiable que l'appariement de points sur une personne qui bouge.

    python -X utf8 tools/face_scale.py <dossier> <images_par_seconde>

Sépare les changements de cadre brusques (coupes) de la dérive lente à l'intérieur d'un même cadre.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
MIN_FACE_SHARE = 0.08
JUMP_RATIO = 1.14         # écart de taille entre deux images voisines qui signe un changement de cadre
MIN_SEGMENT_S = 1.0
MEDIAN_WINDOW = 5


def face_height(path: Path) -> tuple:
    image = cv2.imread(str(path))
    grey = cv2.equalizeHist(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY))
    minimum = int(image.shape[1] * MIN_FACE_SHARE)
    faces = CASCADE.detectMultiScale(grey, 1.08, 5, minSize=(minimum, minimum))
    if len(faces) == 0:
        return None, image.shape
    return float(max(f[3] for f in faces)), image.shape


def median_filter(values: list) -> list:
    half = MEDIAN_WINDOW // 2
    out = []
    for i, _value in enumerate(values):
        window = [v for v in values[max(i - half, 0):i + half + 1] if v is not None]
        out.append(float(np.median(window)) if window else None)
    return out


def segments(values: list, fps: float) -> list:
    found, start = [], 0
    for i in range(1, len(values) + 1):
        ended = i == len(values)
        if not ended and values[i] is not None and values[i - 1] is not None:
            big, small = max(values[i], values[i - 1]), min(values[i], values[i - 1])
            ended = big / small > JUMP_RATIO
        if ended:
            part = [(k / fps, v) for k, v in enumerate(values[start:i], start) if v is not None]
            if len(part) >= 2 and (part[-1][0] - part[0][0]) >= MIN_SEGMENT_S:
                t, v = np.array([p[0] for p in part]), np.array([p[1] for p in part])
                slope = np.polyfit(t, v, 1)[0] / v.mean()
                found.append({"start_s": round(float(t[0]), 2), "end_s": round(float(t[-1]), 2),
                              "face_share": round(float(v.mean()), 1), "drift_pct_per_s": round(float(slope * 100), 2)})
            start = i
    return found


def main() -> None:
    folder, fps = Path(sys.argv[1]), float(sys.argv[2])
    paths = sorted(folder.glob("f*.jpg"))
    raw, shape = [], None
    for path in paths:
        height, shape = face_height(path)
        raw.append(height)
    values = median_filter(raw)
    known = [v for v in values if v is not None]
    parts = segments(values, fps)
    for part in parts:
        part["face_share"] = round(part["face_share"] / shape[0] * 100, 1)
    jumps = max(len(parts) - 1, 0)
    duration = len(paths) / fps
    report = {"frames": len(paths), "seen_face_pct": round(100 * len(known) / len(paths)),
              "framing_changes_per_min": round(jumps / duration * 60, 1), "segments": parts}
    (folder / "face_scale.json").write_text(json.dumps(report), encoding="utf-8")
    print(folder.name, json.dumps(report))


if __name__ == "__main__":
    main()
