"""Contrôle technique final des masters exportés (lecture seule) : format, intégrité, noirs, figés, volume, coupes d'une image, silences, sons."""
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
CLIPS = ["a14m", "f01", "f02", "f03", "f04", "f06", "f07", "f08", "f09", "f10", "f11", "f12", "f13", "f15", "f16"]
OUT = Path(sys.argv[1])


def run(cmd: list) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def probe(path: Path) -> dict:
    data = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                                     capture_output=True, text=True).stdout)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), {})
    return {"w": video["width"], "h": video["height"], "fps": video["r_frame_rate"], "avg_fps": video["avg_frame_rate"], "vcodec": video["codec_name"],
            "pix": video.get("pix_fmt"), "frames": int(video.get("nb_frames", 0)), "acodec": audio.get("codec_name"), "rate": audio.get("sample_rate"),
            "ch": audio.get("channels"), "dur": float(data["format"]["duration"]), "size_mb": round(int(data["format"]["size"]) / 1e6, 1),
            "kbps": round(int(data["format"]["bit_rate"]) / 1000)}


def analyse(name: str) -> dict:
    master = ROOT / "finals" / f"{name}_master.mp4"
    info = probe(master)
    info["sha"] = hashlib.sha256(master.read_bytes()).hexdigest()[:12]
    info["mtime"] = datetime.fromtimestamp(master.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    errors = run(["ffmpeg", "-v", "error", "-i", str(master), "-f", "null", "-"]).strip()
    info["decode_errors"] = len(errors.splitlines()) if errors else 0
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(master), "-vf", "blackdetect=d=0.04:pix_th=0.08,freezedetect=n=0.002:d=0.5",
               "-af", "ebur128=peak=true,silencedetect=n=-42dB:d=0.45", "-f", "null", "-"])
    info["black"] = [(round(float(a), 2), round(float(b), 2)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    info["freeze"] = [(round(a, 2), round(b, 2)) for a, b in zip(starts, ends + [info["dur"]] * (len(starts) - len(ends)))]
    info["lufs"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    info["lra"] = float(re.findall(r"LRA:\s+([\d.]+) LU", log)[-1])
    info["true_peak"] = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    s_starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    s_ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    info["silences"] = [(round(a, 2), round(b, 2)) for a, b in zip(s_starts, s_ends)]
    scene = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(master), "-vf", "select='gt(scene,0.32)',showinfo", "-f", "null", "-"])
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", scene)]
    info["cuts"] = len(cuts)
    info["flash_shots"] = [(round(a, 3), round(b - a, 3)) for a, b in zip(cuts, cuts[1:]) if b - a < 0.09]
    sfx_lines = (ROOT / "review" / "sfx" / f"{name}.txt").read_text(encoding="utf-8").splitlines()[1:]
    sounds = [(float(l.split()[3]), l.split()[5]) for l in sfx_lines if "pic" in l]
    bases = [re.sub(r"_\d+$", "", s) for _t, s in sounds]
    info["sfx_count"] = len(sounds)
    info["sfx_top"] = Counter(bases).most_common(3)
    info["sfx_same_in_a_row"] = sum(1 for a, b in zip(bases, bases[1:]) if a == b)
    page = (ROOT / "clips" / name / "index.html").read_text(encoding="utf-8")
    info["watermark_full"] = bool(re.search(r'id="wm"[^>]*data-start="0"', page)) and "@rawlawmedia" in page
    info["tag_john"] = "John Morgan</div>" in page
    info["tag_host"] = "Raw Law Media podcast host</div>" in page
    info["credit_end"] = "From the Raw Law Media podcast" in page
    info["noto_attribution"] = (ROOT / "clips" / name / "attribution.txt").is_file()
    state = json.loads((ROOT / "clips" / name / "state.json").read_text(encoding="utf-8"))
    info["captions"] = " ".join(w["text"] for w in state["words"])
    return info


results = {}
for clip in CLIPS:
    results[clip] = analyse(clip)
    r = results[clip]
    print(f"{clip}: {r['w']}x{r['h']} {r['fps']} {r['vcodec']}/{r['acodec']} {r['rate']}Hz {r['dur']:.2f}s {r['size_mb']}MB err={r['decode_errors']} "
          f"black={r['black']} freeze={r['freeze']} LUFS={r['lufs']} TP={r['true_peak']} LRA={r['lra']} cuts={r['cuts']} flash={r['flash_shots']} "
          f"sil={r['silences']} sfx={r['sfx_count']} top={r['sfx_top']} same={r['sfx_same_in_a_row']} wm={r['watermark_full']} "
          f"tags={r['tag_john']},{r['tag_host']} credit={r['credit_end']} noto={r['noto_attribution']}", flush=True)
OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
