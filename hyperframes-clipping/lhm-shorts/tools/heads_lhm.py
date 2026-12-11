"""Suivi de la tête dans l'épisode vertical (assets/source/lhm_NN.mp4), 2 images par seconde, pour la caméra des clips :
centre horizontal, haut du crâne et largeur de la tête, en pixels de l'image 1080x1920.
La tête est le quart haut de la silhouette détourée (u2net de tools/matte.py), comme dans reframe_lhm.py.
À lancer avec le Python de clipper (onnxruntime) :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/heads_lhm.py 01
Un second argument (fichier JSON de plages [[début, fin], ...] en secondes, écrit par build_lhm.py --heads) limite
l'analyse aux passages des clips : l'épisode entier prend plus de 2 h (1,4 s par image). Les instants déjà mesurés
sont gardés d'un appel à l'autre.
Écrit review/lhm_NN_heads.json : [[t, x, haut, largeur] ou [t, null, null, null] si personne n'est détourée]."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort

import matte

ROOT = Path(__file__).resolve().parent.parent
FPS, SMALL_W, SMALL_H, HEAD_SHARE = 2, 270, 480, .25
SESSION = ort.InferenceSession(str(matte.MODEL), providers=["CPUExecutionProvider"])


def head(frame: np.ndarray):
    import cv2
    small = cv2.resize(frame, (320, 320))
    batch = ((small[:, :, ::-1] / 255.0 - matte.MEAN) / matte.STD).transpose(2, 0, 1)[None].astype(np.float32)
    person = SESSION.run(None, {SESSION.get_inputs()[0].name: batch})[0][0, 0] > .5
    rows = np.where(person.any(axis=1))[0]
    if len(rows) < 20:
        return None
    top = rows[0]
    band = person[top:top + int((rows[-1] - top) * HEAD_SHARE) + 1]
    cols = np.where(band.any(axis=0))[0]
    return round(cols.mean() / 320 * 1080, 1), round(top / 320 * 1920, 1), round((cols[-1] - cols[0]) / 320 * 1080, 1)


def frames(src: Path, start: float, length: float):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", str(src), "-vf",
                             f"fps={FPS},scale={SMALL_W}:{SMALL_H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    size = SMALL_W * SMALL_H * 3
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            return
        yield np.frombuffer(buf, np.uint8).reshape(SMALL_H, SMALL_W, 3)


def main(no: str, ranges_file: str = None) -> None:
    src = ROOT / "assets" / "source" / f"lhm_{no}.mp4"
    out_file = ROOT / "review" / f"lhm_{no}_heads.json"
    known = {round(p[0] * FPS): p for p in json.loads(out_file.read_text(encoding="utf-8"))} if out_file.exists() else {}
    if ranges_file:
        ranges = json.loads(Path(ranges_file).read_text(encoding="utf-8"))
    else:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                   capture_output=True, text=True).stdout)
        ranges = [[0.0, dur]]
    for a, b in ranges:
        a = int(a * FPS) / FPS
        if all(round(a * FPS) + k in known for k in range(int((b - a) * FPS))):
            continue
        for k, frame in enumerate(frames(src, a, b - a)):
            t = round(a + k / FPS, 2)
            h = head(frame)
            known[round(t * FPS)] = [t, *(h if h else (None, None, None))]
    out = [known[k] for k in sorted(known)]
    out_file.write_text(json.dumps(out), encoding="utf-8")
    found = [p for p in out if p[1] is not None]
    print(f"lhm_{no} : {len(out)} images mesurées, tête trouvée sur {len(found)}")


if __name__ == "__main__":
    main(sys.argv[1].removeprefix("lhm_"), sys.argv[2] if len(sys.argv) > 2 else None)
