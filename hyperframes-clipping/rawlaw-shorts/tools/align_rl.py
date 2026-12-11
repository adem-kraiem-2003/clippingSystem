"""Alignement forcé de l'épisode Raw Law avec le moteur LHM, sans modifier les fichiers de LHM.

    python -X utf8 tools/align_rl.py    → source/words_aligned.json
"""
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ENGINE = Path("D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools/align_lhm.py")

spec = importlib.util.spec_from_file_location("align_lhm", ENGINE)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


def main() -> None:
    words = json.loads((ROOT / "source" / "audio_full_words.json").read_text(encoding="utf-8"))
    cache = ROOT / "review" / "emissions.npy"
    if not cache.exists():
        audio = engine.read_audio(ROOT / "source" / "audio_full.wav")
        np.save(cache, engine.log_probs(audio, engine.load_model()))
    vocab = json.loads((engine.MODEL_DIR / "vocab.json").read_text(encoding="utf-8"))
    lp = np.load(cache).astype(np.float32)
    done = [None] * len(words)
    step = engine.BLOCK - 2 * engine.MARGIN
    for a in range(0, len(words), step):
        lo, hi = max(a - engine.MARGIN, 0), min(a + step + engine.MARGIN, len(words))
        f0 = max(int((words[lo]["start"] - engine.SLACK_S) / engine.FRAME), 0)
        f1 = min(int((words[hi - 1]["end"] + engine.SLACK_S) / engine.FRAME), len(lp))
        for k, r in enumerate(engine.align_block(lp[f0:f1], f0, words[lo:hi], vocab), lo):
            if a <= k < a + step:
                done[k] = r
    good = [r[0] is not None and (r[2] is None or r[2] >= engine.MIN_SCORE) for r in done]
    out = [{**w, "start": round(r[0], 3), "end": round(r[1], 3), "score": r[2]} if ok else dict(w)
           for w, r, ok in zip(words, done, good)]
    engine.interpolate(out, good)
    (ROOT / "source" / "words_aligned.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"{sum(good)} mots alignés, {len(good) - sum(good)} interpolés, sur {len(words)}")


if __name__ == "__main__":
    engine.torch.set_num_threads(10)
    main()
