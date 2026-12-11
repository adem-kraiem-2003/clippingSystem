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
# L'encodeur AAC peut lui-même créer une crête : pro_001b_v3 était à -3,0 dBTP après le limiteur et à -0,9 dBTP après
# l'AAC à 192 kb/s (pic isolé de 20 ms sur la voie droite, à 0,3 s). À 256 kb/s ou sans M/S il retombe à -2,9 / -2,8.
# On encode donc, on mesure le résultat, et on passe à l'essai suivant tant que la crête dépasse MAX_PEAK_DB.
AAC_ATTEMPTS = [("256k", []), ("320k", []), ("320k", ["-aac_ms", "0"]), ("320k", ["-aac_ms", "0", "-aac_coder", "fast"])]
MAX_PEAK_DB = -1.5
LOUDNESS_FLOOR, LOUDNESS_GOAL, MAX_EXTRA_LU = -14.6, -14.0, 1.5
CEILING_STEP = 0.944   # -0,5 dB si aucun essai AAC ne suffit
CEILING_STEPS_MAX = 3


def measure(path: Path) -> tuple:
    """(loudness intégrée en LUFS, crête vraie en dBTP) du fichier, lus sur le résumé ebur128."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    tail = out[out.rindex("Summary:"):]
    return float(tail.split("I:")[1].split("LUFS")[0]), float(tail.split("Peak:")[1].split("dBFS")[0])


def encode(src: Path, dst: Path, flt: str, bitrate: str, extra: list) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af", flt,
                    "-ar", "48000", "-c:a", "aac", "-b:a", bitrate, *extra, str(dst)], check=True)


def master_at(src: Path, dst: Path, target_i: float) -> dict:
    first = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                            f"loudnorm=I={target_i}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, errors="replace").stderr
    m = json.loads(first[first.rindex("{"):first.rindex("}") + 1])
    normalize = (f"loudnorm=I={target_i}:TP={TARGET_TP}:LRA={TARGET_LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                 f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ceiling = LIMITER_CEILING
    for _ in range(CEILING_STEPS_MAX + 1):
        flt = (f"{normalize},aresample=192000,alimiter=limit={ceiling:.4f}:attack={LIMITER_ATTACK_MS}:"
               f"release={LIMITER_RELEASE_MS}:level=false,aresample=48000")
        for bitrate, extra in AAC_ATTEMPTS:
            encode(src, dst, flt, bitrate, extra)
            loudness, peak = measure(dst)
            if peak <= MAX_PEAK_DB:
                return {"avant_LUFS": float(m["input_i"]), "avant_TP": float(m["input_tp"]),
                        "apres_LUFS": loudness, "apres_peak": peak, "aac": " ".join([bitrate, *extra])}
        ceiling *= CEILING_STEP
    raise RuntimeError(f"{dst.name} : crête vraie {peak} dBTP > {MAX_PEAK_DB} après tous les essais")


def master(src: Path, dst: Path) -> dict:
    """Comme master_at, puis un second passage si le limiteur a trop baissé le niveau : les clips coupés aux silences (série
    free_0XX) sortaient à -15,1 LUFS, sous le seuil de -15 de check_rules.py."""
    result = master_at(src, dst, TARGET_I)
    if result["apres_LUFS"] < LOUDNESS_FLOOR:
        result = master_at(src, dst, TARGET_I + min(LOUDNESS_GOAL - result["apres_LUFS"], MAX_EXTRA_LU))
    return result


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(src.stem + "_master.mp4")
    print(dst.name, master(src, dst))
