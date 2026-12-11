"""Vérification finale des quinze masters : rythme, volume, silences sonores, son de fin, nom de l'hôte, attribution, durée."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import carte_rl as C
import edit_rl as E

CLIPS = ["a14m", "f01", "f02", "f03", "f04", "f06", "f07", "f08", "f09", "f10", "f11", "f12", "f13", "f15", "f16"]
MAX_SILENT_S = 4.0
bad = []
print(f"{'clip':5s} {'durée':>6s} {'LUFS':>6s} {'crête':>6s}  {'sons':>4s} {'silence max':>11s} {'fin':>4s}  rythme  attribution")
for name in CLIPS:
    master = ROOT / "finals" / f"{name}_master.mp4"
    events = json.loads((ROOT / "clips" / name / "events.json").read_text(encoding="utf-8"))
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(master), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    integrated = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud)[-1])
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(master)], capture_output=True, text=True).stdout)
    lines = (ROOT / "review" / "sfx" / f"{name}.txt").read_text(encoding="utf-8").splitlines()[1:]
    sounds = [(float(l.split()[3]), l.split()[5]) for l in lines if "pic" in l]
    points = [0.0, *[t for t, _r in sounds], duration]
    silence = max(b - a for a, b in zip(points, points[1:]))
    has_end = any(r == "end" for _t, r in sounds)
    pacing = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "check_pacing_rl.py"), name], capture_output=True, text=True, cwd=str(ROOT))
    pacing_ok = pacing.returncode == 0
    attribution = (ROOT / "clips" / name / "attribution.txt").is_file()
    host = [w["text"] for w in E.build_montage(C.load(name)).words if re.sub(r"[^a-z]", "", w["text"].lower()) in ("ray", "lakhani")]
    flags = []
    if not 20 <= duration <= 90: flags.append("durée hors 20-90 s")
    if abs(integrated + 14) > 1.0: flags.append("volume")
    if peak > -1.0: flags.append("crête")
    if silence > MAX_SILENT_S + .8: flags.append("silence")
    if not has_end: flags.append("pas de son de fin")
    if not pacing_ok: flags.append("rythme")
    if host: flags.append("NOM DE L'HÔTE")
    if flags:
        bad.append((name, flags))
    print(f"{name:5s} {duration:6.1f} {integrated:6.1f} {peak:6.1f}  {len(sounds):4d} {silence:9.1f} s {'oui' if has_end else 'NON':>4s}  {'ok' if pacing_ok else 'ÉCHEC':6s}  {'oui' if attribution else '-'}")
print("anomalies :", bad if bad else "aucune")
page_text = "".join((ROOT / "clips" / n / "index.html").read_text(encoding="utf-8").lower() for n in CLIPS)
print("« lakhani » dans les pages :", page_text.count("lakhani"))
