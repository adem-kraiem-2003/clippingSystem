"""Grille de notation des Shorts LHM (audit du 2 nov., AUDIT_QUALITE_LHM.md) : indicateurs mesurés par critère, note proposée,
défauts et preuves. La typographie est une contrainte de conformité, hors note.

    python tools/score_lhm.py 01f 01f2        → review/score/lhm_<id>.md et un tableau comparatif à l'écran

Règle : les indicateurs ne prouvent pas la qualité. La note proposée par critère est plafonnée à CAP_WITHOUT_REVIEW tant que
review/score/human_<id>.json (notes données à l'œil et à l'oreille par l'utilisateur) n'existe pas ; jamais de 9 parce que
les contrôles passent."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_lhm as B  # noqa: E402
import beats_lhm as BT  # noqa: E402

ROOT = B.S.ROOT
CAP_WITHOUT_REVIEW = 8.0
WEIGHTS = {"zooms": .20, "son": .20, "structure": .20, "rythme": .15, "images": .15, "coherence": .10}
LABELS = {"zooms": "Zooms et cadrages", "son": "Sound design et synchronisation", "structure": "Hook et structure narrative",
          "rythme": "Rythme et fluidité", "images": "Pertinence des images et motions", "coherence": "Cohérence générale"}
TYPO_REFERENCE = "bbbc970b"         # empreinte de LHM_CSS validée (2 nov.) : la typographie ne doit pas bouger
STOP = re.compile(r"^\s+([\d.]+)% \{ transform: translate\((-?[\d.]+)px, (-?[\d.]+)px\) scale\(([\d.]+)\)")
SFX = re.compile(r"^\s+(?P<start>[\d.]+) s\s+pic\s+(?P<t>[\d.]+) s\s+(?P<role>\w+)\s+(?P<sound>\S+)\s+gain\s+(?P<gain>[-+\d.]+) dB\s+"
                 r"marge sous la voix\s+(?P<margin>[-\d.]+) dB")


def typography_print() -> str:
    return hashlib.sha1(B.LHM_CSS.encode("utf-8")).hexdigest()[:8]


def camera_track(clip: str, dur: float) -> list:
    """(t, échelle, tx) des images clés de la caméra dans clips/<clip>/index.html."""
    html = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
    block = html[html.index("@keyframes A-move"):]
    return [(float(m.group(1)) / 100 * dur, float(m.group(4)), float(m.group(2)))
            for m in map(STOP.match, block.splitlines()) if m]


def loudness(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def measure(n: str) -> dict:
    spec, clip = B.CLIPS[n], f"lhm_{n}"
    raw = B.caption_words(n, json.loads((B.SOURCE / f"lhm_{B.source_no(n):02d}_words.json").read_text(encoding="utf-8")))
    cold, main = B.segments(n)
    segs = cold + main
    dur, cold_dur = sum(b - a for a, b in segs), sum(b - a for a, b in cold)
    ws = B.montage_words(raw, segs)
    shots = B.screen_shots(n, segs)
    cams = [a for a, _b, _p in shots][1:]
    track = camera_track(clip, dur)
    snaps = [(t1, abs(s1 - s0)) for (t0, s0, _x0), (t1, s1, _x1) in zip(track, track[1:]) if t1 - t0 < .02 and abs(s1 - s0) > .015]
    at_cam = sum(1 for t, _d in snaps if any(abs(t - c) < .2 for c in cams))
    moves = sum(1 for (t0, s0, _), (t1, s1, _) in zip(track, track[1:]) if t1 - t0 >= .02 and abs(s1 - s0) > .002)
    # plus long passage sans changement de plan ni mouvement de cadre de plus de 2 %
    events = sorted({0.0, dur, *cams, *[t for t, _d in snaps]} |
                    {t for (t0, s0, _), (t, s, _) in zip(track, track[1:]) if abs(s - s0) > .02})
    static = max(b - a for a, b in zip(events, events[1:]))
    flashes = [] if spec.get("v2") else BT.flashes(shots)
    env = B.energy(B.SOURCE / f"lhm_{B.source_no(n):02d}.mp4")
    edges = BT.edges(raw, main, lambda t: float(env[min(int(t * 100), len(env) - 1)]))
    rep = None
    if cold:
        first = [w["text"].lower().strip(",.?!") for w in ws if w["start"] < cold_dur][:4]
        for k, w in enumerate(ws):
            if w["start"] >= cold_dur and [x["text"].lower().strip(",.?!") for x in ws[k:k + len(first)]] == first:
                rep = w["start"] - cold_dur
                break
    spoken = set(" ".join(w["text"].lower().strip(",.?!\"") for w in raw).split())
    numbers = {"5": "five", "10": "ten", "2": "two", "3": "three", "15": "fifteen", "85": "eighty-five"}
    hook_words = re.findall(r"[a-z0-9$']+%?", " ".join(spec["hook"]).lower())

    def said(word: str) -> bool:
        if word.endswith("%"):
            digits = word[:-1]
            return digits in spoken or numbers.get(digits) in spoken or f"{digits}%" in spoken or f"{digits}%." in spoken
        return word in spoken
    hook_spoken = sum(1 for w in hook_words if said(w)) / max(len(hook_words), 1)
    last_ok = ws[-1]["text"].rstrip().endswith((".", "?", "!"))
    sfx = [m.groupdict() for m in map(SFX.match, (ROOT / "review" / "sfx" / f"{clip}.txt").read_text(encoding="utf-8").splitlines()) if m]
    roles = [s["role"] for s in sfx]
    master = ROOT / "finals_lhm" / f"{clip}_master.mp4"
    html = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
    graphics = html.count('class="lhm-duo"') + html.count('class="gx')
    return dict(clip=clip, dur=dur, cold=cold_dur, rep=rep, snaps=len(snaps), snaps_at_cam=at_cam, moves=moves, static=static,
                max_scale=max(s for _t, s, _x in track), flashes=len(flashes), edges=edges, hook_spoken=hook_spoken,
                last_ok=last_ok, sfx=len(sfx), sfx_per_min=len(sfx) / dur * 60, sfx_on_cuts=roles.count("jump"),
                signature="swell" in roles and "end" in roles, roles=sorted(set(roles)),
                min_margin=min((float(s["margin"]) for s in sfx), default=99.0), graphics=graphics,
                wide=sum(b - a for a, b, p in shots if p == "wide"), cuts_per_min=len(main) / dur * 60,
                lufs=loudness(master) if master.exists() else None, typo=typography_print() == TYPO_REFERENCE)


def propose(m: dict) -> tuple:
    """Notes proposées par critère (indicateurs seulement) et défauts relevés."""
    d = []
    z = 8.5 - .6 * m["flashes"] - (1.0 if m["static"] > 12 else 0) - (.8 if m["moves"] < 4 else 0)         - (.8 if m["snaps"] > 2 * max(m["moves"], 1) else 0)
    if m["flashes"]:
        d.append(f"{m['flashes']} flash(s) de moins de 0,35 s")
    if m["snaps"] > 2 * max(m["moves"], 1):
        d.append(f"cadre surtout piloté par des sauts aux coupes ({m['snaps']} sauts pour {m['moves']} mouvements)")
    if m["static"] > 12:
        d.append(f"{m['static']:.0f} s sans changement de cadre")
    s = 8.5 - (1.5 if m["sfx_per_min"] > 9 else 0) - .4 * m["sfx_on_cuts"] - (.8 if m["signature"] else 0) \
        - (1.0 if len(m["roles"]) < 3 else 0) - (1.5 if m["min_margin"] < 5.5 else 0)
    if m["sfx_on_cuts"]:
        d.append(f"{m['sfx_on_cuts']} sons posés sur des coupes")
    if m["signature"]:
        d.append("fin sonore identique à tous les clips (houle + tintement)")
    if m["sfx_per_min"] > 9:
        d.append(f"{m['sfx_per_min']:.1f} sons par minute")
    h = 8.5 - .8 * len(m["edges"]) - (1.5 if m["rep"] is not None and m["rep"] < 8 else 0) - (1.0 if not m["last_ok"] else 0) \
        - (1.5 * (1 - m["hook_spoken"]))
    d += [f"bord : {e}" for e in m["edges"]]
    if m["rep"] is not None and m["rep"] < 8:
        d.append(f"ouverture répétée {m['rep']:.1f} s plus tard")
    if not m["last_ok"]:
        d.append("fin sans fin de phrase")
    if m["hook_spoken"] < .99:
        d.append(f"accroche : {m['hook_spoken'] * 100:.0f} % des mots réellement prononcés")
    r = 8.5 - .5 * m["flashes"] - (1.0 if m["static"] > 12 else 0) - (.5 if m["wide"] > 8 else 0)
    if m["wide"] > 8:
        d.append(f"{m['wide']:.1f} s de plan large en bandeau")
    i = 5.0 + 1.5 * min(m["graphics"], 2)
    c = 7.5 + (.5 if m["lufs"] is not None and abs(m["lufs"] + 14) <= 1 else 0)
    if not m["typo"]:
        d.append("TYPOGRAPHIE MODIFIÉE (non conforme)")
    notes = {"zooms": z, "son": s, "structure": h, "rythme": r, "images": i, "coherence": c}
    return {k: round(min(max(v, 1.0), CAP_WITHOUT_REVIEW), 1) for k, v in notes.items()}, d


def report(n: str) -> dict:
    m = measure(n)
    notes, defects = propose(m)
    human_file = ROOT / "review" / "score" / f"human_lhm_{n}.json"
    human = json.loads(human_file.read_text(encoding="utf-8")) if human_file.exists() else {}
    final = {k: human.get(k, v) for k, v in notes.items()}
    total = sum(final[k] * w for k, w in WEIGHTS.items())
    lines = [f"# Notation lhm_{n}", "",
             f"Durée {m['dur']:.1f} s ; typographie {'conforme' if m['typo'] else 'MODIFIÉE'} ; "
             f"niveau {m['lufs']:.1f} LUFS" if m["lufs"] is not None else f"Durée {m['dur']:.1f} s", "",
             "| Critère | Poids | Proposée (indicateurs) | Retenue | Source |", "|---|---|---|---|---|"]
    for k, w in WEIGHTS.items():
        lines.append(f"| {LABELS[k]} | {w * 100:.0f} % | {notes[k]} | {final[k]} | {'utilisateur' if k in human else 'indicateurs, plafond 8'} |")
    lines += [f"| **Note pondérée** | | | **{total:.1f}** | |", "", "## Indicateurs", ""]
    lines += [f"- {k} : {v}" for k, v in m.items() if k not in ("edges",)]
    lines += ["", "## Défauts relevés", ""] + ([f"- {x}" for x in defects] or ["- aucun"])
    out = ROOT / "review" / "score"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"lhm_{n}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dict(id=n, notes=final, total=total, defects=defects, human=bool(human))


if __name__ == "__main__":
    rows = [report(a.removeprefix("lhm_")) for a in sys.argv[1:]]
    print(f"{'critère':34s}" + "".join(f"{r['id']:>10s}" for r in rows))
    for k in WEIGHTS:
        print(f"{LABELS[k]:34s}" + "".join(f"{r['notes'][k]:10.1f}" for r in rows))
    print(f"{'NOTE PONDÉRÉE':34s}" + "".join(f"{r['total']:10.1f}" for r in rows))
    for r in rows:
        print(f"\n{r['id']} ({'notes utilisateur' if r['human'] else 'indicateurs seulement, plafond 8'}) :")
        print("\n".join(f"  - {x}" for x in r["defects"]) or "  - aucun défaut mesuré")
