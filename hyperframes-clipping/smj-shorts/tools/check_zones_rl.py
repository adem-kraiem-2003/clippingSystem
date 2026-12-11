"""Contrôle du brief sur un rendu : le logo et les sous-titres restent à l'écart des visages.

    python -X utf8 tools/check_zones_rl.py a14z

Lit le master final, cherche les visages toutes les 0,25 s et compare leur boîte (agrandie pour les cheveux) aux zones occupées.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODEL = "D:/tools/models/face_detection_yunet_2023mar.onnx"
WIDTH, HEIGHT = 1080, 1920
STEP_S = 0.25
MIN_SCORE = 0.6
HAIR_MARGIN = 0.15         # la boîte du détecteur s'arrête au front et aux joues
BACK_OF_HEAD = 0.9         # de profil, l'arrière du crâne dépasse largement du côté opposé au nez
PROFILE_SHIFT = 0.08       # écart nez-yeux, en part de la largeur du visage, à partir duquel la tête est tournée
LOGO_BOX = (90, 300, 190, 175)
CAPTION_H = 95


def frame_at(video: Path, at: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.3f}", "-i", str(video), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(HEIGHT, WIDTH, 3)


def faces_in(image: np.ndarray) -> list:
    detector = cv2.FaceDetectorYN.create(MODEL, "", (WIDTH, HEIGHT), MIN_SCORE)
    _status, faces = detector.detect(image)
    return [] if faces is None else [tuple(float(v) for v in f) for f in faces]


def head_box(face: tuple) -> tuple:
    """Boîte de la tête entière : visage, cheveux et, si la tête est tournée, l'arrière du crâne."""
    x, y, w, h = face[:4]
    eyes_x, nose_x = (face[4] + face[6]) / 2, face[8]
    left = right = w * HAIR_MARGIN
    turn = (nose_x - eyes_x) / w
    if turn > PROFILE_SHIFT:
        left += w * BACK_OF_HEAD
    elif turn < -PROFILE_SHIFT:
        right += w * BACK_OF_HEAD
    return x - left, y - h * HAIR_MARGIN, w + left + right, h * (1 + 2 * HAIR_MARGIN)


def overlap(a: tuple, b: tuple) -> float:
    width = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    height = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(width, 0) * max(height, 0)


def caption_spans(clip: str) -> list:
    """(début, fin, y) de chaque ligne de sous-titres, lus dans la composition."""
    page = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
    spans = []
    for start, length, style in re.findall(r'class="clip cap" data-start="([\d.]+)" data-duration="([\d.]+)"'
                                           r'[^>]*?(?:style="top:(\d+)px")?>', page):
        spans.append((float(start), float(start) + float(length), int(style or 985)))
    return spans


def main() -> None:
    clip = sys.argv[1]
    video = ROOT / "finals" / f"{clip}_master.mp4"
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                    capture_output=True, text=True).stdout)
    spans = caption_spans(clip)
    logo_hits, caption_hits, sizes, seen = [], [], [], 0
    times = np.arange(0.1, duration - .1, STEP_S)
    for at in times:
        faces = faces_in(frame_at(video, float(at)))
        seen += bool(faces)
        for face in faces:
            sizes.append(face[3] / HEIGHT * 100)
            if overlap(head_box(face), LOGO_BOX) > 0:
                logo_hits.append(round(float(at), 2))
            for start, end, top in spans:
                if start <= at < end and overlap(face[:4], (60, top, 870, CAPTION_H)) > 0:
                    caption_hits.append(round(float(at), 2))
    report = {"clip": clip, "samples": len(times), "face_seen_pct": round(100 * seen / len(times)),
              "face_height_pct": [round(float(np.percentile(sizes, p)), 1) for p in (5, 50, 95)],
              "logo_on_face_s": sorted(set(logo_hits)), "caption_on_face_s": sorted(set(caption_hits))}
    print(json.dumps(report))


if __name__ == "__main__":
    main()
