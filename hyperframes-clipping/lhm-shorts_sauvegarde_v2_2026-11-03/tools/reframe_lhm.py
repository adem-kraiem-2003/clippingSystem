"""Version verticale (1080x1920) d'un épisode 16:9 de Let Him Mansplain, recadrée sur le visage à chaque plan.

Les épisodes alternent des plans d'une seule personne (Lily Kate ou l'invité) : un recadrage fixe par plan suffit, sans
mouvement de caméra. Changements de plan détectés par ffmpeg, visage cherché sur trois images du plan (OpenCV), fenêtre
608x1080 centrée sur le visage, agrandie en 1080x1920. Mêmes minutages que l'original : transcription et plans de clips
restent valables.
À lancer avec le Python de clipper (OpenCV y est installé) :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/reframe_lhm.py 01
Lit assets/raw/lhm_01.mp4 (16:9), écrit assets/source/lhm_01.mp4 (vertical) et review/lhm_01_crops.json."""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

import matte

ROOT = Path(__file__).resolve().parent.parent
RAW, SOURCE = ROOT / "assets" / "raw", ROOT / "assets" / "source"
CROP_W, SRC_W, SRC_H = 608, 1920, 1080
SCENE = .3
MIN_SHOT = .4                 # plus court : flash ou fondu, on garde le cadrage du plan précédent
SESSION = ort.InferenceSession(str(matte.MODEL), providers=["CPUExecutionProvider"])
HEAD_SHARE = .25              # haut de la silhouette pris comme tête


def scene_cuts(video: Path) -> list:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-an", "-vf",
                          f"scale=320:-1,select='gt(scene,{SCENE})',showinfo", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    return [float(x.split("pts_time:")[1].split()[0]) for x in log.splitlines() if "pts_time:" in x]


def face_x(cap, t: float):
    """Centre horizontal de la tête (pixels de la source) : milieu du quart haut de la silhouette détourée."""
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, img = cap.read()
    if not ok:
        return None
    small = cv2.resize(img, (320, 320))[:, :, ::-1] / 255.0
    batch = ((small - matte.MEAN) / matte.STD).transpose(2, 0, 1)[None].astype(np.float32)
    person = SESSION.run(None, {SESSION.get_inputs()[0].name: batch})[0][0, 0] > .5
    rows = np.where(person.any(axis=1))[0]
    if len(rows) < 20:
        return None
    top = rows[0] + int((rows[-1] - rows[0]) * HEAD_SHARE)
    cols = np.where(person[rows[0]:top + 1].any(axis=0))[0]
    return float(cols.mean()) / 320 * SRC_W


def crop_left(cx: float) -> int:
    return int(min(max(cx - CROP_W / 2, 0), SRC_W - CROP_W)) // 2 * 2


def shots(video: Path, length: float) -> list:
    """[(début, fin, gauche de la fenêtre)] ; un plan sans visage détecté garde la fenêtre du plan précédent (ou le centre)."""
    bounds = [0.0] + [c for c in scene_cuts(video) if c > MIN_SHOT] + [length]
    cap, out, last = cv2.VideoCapture(str(video)), [], SRC_W / 2
    for a, b in zip(bounds, bounds[1:]):
        if b - a < MIN_SHOT and out:
            out[-1] = (out[-1][0], b, out[-1][2])
            continue
        xs = [x for x in (face_x(cap, a + (b - a) * k) for k in (.2, .5, .8)) if x is not None]
        cx = sorted(xs)[len(xs) // 2] if xs else last
        last = cx
        out.append((round(a, 3), round(b, 3), crop_left(cx)))
    return out


WIDE_H, WIDE_BLUR = 608, 28    # plan large : image entière (1080x608) au milieu, sur le même plan agrandi et flouté


def render(video: Path, plan: list, dst: Path, wide: list) -> None:
    """Recadrage par plan ; pendant les plans larges (`wide` = [(début, fin)]), l'image entière sur fond flou."""
    cmds = dst.with_suffix(".crop.txt")
    cmds.write_text("".join(f"{a:.3f} crop x {x};\n" for a, _b, x in plan), encoding="utf-8")
    escaped = cmds.as_posix().replace(":", "\\:")
    crop = f"sendcmd=f='{escaped}',crop={CROP_W}:{SRC_H}:{plan[0][2]}:0,scale=1080:1920:flags=lanczos,setsar=1"
    if wide:
        on = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in wide)
        graph = (f"[0:v:0]split[c][w];[c]{crop},boxblur={WIDE_BLUR}:enable='{on}'[bg];"
                 f"[w]scale=1080:{WIDE_H}:flags=lanczos,setsar=1[fw];[bg][fw]overlay=0:{(1920 - WIDE_H) // 2}:enable='{on}'[v]")
    else:
        graph = f"[0:v:0]{crop}[v]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-i", str(video), "-filter_complex", graph, "-map", "[v]", "-map", "0:a:0",
                    "-c:v", "h264_nvenc", "-preset", "p6", "-cq", "17", "-b:v", "0", "-c:a", "copy", str(dst)], check=True)
    cmds.unlink()


def main(no: str) -> None:
    """Détecte les plans et la fenêtre de chacun (review/lhm_NN_crops.json), sauf avec --render qui réutilise ce fichier et les
    plans larges trouvés par tools/shots_lhm.py (review/lhm_NN_shots.json)."""
    raw, dst = RAW / f"lhm_{no}.mp4", SOURCE / f"lhm_{no}.mp4"
    crops, shot_file = ROOT / "review" / f"lhm_{no}_crops.json", ROOT / "review" / f"lhm_{no}_shots.json"
    if "--render" in sys.argv:
        plan = json.loads(crops.read_text(encoding="utf-8"))
    else:
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw)],
                                      capture_output=True, text=True).stdout)
        plan = shots(raw, length)
        crops.write_text(json.dumps(plan), encoding="utf-8")
    wide = [(a, b) for a, b, _x, who in json.loads(shot_file.read_text(encoding="utf-8")) if who == "wide"] if shot_file.exists() else []
    print(f"lhm_{no} : {len(plan)} plans, {len(wide)} plans larges")
    render(raw, plan, dst, wide)


if __name__ == "__main__":
    for arg in [a for a in sys.argv[1:] if not a.startswith("--")]:
        main(arg.removeprefix("lhm_"))
