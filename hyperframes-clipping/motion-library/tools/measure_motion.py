"""Mesure le mouvement de caméra d'une référence à partir d'images capturées à cadence fixe.

    python -X utf8 tools/measure_motion.py <dossier_images> <images_par_seconde>

Écrit dans le dossier : motion.json (échelle et déplacement cumulés, mouvements détectés) et strip.jpg (10 images réparties).
Outil de recherche : il ne touche ni au moteur de clipping ni aux gabarits.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

MIN_MATCHES = 12
MOVE_SPEED = 0.02          # variation d'échelle par seconde au-dessus de laquelle un zoom est en cours
MIN_MOVE_S = 0.15
STRIP_FRAMES, STRIP_WIDTH = 10, 192
CUT_DIFF = 0.16            # différence moyenne d'image au-dessus de laquelle deux images ne sont plus le même plan


def load(folder: Path) -> tuple:
    paths = sorted(folder.glob("f*.jpg"))
    images = [cv2.imread(str(p)) for p in paths]
    return paths, [i for i in images if i is not None]


def step_transform(a: np.ndarray, b: np.ndarray, detector) -> tuple:
    """Échelle et translation de l'image a vers l'image b, ou None si le plan a changé."""
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    if float(np.abs(cv2.resize(ga, (64, 36)).astype(np.float32) - cv2.resize(gb, (64, 36))).mean()) / 255 > CUT_DIFF:
        return None
    ka, da = detector.detectAndCompute(ga, None)
    kb, db = detector.detectAndCompute(gb, None)
    if da is None or db is None:
        return None
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(matches) < MIN_MATCHES:
        return None
    src = np.float32([ka[m.queryIdx].pt for m in matches])
    dst = np.float32([kb[m.trainIdx].pt for m in matches])
    matrix, _inliers = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if matrix is None:
        return None
    scale = float(np.hypot(matrix[0, 0], matrix[1, 0]))
    return scale, float(matrix[0, 2]), float(matrix[1, 2])


def curve(images: list) -> list:
    detector = cv2.ORB_create(1500)
    scale, x, y, out = 1.0, 0.0, 0.0, [(1.0, 0.0, 0.0, False)]
    for a, b in zip(images, images[1:]):
        step = step_transform(a, b, detector)
        if step is None:
            scale, x, y = 1.0, 0.0, 0.0
            out.append((1.0, 0.0, 0.0, True))
            continue
        scale *= step[0]
        x, y = x + step[1], y + step[2]
        out.append((scale, x, y, False))
    return out


def moves(values: list, fps: float) -> list:
    scales = np.array([v[0] for v in values])
    kernel = np.ones(3) / 3
    smooth = np.convolve(np.pad(scales, 1, mode="edge"), kernel, mode="valid")
    speed = np.gradient(smooth) * fps
    active = np.abs(speed) > MOVE_SPEED
    found, start = [], None
    for i, on in enumerate([*active, False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if (i - start) / fps >= MIN_MOVE_S:
                part = speed[start:i]
                peak = int(np.argmax(np.abs(part)))
                found.append({"start_s": round(start / fps, 2), "end_s": round(i / fps, 2),
                              "duration_s": round((i - start) / fps, 2),
                              "from": round(float(smooth[start]), 3), "to": round(float(smooth[i - 1]), 3),
                              "peak_speed_per_s": round(float(part[peak]), 3),
                              "peak_at_share": round(peak / max(len(part) - 1, 1), 2)})
            start = None
    return found


def strip(folder: Path, images: list) -> None:
    picks = np.linspace(0, len(images) - 1, STRIP_FRAMES).astype(int)
    tiles = [cv2.resize(images[i], (STRIP_WIDTH, int(images[i].shape[0] * STRIP_WIDTH / images[i].shape[1]))) for i in picks]
    height = min(t.shape[0] for t in tiles)
    row = np.hstack([t[:height] for t in tiles])
    cv2.imwrite(str(folder / "strip.jpg"), row, [cv2.IMWRITE_JPEG_QUALITY, 80])


def main() -> None:
    folder, fps = Path(sys.argv[1]), float(sys.argv[2])
    _paths, images = load(folder)
    values = curve(images)
    report = {"frames": len(images), "fps": fps, "cuts_at_s": [round(i / fps, 2) for i, v in enumerate(values) if v[3]],
              "moves": moves(values, fps), "scale_range": [round(min(v[0] for v in values), 3), round(max(v[0] for v in values), 3)],
              "curve": [[round(i / fps, 3), round(v[0], 4), round(v[1], 1), round(v[2], 1)] for i, v in enumerate(values)]}
    (folder / "motion.json").write_text(json.dumps(report), encoding="utf-8")
    strip(folder, images)
    print(json.dumps({k: report[k] for k in ("frames", "cuts_at_s", "moves", "scale_range")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
