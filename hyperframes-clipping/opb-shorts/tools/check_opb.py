"""Contrôle des règles de la campagne « Other People's Business » (MasterClass) avant de montrer un clip.

    python tools/check_opb.py opb_08 opb_07        # ou all

Réutilise tools/check_rules.py (durée ≥ 10 s, rendu à jour, fichiers, niveau sonore, voix, mots à relire) et ajoute :
  - « Other People's Business » à l'écran (le brief l'exige dans la légende ou à l'écran) ;
  - nos textes ajoutés (barre, accroche, chiffres) : aucun nom de marque / émission / podcast tiers, aucun hashtag ;
  - aucun gros mot lisible à l'écran, et chaque gros mot du son remplacé par le bip (énergie autour de 1 kHz) ;
  - sons ajoutés : seulement les bruitages légers autorisés, jamais de musique.
Code de sortie 1 s'il y a au moins un ÉCHEC."""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_opb as B  # noqa: E402
from check_rules import MIN_DURATION, SR, Report, check_audio, check_files, check_words, decode  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BRAND = "other people's business"
# noms cités dans les clips de l'épisode et grandes marques : à ne pas reprendre dans NOS textes (la parole d'origine reste)
WATCHLIST = ("snoop", "kendrick", "drake", "eminem", "mgk", "biggie", "tupac", "questlove", "black thought", "roots", "dj clue",
             "mtv", "youtube", "spotify", "apple music", "tiktok", "instagram", "netflix", "20 vs 1", "20v1")
ALLOWED_SFX = {B.SFX_HOOK[0], B.SFX_POP[0]}
MAX_SFX = 6
BLEEP_BAND = (900, 1100)
MIN_BLEEP_SHARE = .5


def visible(html: str) -> str:
    return re.sub(r"<style.*?</style>|<script.*?</script>|<[^>]+>", " ", html, flags=re.S)


def added_texts(html: str) -> str:
    """Textes que nous ajoutons (barre de titre, accroche, chiffres, schémas), sans les sous-titres de la parole d'origine."""
    parts = re.findall(r'<div id="(?:topbar|hook|pop\d+|gx\d+|nt_\w+|endc|sign)"[^>]*>(.*?)</div>\s*(?=<div id=|<audio|$)', html, flags=re.S)
    joined = " ".join(parts).replace('</span><span class="b"', '</span> <span class="b"')   # les deux lignes de l'accroche
    joined = joined.replace('<span class="chip"', ' <span class="chip"')                  # une chip = un mot séparé
    joined = re.sub(r"<i\b[^>]*>.*?</i>", "", joined, flags=re.S)                # caractères au hasard du décodage
    joined = re.sub(r"</?(?:b|span)\b[^>]*>", "", joined)                          # lettres décodées recollées
    return re.sub(r"\s+", " ", visible(joined)).strip().lower()


def bleep_shares(master: Path, spans: list) -> list:
    """Part de l'énergie entre 900 et 1100 Hz sur chaque passage bipé du rendu final."""
    a = decode(master)
    out = []
    for t0, t1 in spans:
        seg = a[int(t0 * SR):int(t1 * SR)]
        if len(seg) < 64:
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        freqs = np.fft.rfftfreq(len(seg), 1 / SR)
        band = spec[(freqs >= BLEEP_BAND[0]) & (freqs <= BLEEP_BAND[1])].sum()
        out.append(float(band / (spec.sum() + 1e-12)))
    return out


def check(name: str) -> Report:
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
    check_audio(rep, master)
    text = visible(html).lower()
    rep.add("marque à l'écran", BRAND in text.replace("’", "'"), "« Other People's Business » visible" if BRAND in text else "absente")
    ours = added_texts(html)
    named = [w for w in WATCHLIST if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", ours)]
    rep.add("nos textes", not named and "#" not in ours, "aucun nom tiers ni hashtag" if not named and "#" not in ours
            else "à retirer : " + ", ".join(named + (["#"] if "#" in ours else [])))
    shown = [w for w in re.findall(r"[a-z*']+", text) if any(p in w for p in ("fuck", "shit", "bitch")) and "*" not in w]
    rep.add("gros mots à l'écran", not shown, "aucun lisible" if not shown else ", ".join(sorted(set(shown))))
    key = B.key_of(name)
    words = json.loads((B.SOURCE / f"opb_{B.source_no(key):02d}_words.json").read_text(encoding="utf-8"))
    cold, main = B.segments(key)
    spans = [span for w in words if B.profane(w["text"]) for span in B.montage_spans(cold + main, w["start"], w["end"])]
    shares = bleep_shares(master, spans)
    ok = all(s >= MIN_BLEEP_SHARE for s in shares)
    rep.add("bips", ok, "aucun gros mot" if not spans else f"{len(shares)} bip(s), part à 1 kHz : " + ", ".join(f"{s:.0%}" for s in shares))
    sfx = re.findall(r'<audio id="sfx\d+" src="assets/sfx/([^"]+)\.wav"', html)
    bad = [s for s in sfx if s not in ALLOWED_SFX or "music" in s]
    rep.add("sons ajoutés", not bad and len(sfx) <= MAX_SFX, f"{len(sfx)} bruitage(s) léger(s), pas de musique" if not bad and len(sfx) <= MAX_SFX
            else "non autorisés : " + ", ".join(bad or [f"{len(sfx)} sons"]))
    check_words(rep, html)
    return rep


def main() -> int:
    args = sys.argv[1:]
    names = sorted(p.name for p in (ROOT / "clips").iterdir() if p.name.startswith("opb_")) if args in ([], ["all"]) else args
    failed = []
    for name in names:
        rep = check(name)
        rep.show()
        if rep.failed:
            failed.append(name)
    print("\n" + ("Tous les contrôles sont passés." if not failed else "À corriger : " + ", ".join(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
