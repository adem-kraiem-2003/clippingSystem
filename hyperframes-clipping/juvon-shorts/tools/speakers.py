"""Tours de parole de l'interview à deux (Juvon à gauche, Gabe à droite), sans modèle de voix : le son est mono et les hauteurs
de voix se recouvrent, mais celui qui parle bouge davantage (lèvres, tête, mains). Mouvement mesuré autour de chaque visage
(suivi de clipper), score log(gauche / droite) par mot, lissé, seuil appris sur free_004 (Gabe : médiane -0,1, Juvon : +1,4).
    python tools/speakers.py 6         # tours proposés pour le clip 6, avec le texte, à relire
Les tours trop courts sont rendus au voisin : un plan de moins de MIN_TURN s ferait un recadrage nerveux."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_free as F  # noqa: E402
import moti as M  # noqa: E402

W, H, FPS = 384, 216, 10
THRESHOLD = .6         # score lissé au-dessus : Juvon parle
SMOOTH_S = 1.5         # médiane sur ± 1,5 s de mots
MIN_TURN = 2.0


def motion_tracks(raw: str) -> tuple:
    """Mouvement moyen par image (10 i/s) dans la zone visage + cou de chaque personne : (gauche, droite)."""
    video = subprocess.run(["ffmpeg", "-v", "error", "-i", str(M.PROJECT / "clips_raw" / f"{raw}_source.mp4"), "-vf",
                            f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(video, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)
    diff = np.abs(np.diff(frames, axis=0))
    samples = json.loads((M.PROJECT / "edit" / "analysis" / f"{raw}.tracking.json").read_text(encoding="utf-8"))["samples"]

    def track(left: bool) -> np.ndarray:
        out = np.full(len(diff), np.nan)
        for k in range(len(diff)):
            faces = [f[:4] for s in samples if abs(s["t"] - k / FPS) <= .5 for f in s["faces"] if ((f[0] + f[2] / 2) < .5) == left]
            if faces:
                x, y, w, h = np.median(faces, axis=0)
                x0, y0, x1, y1 = int((x - .2 * w) * W), int(y * H), int((x + 1.2 * w) * W), int((y + 1.25 * h) * H)
                out[k] = diff[k, max(y0, 0):y1, max(x0, 0):x1].mean()
        return out
    return track(True), track(False)


def raw_time(c: M.Cut, t: float) -> float:
    for m0, m1, p in c.pics:
        if m0 <= t <= m1:
            return p + t - m0
    return c.pics[-1][2] + t - c.pics[-1][0]


def turns(c: M.Cut) -> list:
    """Tours proposés en temps monté : [(début, fin, "juvon" | "gabe")]."""
    left, right = motion_tracks(c.raw)
    ws = c.words()
    scores = []
    for w in ws:
        a, b = int(raw_time(c, w["start"]) * FPS), int(raw_time(c, w["end"]) * FPS)
        ks = list(range(a, max(b, a + 1)))
        scores.append(np.log((np.nanmean(left[ks]) + .05) / (np.nanmean(right[ks]) + .05)))
    smooth = [np.nanmedian([s for w2, s in zip(ws, scores) if abs(w2["start"] - w["start"]) <= SMOOTH_S]) for w in ws]
    out = []
    for w, s, nxt in zip(ws, smooth, ws[1:] + [None]):
        who = "juvon" if s > THRESHOLD else "gabe"
        start = 0.0 if not out else w["start"]
        if out and out[-1][2] == who:
            continue
        if out:
            out[-1] = (out[-1][0], start, out[-1][2])
        out.append((start, c.dur, who))
    merged = []
    for t0, t1, who in out:
        if merged and (t1 - t0 < MIN_TURN or merged[-1][2] == who):
            merged[-1] = (merged[-1][0], t1, merged[-1][2])
        else:
            merged.append((t0, t1, who))
    if len(merged) > 1 and merged[0][1] - merged[0][0] < MIN_TURN:
        merged = [(0.0, merged[1][1], merged[1][2])] + merged[2:]
    return merged


if __name__ == "__main__":
    n = int(sys.argv[1])
    raw = f"clip_{n:03d}"
    cut = F.FreeCut(raw, [(a, b, a) for a, b in F.jump_cut(raw, F.CLIPS[n]["keep"])])
    words = cut.words()
    for t0, t1, who in turns(cut):
        text = " ".join(w["text"] for w in words if t0 <= w["start"] < t1)
        print(f"{t0:5.1f}-{t1:5.1f} {who:5} | {text}")
