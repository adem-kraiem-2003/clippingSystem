"""Alignement forcé des mots d'un épisode LHM sur le son (wav2vec2-base-960h, assets/models/, sans réseau) : le texte de Whisper ne
change pas, seuls les instants sont recalés. Whisper se trompe de 0,2 à 0,5 s près des pauses (mots étirés sur le silence).

    python -X utf8 -I tools/align_lhm.py 01      → assets/source/lhm_01_words_aligned.json (mêmes mots + « score »)

Le modèle donne, toutes les 20 ms, la probabilité de chaque lettre (review/lhm_NN_emissions.npy, calculé une fois). Les mots sont
alignés par blocs qui se recouvrent : un chemin de Viterbi parcourt les lettres du bloc ; le début et la fin de la fenêtre, les pauses
entre les mots et les mots sans lettres (chiffres, %) passent par un état libre de score fixe, ce qui absorbe la parole voisine et ce
que Whisper n'a pas transcrit. Un mot au score trop bas est réparti entre ses voisins (« interpolated »)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
from transformers import Wav2Vec2ForCTC

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "assets" / "models" / "wav2vec2-base-960h"
SR, HOP = 16000, 320
FRAME = HOP / SR
WINDOW_S, CONTEXT_S = 30, 1
PAD_ID, SEP_ID, FREE = 0, 4, -1                # blanc, séparateur de mots, état libre
FREE_SCORE = -4.0                              # score par image de l'état libre (log-probabilité)
BLOCK, MARGIN, SLACK_S = 36, 6, 2.5            # mots par bloc, mots de recouvrement de chaque côté, marge de la fenêtre
TAIL_S = .04                                   # les pics du modèle s'arrêtent un peu avant la fin réelle du mot
MIN_SCORE = -5.0                               # sous ce score moyen par lettre, le mot n'est pas retrouvé dans le son


def load_model() -> Wav2Vec2ForCTC:
    return Wav2Vec2ForCTC.from_pretrained(str(MODEL_DIR), local_files_only=True, use_safetensors=True).eval()


def read_audio(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def log_probs(audio: np.ndarray, model: Wav2Vec2ForCTC) -> np.ndarray:
    """Log-probabilités des lettres, une ligne par 20 ms (float16)."""
    out = []
    with torch.inference_mode():
        for a in range(0, len(audio), WINDOW_S * SR):
            lo, hi = max(a - CONTEXT_S * SR, 0), min(a + (WINDOW_S + CONTEXT_S) * SR, len(audio))
            x = audio[lo:hi]
            logits = model(torch.from_numpy((x - x.mean()) / np.sqrt(x.var() + 1e-7))[None]).logits[0]
            first = (a - lo) // HOP
            out.append(torch.log_softmax(logits, -1).numpy()[first:first + WINDOW_S * SR // HOP].astype(np.float16))
    return np.concatenate(out)


def emissions(no: str) -> np.ndarray:
    """Log-probabilités de tout l'épisode, calculées une fois et gardées dans review/."""
    cache = ROOT / "review" / f"lhm_{no}_emissions.npy"
    if cache.exists():
        return np.load(cache)
    result = log_probs(read_audio(ROOT / "assets" / "source" / f"lhm_{no}.mp4"), load_model())
    np.save(cache, result)
    return result


def letters(text: str, vocab: dict) -> list:
    """Identifiants des lettres d'un mot ; vide si le mot n'a pas de lettre ou contient un chiffre (il passera par l'état libre)."""
    word = text.upper().replace("’", "'")
    if re.search(r"\d|%", word):
        return []
    return [vocab[c] for c in word if c in vocab and c not in "|"]


def viterbi(lp: np.ndarray, tokens: list) -> np.ndarray:
    """État de chaque image sur le meilleur chemin ; états : 0 = avant, 1..n = tokens, n + 1 = après."""
    pad = lp[:, PAD_ID]
    free = np.maximum(pad, FREE_SCORE)
    n = len(tokens) + 2
    stay, adv = np.empty((len(lp), n), np.float32), np.empty((len(lp), n), np.float32)
    stay[:, 0], adv[:, 0], stay[:, -1], adv[:, -1] = free, -np.inf, free, free
    for j, tok in enumerate(tokens, 1):
        if tok == FREE:
            stay[:, j] = adv[:, j] = FREE_SCORE
        elif tok == SEP_ID:
            adv[:, j] = np.maximum(lp[:, SEP_ID], pad)
            stay[:, j] = np.maximum(adv[:, j], FREE_SCORE)
        else:
            adv[:, j], stay[:, j] = lp[:, tok], np.maximum(pad, lp[:, tok])
    score = np.full(n, -np.inf, np.float32)
    score[0] = 0
    moved = np.zeros((len(lp), n), bool)
    for t in range(len(lp)):
        advanced = np.concatenate(([-np.inf], score[:-1])) + adv[t]
        stayed = score + stay[t]
        moved[t] = advanced > stayed
        score = np.maximum(advanced, stayed)
    path, j = np.empty(len(lp), np.int32), n - 1
    for t in range(len(lp) - 1, -1, -1):
        path[t] = j
        j -= int(moved[t, j])
    return path


