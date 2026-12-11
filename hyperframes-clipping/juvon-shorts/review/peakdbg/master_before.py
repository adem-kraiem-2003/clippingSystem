"""Niveau final d'un rendu HyperFrames : normalisation EBU R128 en deux passes (-14 LUFS, crête vraie -1,5 dBTP).
La vidéo est copiée sans réencodage ; seul le son est retraité.

    python tools/master.py <rendu.mp4> [sortie.mp4]"""
import json
import subprocess
import sys
from pathlib import Path

TARGET_I, TARGET_TP, TARGET_LRA = -13.7, -1.5, 11.0   # -13,7 avant limiteur : le limiteur retire environ 0,3 à 0,6 LU
# loudnorm en mode linéaire laisse passer les crêtes (clip 006 : -0,1 dBFS) ; ce plafond, appliqué suréchantillonné à
# 192 kHz pour saisir les crêtes entre échantillons (clip 007 : -0,4 dBTP sans cela), garde la marge après l'AAC.
# Attaque de 5 ms (et non 1 ms) : avec 1 ms, des crêtes de voix passaient (moti_001 : -0,3 dBTP, moti_004 : -0,6 dBTP) ;
# avec 5 ms elles tombent à -2,9 / -2,8 dBTP (essais du 29 oct.).
LIMITER_CEILING = 0.708
LIMITER_ATTACK_MS, LIMITER_RELEASE_MS = 5, 80


def master(src: Path, dst: Path) -> dict:
    first = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                            f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, errors="replace").stderr
    m = json.loads(first[first.rindex("{"):first.rindex("}") + 1])
    flt = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
           f"aresample=192000,alimiter=limit={LIMITER_CEILING}:attack={LIMITER_ATTACK_MS}:release={LIMITER_RELEASE_MS}:level=false,aresample=48000")
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af", flt,
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    check = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, errors="replace").stderr
    tail = check[check.rindex("Summary:"):]
    return {"avant_LUFS": float(m["input_i"]), "avant_TP": float(m["input_tp"]),
            "apres_LUFS": float(tail.split("I:")[1].split("LUFS")[0]), "apres_peak": float(tail.split("Peak:")[1].split("dBFS")[0])}


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(src.stem + "_master.mp4")
    print(dst.name, master(src, dst))
