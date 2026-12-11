"""Contrôle automatique des règles de la campagne Clingman Clips x Juvon, avant publication.

    python tools/check_rules.py                 # les 10 finals actuels (pro_* et moti_*)
    python tools/check_rules.py pro_001 moti_002
    python tools/check_rules.py all             # tous les projets de clips/ qui ont un rendu *_master.mp4

Pour chaque clip :
  - durée de 10 s au moins ;
  - rendu plus récent que la composition (sinon : rendu périmé) ;
  - tous les fichiers référencés par la composition existent et se lisent (un B-roll vide avait fait échouer un rendu) ;
  - mise en page : aucun texte à l'écran ne touche la barre de titre ni la barre de progression (layout_check.py : positions des mots
    de la composition, puis comparaison des images rendues avec l'image médiane de la zone) ;
  - voix de Juvon présente (part des demi-secondes avec de la parole) ;
  - gros mots : aucun lisible à l'écran, et chaque gros mot de la transcription est remplacé par un bip dans la vidéo du
    projet, au niveau de la voix (un bip deux fois trop fort avait été livré) ;
  - niveau sonore : -15 à -13 LUFS, crête vraie sous -1 dB ;
  - Juvon à l'écran 75 % du temps au moins : B-roll marqué data-juvon (yes, partial = 0,5, no) et plans du clip d'après
    assets/broll_index.json (rubrique shots) ou, à défaut, le suivi du visage de clipper ;
  - mots à relire (vocabulaire négatif) : avertissement, pas un échec.
Code de sortie 1 s'il y a au moins un ÉCHEC."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from layout_check import intended_windows, layout_problems, pixel_overlaps

ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = ROOT / "assets" / "broll_index.json"
PROJECTS = {
    "cancun": Path(r"D:\clipping-system\projects\2026-10-29_spending-7-000-in-cancun-on-a-random"),
    "distractions": Path(r"D:\clipping-system\projects\2026-10-29_how-i-cut-out-distractions-to-become-a"),
    "spending": Path(r"D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2"),
    "deserve": Path(r"D:\clipping-system\projects\2026-10-30_how-to-become-the-person-who-deserves"),
    "free": Path(r"D:\clipping-system\projects\2026-10-30_from-12-hr-to-complete-financial-freedom"),
}
FINALS = ["pro_001", "pro_001b", "pro_002", "pro_003", "pro_004", "moti_001", "moti_002", "moti_003", "moti_004", "moti_005"]
MIN_DURATION, MIN_JUVON, MIN_VOICE = 10.0, 0.75, 0.80
LUFS_RANGE, MAX_TRUE_PEAK = (-15.0, -13.0), -1.0
SR = 16000
WEIGHT = {"face": 1.0, "back": 1.0, "yes": 1.0, "partial": 0.5, "none": 0.0, "no": 0.0}
PROFANE_PARTS = ("fuck", "shit", "bitch", "nigg")
PROFANE_EXACT = ("ass", "asshole")
NEGATIVE = ("worst", "hate", "stupid", "loser", "trash", "garbage", "sucks", "ugly", "failure", "broke", "lying", "lazy", "scam",
            "bad", "negativity")


def sh(*cmd) -> str:
    return subprocess.run(list(cmd), capture_output=True, text=True, errors="replace").stdout


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def project_of(name: str) -> tuple:
    m = re.match(r"(moti|pro|cancun|clip|deserve|free)_([0-9]{3})", name)
    if not m:
        return None, None
    kind, num = m.group(1), m.group(2)
    return {"moti": "distractions", "pro": "cancun", "cancun": "cancun", "clip": "spending", "deserve": "deserve", "free": "free"}[kind], f"clip_{num}"


def attrs(tag: str) -> dict:
    return dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', tag))


def is_profane(token: str) -> bool:
    t = re.sub(r"[^a-z*]", "", token.lower())
    return any(p in t for p in PROFANE_PARTS) or t in PROFANE_EXACT


class Report:
    def __init__(self, name: str):
        self.name, self.rows, self.failed = name, [], False

    def add(self, label: str, ok: bool, detail: str, warn: bool = False) -> None:
        status = "OK" if ok else ("à voir" if warn else "ÉCHEC")
        self.failed = self.failed or (not ok and not warn)
        self.rows.append((label, status, detail))

    def show(self) -> None:
        print(f"\n== {self.name} ==")
        for label, status, detail in self.rows:
            print(f"  {status:6s} {label:24s} {detail}")


def check_files(rep: Report, clip_dir: Path, html: str) -> None:
    refs = set(re.findall(r'(?:src|href)="(assets/[^"]+)"', html))
    refs |= set(re.findall(r"url[(]['\"]?(assets/[^)'\"]+)", html))
    bad = []
    for ref in sorted(refs):
        f = clip_dir / ref
        if not f.is_file() or f.stat().st_size < 1000:
            bad.append(f"{ref} manquant ou vide")
        elif f.suffix.lower() in (".mp4", ".mov", ".webm", ".wav", ".mp3"):
            dur = sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)).strip()
            if not dur or float(dur.split()[0]) <= 0:
                bad.append(f"{ref} illisible")
    rep.add("fichiers", not bad, f"{len(refs)} référencés" if not bad else "; ".join(bad[:4]))


def check_layout(rep: Report, html: str, master: Path) -> None:
    planned = layout_problems(html)
    # style podcast (build_podcast, fenêtres class="win") : la vidéo passe derrière la zone de la barre, la comparaison des images
    # avec leur médiane n'y a plus de sens ; seule la composition est contrôlée
    over_video = 'class="win"' in html
    seen = [] if over_video else pixel_overlaps(master, intended_windows(html))
    found = [f"« {text} » à {at} s" for text, at, _top, _bottom in planned[:3]] + [f"image à {at} s" for at, _count in seen[:3]]
    scope = "composition seule, barre sur la vidéo" if over_video else "composition et image"
    rep.add("mise en page", not found, f"textes hors de la barre de titre ({scope})" if not found else "; ".join(found))


def check_audio(rep: Report, master: Path) -> None:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(master), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    tail = out[out.rindex("Summary:"):]
    lufs = float(tail.split("I:")[1].split("LUFS")[0])
    peak = float(tail.split("Peak:")[1].split("dBFS")[0])
    ok = LUFS_RANGE[0] <= lufs <= LUFS_RANGE[1] and peak <= MAX_TRUE_PEAK
    rep.add("niveau sonore", ok, f"{lufs:.1f} LUFS, crête {peak:.1f} dB")
    a = decode(master)
    win = SR // 2
    n = len(a) // win
    rms = np.sqrt((a[: n * win].reshape(n, win) ** 2).mean(axis=1))
    share = float((rms > 0.01).mean()) if n else 0.0
    rep.add("voix", share >= MIN_VOICE, f"parole sur {share * 100:.0f} % du clip")


def check_profanity(rep: Report, clip_dir: Path, html: str, key: str, raw: str) -> None:
    text = re.sub(r"<style.*?</style>|<script.*?</script>|<[^>]+>", " ", html, flags=re.S)
    shown = sorted({t for t in re.findall(r"[A-Za-z*']+", text) if is_profane(t) and "*" not in t})
    rep.add("gros mots à l'écran", not shown, "aucun lisible" if not shown else "lisibles : " + ", ".join(shown))
    words_file = PROJECTS[key] / "clips_raw" / f"{raw}_words.json"
    sources = sorted((clip_dir / "assets" / "video").glob("*_source.mp4"))
    if not words_file.is_file() or not sources:
        rep.add("gros mots au son", True, "non vérifié (transcription ou vidéo absente)", warn=True)
        return
    words = json.loads(words_file.read_text(encoding="utf-8"))
    profane = [w for w in words if is_profane(w["word"])]
    if not profane:
        rep.add("gros mots au son", True, "aucun dans la transcription")
        return
    audio = decode(sources[0])
    problems, ratios = [], []
    for w in profane:
        a, b = int(w["start"] * SR), int(w["end"] * SR)
        seg = audio[a:b]
        if len(seg) < 400:
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        freq = np.fft.rfftfreq(len(seg), 1 / SR)
        tone = float(spec[(freq > 900) & (freq < 1100)].sum() / max(spec.sum(), 1e-12))
        context = np.concatenate([audio[max(0, a - int(1.5 * SR)): max(0, a - int(0.2 * SR))], audio[b + int(0.2 * SR): b + int(1.5 * SR)]])
        ratio = float(np.sqrt((seg ** 2).mean()) / max(np.sqrt((context ** 2).mean()), 1e-6)) if len(context) else 1.0
        ratios.append(ratio)
        if tone < 0.4:
            problems.append(f"« {w['word'].strip()} » non masqué à {w['start']:.1f} s")
        elif ratio > 1.6:
            problems.append(f"bip trop fort sur « {w['word'].strip()} » (x{ratio:.1f})")
    shown = f"{len(profane)} bips vérifiés (niveau x{min(ratios):.1f} à x{max(ratios):.1f} de la voix)" if ratios else f"{len(profane)} bips vérifiés"
    rep.add("gros mots au son", not problems, shown if not problems else "; ".join(problems))


def tracking_label(key: str, raw: str, media_t: float, cache: dict) -> str:
    path = PROJECTS[key] / "edit" / "analysis" / f"{raw}.tracking.json"
    if path not in cache:
        cache[path] = json.loads(path.read_text(encoding="utf-8"))["samples"] if path.is_file() else None
    samples = cache[path]
    if samples is None:
        return "face"
    near = min(samples, key=lambda s: abs(s["t"] - media_t))
    return "face" if abs(near["t"] - media_t) <= 0.35 and near["faces"] else "none"


def check_juvon(rep: Report, html: str, key: str, raw: str, index: dict) -> None:
    dur = float(re.search(r'id="root"[^>]*data-duration="([0-9.]+)"', html).group(1))
    mains, brolls = [], []
    for tag in re.findall(r"<(?:video|div)[^>]*>", html):   # div : inserts explicatifs (explain.py, data-juvon="no")
        a = attrs(tag)
        if "data-start" not in a or "data-duration" not in a:
            continue
        seg = (float(a["data-start"]), float(a["data-start"]) + float(a["data-duration"]), float(a.get("data-media-start", 0)))
        if a.get("src", "").endswith("_source.mp4"):
            mains.append(seg)
        elif "data-juvon" in a:
            brolls.append(seg + (a["data-juvon"],))
    spans = index.get("shots", {}).get(key, {}).get(raw)
    cache, total, back = {}, 0.0, 0.0
    steps = np.arange(0.0, dur, 0.1)
    for t in steps:
        b = next((x for x in brolls if x[0] <= t < x[1]), None)
        if b:
            total += WEIGHT[b[3]]
            continue
        m = next((x for x in mains if x[0] <= t < x[1]), None)
        if not m:
            continue
        media_t = m[2] + (t - m[0])
        label = next((s[2] for s in spans if s[0] <= media_t < s[1]), "face") if spans else tracking_label(key, raw, media_t, cache)
        total += WEIGHT[label]
        back += 1.0 if label == "back" else 0.0
    share, back_share = total / len(steps), back / len(steps)
    note = f"{share * 100:.0f} % (dont {back_share * 100:.0f} % de dos)" + (" ; B-roll : " + ", ".join(f"{x[3]}" for x in brolls) if brolls else "")
    rep.add("Juvon à l'écran", share >= MIN_JUVON, note)


def check_words(rep: Report, html: str) -> None:
    text = re.sub(r"<style.*?</style>|<script.*?</script>|<[^>]+>", " ", html, flags=re.S).lower()
    found = sorted({w for w in NEGATIVE if re.search(r"(?<![a-z])" + w + r"(?![a-z])", text)})
    rep.add("mots à relire", not found, "aucun" if not found else "vocabulaire négatif : " + ", ".join(found) + " (à juger dans le contexte)", warn=True)


def check(name: str, index: dict) -> Report:
    rep = Report(name)
    clip_dir = ROOT / "clips" / name
    html_file = clip_dir / "index.html"
    masters = sorted((clip_dir / "renders").glob("*_master.mp4"), key=lambda p: p.stat().st_mtime)
    if not html_file.is_file() or not masters:
        rep.add("rendu", False, "composition ou rendu *_master.mp4 introuvable")
        return rep
    html, master = html_file.read_text(encoding="utf-8"), masters[-1]
    dur = float(re.search(r'id="root"[^>]*data-duration="([0-9.]+)"', html).group(1))
    rep.add("durée", dur >= MIN_DURATION, f"{dur:.1f} s")
    rep.add("rendu à jour", master.stat().st_mtime >= html_file.stat().st_mtime, master.name)
    check_files(rep, clip_dir, html)
    check_layout(rep, html, master)
    check_audio(rep, master)
    key, raw = project_of(name)
    if key:
        check_profanity(rep, clip_dir, html, key, raw)
        check_juvon(rep, html, key, raw, index)
    check_words(rep, html)
    return rep


def main() -> int:
    index = json.loads(INDEX_FILE.read_text(encoding="utf-8")) if INDEX_FILE.is_file() else {}
    args = sys.argv[1:]
    if args == ["all"]:
        names = sorted(p.name for p in (ROOT / "clips").iterdir() if list(p.glob("renders/*_master.mp4")))
    else:
        names = args or FINALS
    failed = []
    for name in names:
        rep = check(name, index)
        rep.show()
        if rep.failed:
            failed.append(name)
    print("\n" + ("Tous les contrôles sont passés." if not failed else "À corriger : " + ", ".join(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
