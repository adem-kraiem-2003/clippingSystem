from pathlib import Path

path = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools/montage_rl.py")
text = path.read_text(encoding="utf-8")
pairs = [
    ('''def view(eye: tuple, name: str) -> dict:
    frame = FR.FRAMES[name]
    box = FR.crop_box(eye, frame)
    return {"box": box, "eyes": K.anchor(box, frame)}
''', '''def view(eye: tuple, name: str) -> dict:
    """Le point fixe du zoom est à gauche du visage, donc une tête qui grossit s'éloigne du logo ; dans le panneau du bas il est
    en haut, pour qu'elle s'éloigne aussi des sous-titres posés sur la couture."""
    frame = FR.FRAMES[name]
    box = FR.crop_box(eye, frame)
    pivot_y = box[1] if name.startswith("split_bottom") else K.anchor(box, frame)[1]
    return {"box": box, "eyes": (box[0] + ZOOM_PIVOT_X * box[2], pivot_y)}
'''),
    ('''EDGE_S = 0.05
''', '''EDGE_S = 0.05
ZOOM_PIVOT_X = 0.30
MAX_HOLD_S = 3.6
'''),
    ('''or held >= MAX_FRAME_S or previous is None \\
''', '''or held + length >= MAX_HOLD_S or previous is None \\
'''),
    ('''MAX_FRAME_S = 3.2
''', ''),
]
for old, new in pairs:
    if old not in text:
        raise SystemExit(f"introuvable : {old[:50]}")
    text = text.replace(old, new)
path.write_text(text, encoding="utf-8")
print("ok")
