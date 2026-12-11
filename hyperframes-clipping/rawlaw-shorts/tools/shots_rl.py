"""Carte des plans du master : coupes détectées sur le proxy, puis un groupe visuel par plan.

    python -X utf8 tools/shots_rl.py    → review/shots.json, review/planche_plans.jpg
"""
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PROXY = ROOT / "source" / "proxy.mp4"
CUT_DISTANCE = 0.05
SAME_GROUP_DISTANCE = 0.30
MIN_SHOT_S = 0.4


def layout(frame: np.ndarray) -> np.ndarray:
    small = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (32, 18))
    return small.astype(np.float32).flatten() / 255


def read_shots() -> list:
    video = cv2.VideoCapture(str(PROXY))
    fps = video.get(cv2.CAP_PROP_FPS)
    shots, previous, start, index, middle = [], None, 0.0, 0, None
    while True:
        ok, frame = video.read()
        if not ok:
            break
        t = index / fps
        current = layout(frame)
        if previous is not None and float(np.abs(previous - current).mean()) > CUT_DISTANCE and t - start >= MIN_SHOT_S:
            shots.append({"start": round(start, 2), "end": round(t, 2), "frame": middle})
            start, middle = t, None
        if middle is None or index % 25 == 0:
            middle = frame
        previous = current
        index += 1
    shots.append({"start": round(start, 2), "end": round(index / fps, 2), "frame": middle})
    return shots


def group(shots: list) -> list:
    groups = []
    for shot in shots:
        signature = layout(shot["frame"])
        distances = [float(np.abs(signature - g["signature"]).mean()) for g in groups]
        if distances and min(distances) < SAME_GROUP_DISTANCE / 3:
            best = int(np.argmin(distances))
        else:
            groups.append({"signature": signature, "frame": shot["frame"], "seconds": 0.0, "count": 0})
            best = len(groups) - 1
        groups[best]["seconds"] += shot["end"] - shot["start"]
        groups[best]["count"] += 1
        shot["group"] = best
    return groups


def main() -> None:
    shots = read_shots()
    groups = group(shots)
    order = sorted(range(len(groups)), key=lambda i: -groups[i]["seconds"])
    for i in order[:12]:
        print(f"groupe {i}: {groups[i]['seconds']:.0f} s, {groups[i]['count']} plans")
    print(f"{len(shots)} plans, {len(groups)} groupes")
    tiles = []
    for i in order[:12]:
        tile = cv2.resize(groups[i]["frame"], (480, 270))
        cv2.putText(tile, f"g{i} {groups[i]['seconds']:.0f}s", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        tiles.append(tile)
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
    cv2.imwrite(str(ROOT / "review" / "planche_plans.jpg"), np.vstack(rows))
    data = [{k: s[k] for k in ("start", "end", "group")} for s in shots]
    (ROOT / "review" / "shots.json").write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    main()
