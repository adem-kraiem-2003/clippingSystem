"""Étape `rows` : relire la carte sans refaire la vidéo de base. Aucun antislash dans les motifs."""
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
NL = chr(10)

style = ROOT / "tools" / "style_rl.py"
text = style.read_text(encoding="utf-8")

function = '''def stage_rows(name: str) -> None:
    """Relit la carte sans refaire la vidéo de base : les lignes (effets, textes, scènes) sont recalculées, les blocs, les mots et le cadrage
    restent ceux du dernier rendu complet. Refuse si le montage, le nombre de lignes, les passages détourés ou les cadres imposés ont changé."""
    card = C.load(name)
    clip_dir = clip_dir_of(card)
    path = clip_dir / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    montage = E.build_montage(card)
    if abs(montage.duration - state["duration"]) > 1e-3 or len(montage.words) != len(state["words"]):
        raise SystemExit("le montage a changé : refaire le rendu complet (base)")
    rows = C.resolve(card, montage.words)
    if len(rows) != len(state["rows"]):
        raise SystemExit("le nombre de lignes a changé : refaire le rendu complet (base)")

    def person_windows(items: list) -> list:
        return [(i, (row.get("fx") or {}).get("type")) for i, row in enumerate(items) if (row.get("fx") or {}).get("type") in MATTE_TYPES and not (row.get("fx") or {}).get("vide")
                and not (row.get("fx") or {}).get("sans_personne") and (row.get("fx") or {}).get("type") != "papier"]

    if person_windows(rows) != person_windows(state["rows"]):
        raise SystemExit("les passages détourés ont changé : refaire le rendu complet (base)")
    if auto_frames(card, rows, montage.words) != auto_frames(card, state["rows"], montage.words):
        raise SystemExit("les cadres imposés ont changé : refaire le rendu complet (base)")
    state["rows"] = rows
    path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    C.write_view(name, card, rows, montage.duration)
    print(f"{card['clip']}: lignes relues ({len(rows)}), vidéo de base conservée")


'''
anchor = "def stage_check(name: str) -> None:"
assert text.count(anchor) == 1
text = text.replace(anchor, function + anchor)
cli_old = '{"base": stage_base, "page": stage_page, "check": stage_check}'
assert text.count(cli_old) == 1
text = text.replace(cli_old, '{"base": stage_base, "page": stage_page, "check": stage_check, "rows": stage_rows}')
style.write_text(text, encoding="utf-8")

# script de rendu neuf : le script en cours d'exécution n'est jamais modifié
source = (ROOT / "tools" / "render_style.sh").read_text(encoding="utf-8")
marker = 'python -X utf8 tools/style_rl.py "$card" page | tail -9'
assert source.count(marker) == 1
script = source.replace(marker, 'python -X utf8 tools/style_rl.py "$card" rows | tail -3' + NL + marker)
script = script.replace("# Clip au style Ref 1, de la carte au master : bash tools/render_style.sh a14s [base|matte|page]",
                        "# Comme render_style.sh, mais relit d'abord la carte sans refaire la vidéo de base ni les détourages : bash tools/render_rows.sh f04")
(ROOT / "tools" / "render_rows.sh").write_text(script, encoding="utf-8")
print("étape rows et render_rows.sh écrits")
