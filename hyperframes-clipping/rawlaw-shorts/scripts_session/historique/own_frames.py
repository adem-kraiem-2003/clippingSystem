"""Extrait nos propres clips à 6 images/s dans le dossier temporaire de session, pour les comparer aux références."""
import os
import subprocess

SCRATCH = os.path.dirname(os.path.abspath(__file__))
CLIPS = {
    "own_lhm_01n3": "D:/clippingsystem/hyperframes-clipping/lhm-shorts/finals_lhm/lhm_01n3_master.mp4",
    "own_lhm_01g3": "D:/clippingsystem/hyperframes-clipping/lhm-shorts/finals_lhm/lhm_01g3_master.mp4",
    "own_rawlaw_a14": "D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/finals/a14_master.mp4",
}
for name, path in CLIPS.items():
    target = os.path.join(SCRATCH, name)
    os.makedirs(target, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", "22", "-i", path, "-vf", "fps=6,scale=452:-2", "-start_number", "0",
                    "-q:v", "4", os.path.join(target, "f%03d.jpg")], check=True)
    print(name, len(os.listdir(target)))
