"""Contrôles d'export d'un master : format, décodage complet, images noires ou figées, volume et crête réelle, silence final.

    python -X utf8 scripts_session/controles_master.py s02
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*args: str) -> str:
    done = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return done.stdout + done.stderr


def main(clip: str) -> None:
    master = ROOT / "finals" / f"{clip}_master.mp4"
    probe = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(master)))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    fps = eval(video["r_frame_rate"])
    print(f"{clip} : {video['codec_name']} {video['width']}x{video['height']} à {fps:.2f} i/s, {audio['codec_name']} {audio['sample_rate']} Hz {audio['channels']} voies, "
          f"{float(probe['format']['duration']):.2f} s, {int(probe['format']['size']) / 1e6:.1f} Mo")
    errors = run("ffmpeg", "-v", "error", "-i", str(master), "-f", "null", "-").strip()
    print("décodage complet :", "aucune erreur" if not errors else errors[:300])
    black = re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", run("ffmpeg", "-i", str(master), "-vf", "blackdetect=d=0.1:pix_th=0.12", "-an", "-f", "null", "-"))
    print("images noires :", black or "aucune")
    freeze = re.findall(r"freeze_start: ([0-9.]+)|freeze_duration: ([0-9.]+)", run("ffmpeg", "-i", str(master), "-vf", "freezedetect=n=-55dB:d=1.2", "-an", "-f", "null", "-"))
    print("images figées (plus de 1,2 s) :", [a or b for a, b in freeze] or "aucune")
    loud = run("ffmpeg", "-i", str(master), "-af", "ebur128=peak=true", "-vn", "-f", "null", "-")
    summary = loud[loud.rfind("Summary:"):]
    integrated = re.search(r"I:\s+(-?[0-9.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[0-9.]+) dBFS", summary)
    print(f"volume : {integrated.group(1) if integrated else '?'} LUFS, crête réelle {peak.group(1) if peak else '?'} dBFS")
    tail = run("ffmpeg", "-i", str(master), "-af", "silencedetect=n=-45dB:d=0.4", "-vn", "-f", "null", "-")
    print("silences (plus de 0,4 s, sous −45 dB) :", re.findall(r"silence_start: ([0-9.]+)", tail) or "aucun")


if __name__ == "__main__":
    main(sys.argv[1])
