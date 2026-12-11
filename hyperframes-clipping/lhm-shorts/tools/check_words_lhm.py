"""Contrôle son / sous-titres d'un clip LHM rendu : le texte des sous-titres est aligné sur la voix réelle du clip
(clips/lhm_<id>/assets/sfx/voice.wav) avec le modèle de tools/align_lhm.py.
    python -X utf8 tools/check_words_lhm.py 01i2 01e2 ...
Signale deux écarts, qu'une lecture du texte seul ne voit pas :
  - « absent » : mot affiché que le modèle ne retrouve pas dans le son (coupé par le montage, ou ajouté par Whisper) ;
  - « en trop » : parole entre deux mots affichés (fragment d'un mot coupé, mot sans sous-titre) ; lettres lues par le modèle.
Le modèle lit mal certaines syllabes : chaque alerte se vérifie, elle ne prouve rien seule."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import align_lhm as A  # noqa: E402
import build_lhm as B  # noqa: E402

MIN_GAP_S, MIN_LETTERS = .2, 2
ID_TO_CHAR = {v: k for k, v in __import__("json").loads((A.MODEL_DIR / "vocab.json").read_text(encoding="utf-8")).items()}
VOCAB = {v: k for k, v in ID_TO_CHAR.items()}


def caption_list(n) -> list:
    raw = B.caption_words(n, B.source_words(n))
    cold, main = B.segments(n)
    return B.montage_words(raw, cold + main)


def read_letters(lp: np.ndarray) -> str:
    """Lettres lues par le modèle sur un passage (meilleure lettre de chaque image, répétitions et blancs retirés)."""
    best = lp.argmax(axis=1)
    kept = [int(c) for c, prev in zip(best, np.r_[-1, best[:-1]]) if c != prev and c != A.PAD_ID]
    return "".join(ID_TO_CHAR[c] for c in kept).replace("|", " ").strip()


def audit(n, model) -> list:
    words = caption_list(n)
    lp = A.log_probs(A.read_audio(B.S.ROOT / "clips" / f"lhm_{B.clip_id(n)}" / "assets" / "sfx" / "voice.wav"), model).astype(np.float32)
    found = A.align_block(lp, 0, words, VOCAB)
    problems, last_end = [], 0.0
    for w, (start, end, score) in zip(words, found):
        if start is None or (score is not None and score < A.MIN_SCORE):
            problems.append(f"{w['start']:6.2f} s  absent   « {w['text']} »")
            continue
        heard = read_letters(lp[int(last_end / A.FRAME):int(start / A.FRAME)])
        if start - last_end >= MIN_GAP_S and len(heard.replace(" ", "")) >= MIN_LETTERS:
            problems.append(f"{last_end:6.2f} s  en trop  « {heard} » (avant « {w['text']} »)")
        last_end = end
    heard = read_letters(lp[int(last_end / A.FRAME):])
    if len(heard.replace(" ", "")) >= MIN_LETTERS:
        problems.append(f"{last_end:6.2f} s  en trop  « {heard} » (fin du clip)")
    return problems


if __name__ == "__main__":
    wav2vec = A.load_model()
    for key in sys.argv[1:]:
        key = B.key_of(key)
        lines = audit(key, wav2vec)
        print(f"== lhm_{key} : {len(lines)} alerte(s)")
        print("\n".join(f"  {line}" for line in lines))
