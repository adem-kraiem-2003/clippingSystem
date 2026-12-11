"""Notation des 19 paires v1 / v2 (indicateurs seulement) : durée, note pondérée, défauts relevés sur la v2."""
import subprocess
import sys

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import score_lhm as SC  # noqa: E402

PAIRS = ["01a", "01b", "01c", "01d", "01e", "01f", "01g", "01h", "01i", "01j", "01k1", "01k2", "01l", "01m", "01n", "01o", "01p", "01q", "01r"]


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True).stdout)


rows = []
for v1 in PAIRS:
    v2 = v1 + "2"
    a, b = SC.report(v1), SC.report(v2)
    d1, d2 = dur(SC.ROOT / "finals_lhm" / f"lhm_{v1}_master.mp4"), dur(SC.ROOT / "finals_lhm" / f"lhm_{v2}_master.mp4")
    rows.append((v1, v2, d1, d2, a["total"], b["total"], a["notes"], b["notes"], b["defects"]))
print(f"{'v1':5s} {'v2':6s} {'durée v1':>8s} {'durée v2':>8s} {'note v1':>8s} {'note v2':>8s}")
for v1, v2, d1, d2, t1, t2, n1, n2, defects in rows:
    print(f"{v1:5s} {v2:6s} {d1:8.1f} {d2:8.1f} {t1:8.1f} {t2:8.1f}   " + (" | ".join(defects) if defects else "aucun défaut mesuré"))
import statistics
print(f"moyenne : v1 {statistics.mean(r[4] for r in rows):.2f}  v2 {statistics.mean(r[5] for r in rows):.2f}")
for k in SC.WEIGHTS:
    print(f"  {SC.LABELS[k]:34s} v1 {statistics.mean(r[6][k] for r in rows):.2f}  v2 {statistics.mean(r[7][k] for r in rows):.2f}")
