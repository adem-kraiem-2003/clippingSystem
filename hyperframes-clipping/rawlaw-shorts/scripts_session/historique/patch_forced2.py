from pathlib import Path

path = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools/montage_rl.py")
text = path.read_text(encoding="utf-8")
old = '''        forced = next((c[2] for c in forced_frames if c[0] - .01 <= block["src"] < c[1]), None)
'''
new = '''        forced = next((c[2] for c in forced_frames if c[0] - .01 <= block["src"] < c[1]), None)
        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
'''
if old not in text:
    raise SystemExit("introuvable")
path.write_text(text.replace(old, new), encoding="utf-8")
print("ok")
