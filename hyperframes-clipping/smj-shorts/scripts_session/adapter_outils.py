"""Adapte la copie des outils de Raw Law à Social Media Justice (source 1080p à 29,97 i/s, trois caméras à une personne,
aucun logo, 30 i/s en sortie). À lancer une seule fois sur une copie fraîche de rawlaw-shorts/tools :

    python -X utf8 scripts_session/adapter_outils.py

Chaque remplacement doit trouver son texte exactement `count` fois, sinon le script s'arrête sans rien écrire.
"""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"

PATCHES = {
    "build_rl.py": [
        ('MASTER = Path("C:/Users/Gigabyte/Downloads/0ba4165e-4a72-4bbf-9e8d-d59f51afbd37/John-Morgan_Raw-Law-Media_Full-Podcast_4K_Master.mp4")',
         'MASTER = Path("C:/Users/Gigabyte/Downloads/Anthony Johnson Interview.mp4")', 1),
        ('LOGO = ROOT / "brief" / "Raw-Law-Media-Original-Logo.png"', "LOGO = None      # le brief interdit tout logo", 1),
        ("FPS = 24\n", "FPS = 30\n", 1),
        ("BLACK_GROUP = 2", "BLACK_GROUP = -1     # cette source n'a pas de trou noir", 1),
        ("(best + 1) * 1001 / 24000", "(best + 1) * 1001 / 30000", 1),
        ('out.append({"start": a, "solo": shot["group"] == SOLO_GROUP})', 'out.append({"start": a, "solo": True, "cam": shot["group"]})', 1),
        ('if merged and merged[-1]["solo"] == shot["solo"]:', 'if merged and merged[-1].get("cam") == shot.get("cam"):', 1),
    ],
    "framing_rl.py": [
        ("SOURCE_W, SOURCE_H = 3840, 2160", "SOURCE_W, SOURCE_H = 1920, 1080", 1),
        ("MAX_ZOOM = 1.8", "MAX_ZOOM = 2.6", 1),
        ("MAX_EYE_Y = 1000 ", "MAX_EYE_Y = 800 ", 1),
        ('"solo_ms": Frame(1080, 1920, 1.25, 0.60, 0.30)', '"solo_ms": Frame(1080, 1920, 1.78, 0.50, 0.42)', 1),
        ('"solo_cu": Frame(1080, 1920, 1.70, 0.60, 0.30)', '"solo_cu": Frame(1080, 1920, 2.0, 0.50, 0.42)', 1),
    ],
    "compose_rl.py": [
        ("FPS = 24\n", "FPS = 30\n", 1),
        ("SOURCE_FPS = 24000 / 1001", "SOURCE_FPS = 30000 / 1001", 1),
        ("MAX_SOURCE_ZOOM = 2.0 ", "MAX_SOURCE_ZOOM = 2.6 ", 1),
    ],
    "matte_rl.py": [("WIDTH, HEIGHT, FPS = 1080, 1920, 24", "WIDTH, HEIGHT, FPS = 1080, 1920, 30", 1)],
    "render_style.sh": [("--fps 24", "--fps 30", 1)],
    "render_rows.sh": [("--fps 24", "--fps 30", 1)],
    "fx_rl.py": [
        ("rgba(18,9,2,.5)", "rgba(0,7,9,.5)", 1),
        ("rgba(10,5,0,.42)", "rgba(0,5,7,.42)", 1),
    ],
    "montage_rl.py": [
        ("ZOOM_PIVOT_X = 0.30", "ZOOM_PIVOT_X = 0.50", 1),
        ('HOST_TAG = "Raw Law Media podcast host"', 'HOST_TAG = "Mindful Podcast host"', 1),
        ('            solo = next((s["solo"] for s in shots if s["start"] <= (left + right) / 2 < s["end"]), False)\n',
         '            shot = next((s for s in shots if s["start"] <= (left + right) / 2 < s["end"]), {"solo": True, "cam": -1})\n'
         '            solo = shot["solo"]\n', 1),
        ('"t1": cursor + right - a, "solo": solo,', '"t1": cursor + right - a, "solo": solo, "cam": shot.get("cam", -1),', 1),
        ('same_camera = bool(out) and out[-1]["solo"] == block["solo"]', 'same_camera = bool(out) and out[-1].get("cam") == block.get("cam")', 1),
        ('previous["solo"] != block["solo"]', '(previous["solo"], previous.get("cam")) != (block["solo"], block.get("cam"))', 2),
        ('        known["solo"] = eyes[0] if eyes else known.get("solo")\n        return [view(known["solo"], block["layout"])]\n',
         '        key = ("solo", block.get("cam"))        # une position par caméra : chacune montre une autre personne\n'
         '        known[key] = eyes[0] if eyes else known.get(key) or (FR.SOURCE_W / 2, FR.SOURCE_H * .3)\n'
         '        return [view(known[key], block["layout"])]\n', 1),
        ('    shutil.copy(B.LOGO, clip_dir / "assets" / "img" / "logo.png")\n', "", 1),
    ],
    "style_rl.py": [
        ("import montage_rl as M\n", "import montage_rl as M\nimport phone_smj as P\n", 1),
        ("    K.GRADE = grade\n", "    K.GRADE = None      # le studio est déjà sombre et froid : aucun étalonnage chaud\n", 1),
        ('            runs.append({"start": block["t0"], "end": block["t1"], "layout": block["layout"]})',
         '            runs.append({"start": block["t0"], "end": block["t1"], "layout": block["layout"], "who": block["who"], "cam": block.get("cam")})', 1),
        ('if runs and runs[-1]["layout"] == block["layout"] and abs(runs[-1]["end"] - block["t0"]) < .02:',
         'if runs and runs[-1]["layout"] == block["layout"] and runs[-1].get("cam") == block.get("cam") and abs(runs[-1]["end"] - block["t0"]) < .02:', 1),
        ('def auto_tags(blocks: list, windows: list) -> list:\n    runs = visible_runs(blocks, windows)\n'
         '    return tag_on("John Morgan", ("john", "split", "split_john", *M.SOLO), TAG_BOTTOM, runs) + tag_on(M.HOST_TAG, ("host", "split", "split_john"), TAG_TOP, runs)\n',
         'def auto_tags(blocks: list, windows: list, card: dict) -> list:\n'
         '    """Un seul cartouche, demandé par la carte : le nom de la personne qui parle, posé sur un plan où elle est à l\'écran."""\n'
         '    spec = card.get("cartouche")\n'
         '    if not spec:\n'
         '        return []\n'
         '    runs = [r for r in visible_runs(blocks, windows) if r["who"] == "john" and r["start"] >= spec.get("apres", 0)]\n'
         '    run = next((r for r in runs if r["end"] - r["start"] >= TAG_MIN_S), None)\n'
         '    if run is None:\n'
         '        print("  ATTENTION : pas de plan pour le cartouche")\n'
         '        return []\n'
         '    return [(spec, run["start"] + TAG_LEAD_S, min(spec.get("duree", TAG_S), run["end"] - run["start"] - TAG_LEAD_S))]\n', 1),
        ("    tags = auto_tags(blocks, windows)\n"
         "    tag_html = [X.layer(f\"tag{i}\", at, at + length, 90 + i, X.Z_TEXT + 5, f'<div class=\"tag\" style=\"top:{top}px\">{B.html.escape(label)}</div>')\n"
         "                for i, (label, top, at, length) in enumerate(tags)]\n",
         "    tags = auto_tags(blocks, windows, card)\n"
         "    tag_html = [X.layer(f\"tag{i}\", at, at + length, 90 + i, X.Z_TEXT + 5, P.name_tag(spec)) for i, (spec, at, length) in enumerate(tags)]\n", 1),
        ("*tag_html, *title, credit, mark, voice,", "*tag_html, *title, voice,", 1),
        ("{V.VARIETE_CSS}{keyframes}", "{V.VARIETE_CSS}{P.PHONE_CSS}{keyframes}", 1),
        ("            track += 1\n    return out\n\n\ndef strike_after(",
         "            track += 1\n        if row.get(\"ui\"):\n            made = P.ui_layers(f\"ui{i}\", rows, i, track, word_time)\n"
         "            out += made\n            track += len(made)\n    return out\n\n\ndef strike_after(", 1),
        ('        found += [("mot", word_time(rows, i, C.token(row["mot_geant"]["mot"])))] if row.get("mot_geant") else []\n',
         '        found += [("mot", word_time(rows, i, C.token(row["mot_geant"]["mot"])))] if row.get("mot_geant") else []\n'
         '        found += P.ui_events(rows, i, word_time)\n', 1),
        ('        if row.get("mot_geant"):\n            found.append(round(word_time(rows, i, C.token(row["mot_geant"]["mot"])), 2))\n    return found\n',
         '        if row.get("mot_geant"):\n            found.append(round(word_time(rows, i, C.token(row["mot_geant"]["mot"])), 2))\n'
         '        found += P.ui_changes(rows, i, word_time)\n    return found\n', 1),
    ],
}


def main() -> None:
    done = {}
    for name, patches in PATCHES.items():
        text = (TOOLS / name).read_text(encoding="utf-8")
        for old, new, count in patches:
            if text.count(old) != count:
                sys.exit(f"{name} : « {old[:60]}… » trouvé {text.count(old)} fois au lieu de {count} ; rien n'est écrit")
            text = text.replace(old, new)
        done[name] = text
    for name, text in done.items():
        with open(TOOLS / name, "w", encoding="utf-8", newline="\n") as handle:      # Python 3.9 : write_text n'a pas `newline`
            handle.write(text)
        print(f"adapté : {name} ({len(PATCHES[name])} remplacements)")


if __name__ == "__main__":
    main()
