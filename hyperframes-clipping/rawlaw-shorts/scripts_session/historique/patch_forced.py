from pathlib import Path

path = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools/montage_rl.py")
text = path.read_text(encoding="utf-8")
old = '''            fresh = forced or next(cycles[kind])
            layout = next(cycles[kind]) if fresh == layout else fresh
            held, step = 0.0, 0
'''
new = '''            repeated = forced == layout
            fresh = forced or next(cycles[kind])
            layout = fresh if forced or fresh != layout else next(cycles[kind])
            held, step = 0.0, step + 1 if repeated else 0
'''
if old not in text:
    raise SystemExit("introuvable")
path.write_text(text.replace(old, new), encoding="utf-8")
print("ok")
