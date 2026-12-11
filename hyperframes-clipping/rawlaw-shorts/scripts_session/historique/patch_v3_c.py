f = "tools/build_lhm.py"
s = open(f, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)
sub('''        fixes = spec.get("word_fix", {})
        retimed = [(w, fixes.get(round(w["start"], 2), (w["start"], w["end"]))) for w in raw]
        return [{**w, "start": t[0], "end": t[1]} for w, t in retimed if t]
''', '''        fixes = spec.get("word_fix", {})
        kept = [fixed_word(w, fixes[round(w["start"], 2)]) if round(w["start"], 2) in fixes else w for w in raw]
        return sorted([w for w in kept if w] + spec.get("word_add", []), key=lambda w: w["start"])
''')
sub('''`word_fix` (instant de début aligné → nouveaux instants, ou None pour retirer un mot que le son ne contient pas)."""
''', '''`word_fix` (voir fixed_word), plus ceux de `word_add` : mots dits que Whisper n'a pas transcrits."""
''')
sub('''def caption_words(n, raw: list) -> list:''', '''def fixed_word(word: dict, fix):
    """Mot corrigé d'après `word_fix` : un texte le remplace, (début, fin) le déplace, None le retire (absent du son)."""
    if fix is None:
        return None
    return {**word, "text": fix} if isinstance(fix, str) else {**word, "start": fix[0], "end": fix[1]}


def caption_words(n, raw: list) -> list:''')
sub('''                word_fix={241.28: (241.28, 242.02)}),''', '''                word_fix={184.66: "100%", 241.28: (241.28, 242.02)}),''')
sub('''                word_fix={1948.86: (1948.86, 1948.98), 1949.32: (1948.98, 1949.14), 1949.62: (1949.14, 1949.42)}),''',
    '''                word_fix={1910.88: "100%", 1942.90: "100%",
                          1948.86: (1948.86, 1948.98), 1949.32: (1948.98, 1949.14), 1949.62: (1949.14, 1949.42)}),''')
sub('''    "01l": dict(cold=(1221.93, 1226.74, "se")),
''', '''    "01l": dict(cold=(1221.93, 1226.74, "se"), word_fix={1215.84: "own"}),
    "01m": dict(word_add=[{"text": t, "start": a, "end": b} for t, a, b in
                          [("have", 1393.24, 1393.38), ("nothing", 1393.38, 1393.62), ("to", 1393.62, 1393.70),
                           ("say", 1393.70, 1393.82), ("or", 1393.90, 1393.98)]]),
''')
sub('''    "01o": dict(keep=[(2947.30, 2962.30, "e")]),
''', '''    "01o": dict(keep=[(2947.30, 2962.30, "e")]),
    "01q": dict(word_fix={1824.60: "that"}),
''')
open(f, "w", encoding="utf-8", newline=chr(13) + chr(10)).write(s)
