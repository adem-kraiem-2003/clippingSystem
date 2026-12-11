f = "tools/build_lhm.py"
s = open(f, encoding="utf-8").read()
old = s[s.index('V3_OVERRIDES = {'):s.index('def plain_ranges')]
new = '''V3_OVERRIDES = {
    "01d": dict(keep=[(0.0, 58.30, "e")]),
    "01f": dict(cold=(220.27, 222.44, "s"),
                keep=[(180.45, 187.96, "e"), (192.93, 193.46, "se"), (194.98, 199.10, "s"), (214.00, 242.10, "e")],
                word_fix={241.28: (241.28, 242.02)}),
    "01g": dict(keep=[(1900.60, 1949.50, "e")],
                word_fix={1948.86: (1948.86, 1948.98), 1949.32: (1948.98, 1949.14), 1949.62: (1949.14, 1949.42)}),
    "01i": dict(keep=[(419.96, 439.19), (493.25, 500.98), (508.86, 525.50, "s"), (533.28, 542.10, "s")]),
    "01j": dict(cold=(611.96, 615.48, "s")),
    "01k1": dict(keep=[(2446.89, 2455.64), (2458.04, 2467.83, "s"), (2490.56, 2499.55), (2501.66, 2512.92), (2527.11, 2545.27)]),
    "01k2": dict(keep=[(2546.95, 2556.15), (2577.08, 2582.08, "e"), (2583.60, 2593.72, "s"), (2607.97, 2624.90), (2657.19, 2666.80)]),
    "01l": dict(cold=(1221.93, 1226.74, "se")),
    "01n": dict(cold=(114.05, 115.92, "e"), keep=[(95.44, 115.92, "e")],
                word_fix={111.84: None, 111.96: (111.84, 112.02)}),
    "01o": dict(keep=[(2947.30, 2962.30, "e")]),
}


'''
assert old in s
s = s.replace(old, new)

old = '''    if spec.get("aligned"):
        return raw
    skip = {round'''
new = '''    if spec.get("aligned"):
        fixes = spec.get("word_fix", {})
        retimed = [(w, fixes.get(round(w["start"], 2), (w["start"], w["end"]))) for w in raw]
        return [{**w, "start": t[0], "end": t[1]} for w, t in retimed if t]
    skip = {round'''
assert old in s
s = s.replace(old, new)

old = '''`skip_words` (instant de début Whisper) sont retirés. Le son n'est pas touché."""
    spec = CLIPS[n]'''
new = '''`skip_words` (instant de début Whisper) sont retirés. Le son n'est pas touché. Version 3 : les mots alignés, sauf ceux de
    `word_fix` (instant de début aligné → nouveaux instants, ou None pour retirer un mot que le son ne contient pas)."""
    spec = CLIPS[n]'''
assert old in s
s = s.replace(old, new)

old = '''                    cut_a, cut_b = frame(quiet_point(src, max(f0, lo))), frame(quiet_point(src, min(f1, hi)))
'''
new = '''                    cut_a, cut_b = quiet_point(src, max(f0, lo)), quiet_point(src, min(f1, hi))
                    if words:
                        cut_a, cut_b = clear_of_neighbours(words, f0, f1, cut_a, cut_b)
                    cut_a, cut_b = frame(cut_a), frame(cut_b)
'''
assert old in s
s = s.replace(old, new)

old = '''            for s0, s1 in spoken:
                lo, hi = frame(max(a, s0)), frame(min(b, s1))
                if mode == "word":
'''
new = '''            for s0, s1 in spoken:
                if mode == "word" and min(b, s1) - max(a, s0) < MIN_WORD_RANGE_S:
                    continue
                lo, hi = frame(max(a, s0)), frame(min(b, s1))
                if mode == "word":
'''
assert old in s
s = s.replace(old, new)

old = 'def segments(n) -> tuple:'
new = '''def clear_of_neighbours(words: list, f0: float, f1: float, cut_a: float, cut_b: float) -> tuple:
    """Bornes d'une hésitation retirée (f0, f1), ramenées pour ne pas mordre le mot aligné d'avant ni celui d'après."""
    solid = [w for w in words if not w.get("interpolated")]
    before = [w["end"] for w in solid if w["end"] <= f0 + FILLER_PAD + .02]
    after = [w["start"] for w in solid if w["start"] >= f1 - FILLER_PAD - .02]
    return max(cut_a, before[-1]) if before else cut_a, min(cut_b, after[0]) if after else cut_b


def segments(n) -> tuple:'''
assert s.count(old) == 1
s = s.replace(old, new)

old = 'FILLER_PAD, REPEAT_GAP = .03, .6\n'
new = 'FILLER_PAD, REPEAT_GAP = .03, .6\nMIN_WORD_RANGE_S = .15       # version 3 : une plage plus courte ne s\'étend pas jusqu\'au mot voisin\n'
assert old in s
s = s.replace(old, new)
open(f, "w", encoding="utf-8", newline=chr(13) + chr(10)).write(s)
