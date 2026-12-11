"""Vérifie les sous-titres d'un clip contre une transcription indépendante de son audio final.

    python -X utf8 scripts_session/verifier_transcription.py s01

1. Transcrit l'audio du master avec Whisper (outil de LHM, Python de clipper), dans review/verif_<clip>/.
2. Compare, mot à mot, ce que la carte affiche avec ce que Whisper entend.
Une différence n'est pas forcément une erreur (Whisper se trompe aussi) : elle désigne ce que l'utilisateur doit écouter.
"""
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import carte_rl as C  # noqa: E402
import edit_rl as E  # noqa: E402

PYTHON = "D:/clippingsystem/clipping-system/.venv/Scripts/python.exe"
TRANSCRIBE = "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools/transcribe_local.py"


def tokens(text: str) -> list:
    return [t for t in (re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'")) for w in text.split()) if t]


def main(name: str) -> None:
    card = C.load(name)
    clip = card["clip"]
    work = ROOT / "review" / f"verif_{clip}"
    work.mkdir(parents=True, exist_ok=True)
    copy = work / f"{clip}_master.mp4"
    shutil.copy(ROOT / "finals" / f"{clip}_master.mp4", copy)
    subprocess.run([PYTHON, "-X", "utf8", TRANSCRIBE, str(copy)], check=True, capture_output=True)
    heard = json.loads((work / f"{clip}_master_words.json").read_text(encoding="utf-8"))
    shown = E.build_montage(card).words
    a = [t for w in shown for t in tokens(w["text"])]
    b_words = [(t, w["start"]) for w in heard for t in tokens(w["text"])]
    b = [t for t, _s in b_words]
    matcher = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    print(f"{clip} : {len(a)} mots affichés, {len(b)} mots entendus, ressemblance {matcher.ratio():.3f}")
    differences = 0
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        differences += 1
        at = b_words[j1][1] if j1 < len(b_words) else b_words[-1][1]
        print(f"  {op:8s} à {at:5.1f} s : affiché « {' '.join(a[i1:i2]) or '—'} »  /  entendu « {' '.join(b[j1:j2]) or '—'} »")
    print("aucune différence" if not differences else f"{differences} différence(s) à écouter")
    (work / "comparaison.txt").write_text(f"{matcher.ratio():.3f}\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
