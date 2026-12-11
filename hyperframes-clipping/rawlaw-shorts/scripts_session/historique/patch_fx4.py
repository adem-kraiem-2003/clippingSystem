from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:70]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("fx_rl.py", [
    ('font: 900 62px/1 "Black"; color: #fff; white-space: nowrap;', 'font: 900 52px/1 "Black"; color: #fff; white-space: nowrap;'),
    ('ARC_FIRST, ARC_LAST = 30, 90 ', 'ARC_FIRST, ARC_LAST = 27, 95 '),
    ('''    count = max(len(words) - 1, 1)
    spans = []
    for i, (text, at) in enumerate(words):
        goal = ARC_FIRST + (ARC_LAST - ARC_FIRST) * i / count
''', '''    total = sum(len(text) + 1 for text, _at in words)
    spans, done = [], 0
    for text, at in words:
        goal = ARC_FIRST + (ARC_LAST - ARC_FIRST) * (done + len(text) / 2) / total
        done += len(text) + 1
'''),
    ('''def ribbon_pair(cid: str, start: float, end: float, track: int, head: dict, color: str = BROWN) -> list:
''', '''def silhouette_head(head: dict) -> dict:
    """Position de la tête une fois la silhouette réduite vers le coin bas droit (voir `.person.sil`)."""
    return {**head, "x": OUT_W - (OUT_W - head["x"]) * SIL_SCALE, "y": OUT_H - (OUT_H - head["y"]) * SIL_SCALE}


def ribbon_pair(cid: str, start: float, end: float, track: int, head: dict, color: str = BROWN) -> list:
'''),
    ('BIG_TOP = 172\n', 'BIG_TOP = 172\nSIL_SCALE = .72\nOUT_W, OUT_H = 1080, 1920\n'),
])
patch("style_rl.py", [(
    '''                layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track + 1, head, X.GREEN)
''', '''                layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track + 1, X.silhouette_head(head), X.GREEN)
''')])
print("ok")
