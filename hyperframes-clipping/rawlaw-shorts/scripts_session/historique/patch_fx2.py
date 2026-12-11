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
    ('.paper {{ position: absolute; inset: 0; background: {CREAM}; animation: paper-in .13s steps(1, end) both; }}',
     '.paperbg {{ position: absolute; inset: 0; background: {CREAM}; animation: paper-in .13s steps(1, end) both; }}'),
])
patch("style_rl.py", [
    ("""'<div class="paper"></div>'""", """'<div class="paperbg"></div>'"""),
    ('''    points = sorted({(min(max(f["t"], start), end), *zone_point(f, fx["zone"])) for f in inside})
    head = {key: float(np.median([f[key] for f in inside])) for key in ("w", "h")}
    return X.hud(f"hud{i}", fx["label"], start, end, track, points, zone_size(head, fx["zone"]))
''', '''    head = {key: float(np.median([f[key] for f in inside])) for key in ("w", "h")}
    size = zone_size(head, fx["zone"])
    lowest = size[1] / 2 + HUD_TOP_MARGIN
    points = sorted({(min(max(f["t"], start), end), zone_point(f, fx["zone"])[0], max(zone_point(f, fx["zone"])[1], lowest)) for f in inside})
    return X.hud(f"hud{i}", fx["label"], start, end, track, points, size)
'''),
    ('LINE_WORDS, LINE_CHARS = 3, 20\n', 'LINE_WORDS, LINE_CHARS = 3, 20\nHUD_TOP_MARGIN = 230      # l\'étiquette du cadre reste sous la zone des plateformes\n'),
    ('''    return {"menton": (head["w"] * 1.0, head["h"] * .52), "visage": (head["w"] * 1.15, head["h"] * 1.2),
            "tete": (head["w"] * 1.6, head["h"] * 1.75)}[zone]
''', '''    return {"menton": (head["w"] * 1.0, head["h"] * .52), "visage": (head["w"] * 1.15, head["h"] * 1.2),
            "tete": (head["w"] * 1.5, head["h"] * 1.5)}[zone]
'''),
])
print("ok")
