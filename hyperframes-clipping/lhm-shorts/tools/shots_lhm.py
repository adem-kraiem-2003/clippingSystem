"""Qui est à l'image dans chaque plan d'un épisode : « wide » (plan large, deux personnes aux bords), sinon le nom de la personne.

Mesures faites une fois sur l'original 16:9 (assets/raw/lhm_NN.mp4), au milieu de chaque plan de review/lhm_NN_crops.json,
et gardées dans review/lhm_NN_features.json :
  - luminosité du haut-centre de l'image : seul le plan large montre le grand panneau blanc du logo à cet endroit
    (fourchette WIDE_BOARD, réglée sur une planche des plans) ;
  - silhouette détourée (u2net de tools/matte.py), pour situer le buste ;
  - couleur moyenne du buste : chaque personne est reconnue par la tenue la plus proche dans OUTFITS (réglée par épisode).
À lancer avec le Python de clipper :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/shots_lhm.py 01            (mesure si besoin, puis classe)
Écrit review/lhm_NN_shots.json : [[début, fin, gauche de la fenêtre, qui]]."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

import reframe_lhm as R

ROOT = Path(__file__).resolve().parent.parent
# couleur moyenne du buste (B, G, R d'OpenCV) de chaque personne, par épisode
OUTFITS = {"01": {"james": (78, 68, 66), "lily": (88, 108, 140)}}
WIDE_BOARD = {"01": (150, 160)}  # luminosité du panneau du logo (haut-centre) dans le plan large, par épisode
BOARD = (720, 80, 1200, 460)       # zone du panneau dans l'image 1920x1080 : gauche, haut, droite, bas


def measure(cap, t: float) -> dict:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, img = cap.read()
    if not ok:
        return {}
    x0, y0, x1, y1 = BOARD
    feats = {"board": float(cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).mean())}
    small = cv2.resize(img, (320, 320))
    batch = ((small[:, :, ::-1] / 255.0 - R.matte.MEAN) / R.matte.STD).transpose(2, 0, 1)[None].astype(np.float32)
    person = R.SESSION.run(None, {R.SESSION.get_inputs()[0].name: batch})[0][0, 0] > .5
    rows = np.where(person.any(axis=1))[0]
    if len(rows) >= 20:
        y0, y1 = rows[0] + int((rows[-1] - rows[0]) * .45), rows[0] + int((rows[-1] - rows[0]) * .8)
        body = small[y0:y1][person[y0:y1]]
        if len(body):
            feats["colour"] = [float(c) for c in body.reshape(-1, 3).mean(axis=0)]
    return feats


def who(feats: dict, outfits: dict, board: tuple) -> str:
    if board[0] <= feats.get("board", 0) <= board[1] or "colour" not in feats:
        return "wide"
    return min(outfits, key=lambda name: float(np.linalg.norm(np.array(outfits[name]) - np.array(feats["colour"]))))


def main(no: str) -> None:
    plan = json.loads((ROOT / "review" / f"lhm_{no}_crops.json").read_text(encoding="utf-8"))
    feat_file = ROOT / "review" / f"lhm_{no}_features.json"
    if feat_file.exists():
        feats = json.loads(feat_file.read_text(encoding="utf-8"))
    else:
        cap = cv2.VideoCapture(str(R.RAW / f"lhm_{no}.mp4"))
        feats = [measure(cap, (a + b) / 2) for a, b, _x in plan]
        feat_file.write_text(json.dumps(feats), encoding="utf-8")
    out = [[a, b, x, who(f, OUTFITS[no], WIDE_BOARD[no])] for (a, b, x), f in zip(plan, feats)]
    (ROOT / "review" / f"lhm_{no}_shots.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"lhm_{no} : " + ", ".join(f"{name} {sum(1 for s in out if s[3] == name)}" for name in sorted({s[3] for s in out})))


if __name__ == "__main__":
    for arg in [a for a in sys.argv[1:] if not a.startswith("--")]:
        main(arg.removeprefix("lhm_"))