def align_block(lp: np.ndarray, first_frame: int, words: list, vocab: dict) -> list:
    """(début, fin, score) de chaque mot du bloc ; score None si le mot est sans lettres, instants None s'il n'est pas retrouvé."""
    tokens, owner = [], []
    for i, w in enumerate(words):
        ids = letters(w["text"], vocab) or [FREE]
        if tokens:
            tokens.append(SEP_ID)
            owner.append(-1)
        tokens += ids
        owner += [i] * len(ids)
    path = viterbi(lp, tokens)
    frames = {}
    for t, state in enumerate(path):
        if 1 <= state <= len(tokens) and owner[state - 1] >= 0:
            frames.setdefault(owner[state - 1], []).append((t, tokens[state - 1]))
    out = []
    for i in range(len(words)):
        spans = frames.get(i)
        if not spans:
            out.append((None, None, None))
            continue
        ids = [tok for _t, tok in spans]
        spoken = [t for t, tok in spans if tok == FREE or lp[t, tok] >= lp[t, PAD_ID]] or [spans[0][0]]
        peaks = [float(lp[t, tok]) for t, tok in spans if tok != FREE and lp[t, tok] >= lp[t, PAD_ID]]
        score = None if FREE in ids else (float(np.mean(peaks)) if peaks else MIN_SCORE - 1)
        out.append(((first_frame + spans[0][0]) * FRAME, (first_frame + spoken[-1] + 1) * FRAME + TAIL_S, score))
    return out


def align(no: str) -> list:
    words = json.loads((ROOT / "assets" / "source" / f"lhm_{no}_words.json").read_text(encoding="utf-8"))
    vocab = json.loads((MODEL_DIR / "vocab.json").read_text(encoding="utf-8"))
    lp = emissions(no).astype(np.float32)
    done = [None] * len(words)
    step = BLOCK - 2 * MARGIN
    for a in range(0, len(words), step):
        lo, hi = max(a - MARGIN, 0), min(a + step + MARGIN, len(words))
        f0 = max(int((words[lo]["start"] - SLACK_S) / FRAME), 0)
        f1 = min(int((words[hi - 1]["end"] + SLACK_S) / FRAME), len(lp))
        for k, r in enumerate(align_block(lp[f0:f1], f0, words[lo:hi], vocab), lo):
            if a <= k < a + step:
                done[k] = r
    good = [r[0] is not None and (r[2] is None or r[2] >= MIN_SCORE) for r in done]
    out = [{**w, "start": round(r[0], 3), "end": round(r[1], 3), "score": r[2]} if ok else dict(w)
           for w, r, ok in zip(words, done, good)]
    interpolate(out, good)
    (ROOT / "assets" / "source" / f"lhm_{no}_words_aligned.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"lhm_{no} : {sum(good)} mots alignés, {len(good) - sum(good)} placés entre leurs voisins, sur {len(words)}")
    return out


def interpolate(words: list, good: list) -> None:
    """Mots au score trop bas (débit rapide, rires) : ils restent, marqués « interpolated », répartis entre leurs voisins alignés
    selon leur longueur, sans déborder des instants de Whisper quand ceux-ci tombent dans l'intervalle."""
    i = 0
    while i < len(words):
        if good[i]:
            i += 1
            continue
        j = i
        while j < len(words) and not good[j]:
            j += 1
        lo = words[i - 1]["end"] if i else words[i]["start"]
        hi = words[j]["start"] if j < len(words) else words[j - 1]["end"]
        a, b = max(lo, words[i]["start"]), min(hi, words[j - 1]["end"])
        if b - a < .06 * (j - i):
            a, b = lo, max(hi, lo + .06 * (j - i))
        sizes = [max(len(w["text"]), 1) for w in words[i:j]]
        t = a
        for w, size in zip(words[i:j], sizes):
            step = (b - a) * size / sum(sizes)
            w.update(start=round(t, 3), end=round(t + step, 3), score=None, interpolated=True)
            t += step
        i = j


if __name__ == "__main__":
    torch.set_num_threads(10)
    align(sys.argv[1].removeprefix("lhm_"))
