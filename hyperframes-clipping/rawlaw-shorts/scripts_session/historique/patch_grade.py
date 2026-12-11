from pathlib import Path

path = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools/compose_rl.py")
text = path.read_text(encoding="utf-8")
pairs = [
    ('INTENSITY_DEFAULT = 2\n', 'INTENSITY_DEFAULT = 2\nGRADE = None             # fonction appliquée à chaque image finale, si le style en demande une\n'),
    ('''        return panel(image, views[0], OUT_H, drift * moment)
''', '''        return finish(panel(image, views[0], OUT_H, drift * moment))
'''),
    ('''    return np.vstack(panels)
''', '''    return finish(np.vstack(panels))
'''),
    ('''def compose(image: np.ndarray, block: dict, at: float, beats: list) -> np.ndarray:
''', '''def finish(image: np.ndarray) -> np.ndarray:
    return GRADE(image) if GRADE else image


def compose(image: np.ndarray, block: dict, at: float, beats: list) -> np.ndarray:
'''),
]
for old, new in pairs:
    if old not in text:
        raise SystemExit(f"introuvable : {old[:50]}")
    text = text.replace(old, new)
path.write_text(text, encoding="utf-8")

catalog = Path("D:/clippingsystem/hyperframes-clipping/motion-library/CATALOGUE_REFERENCES.md")
body = catalog.read_text(encoding="utf-8")
entry = """### R33. Ref 1, vidéo fournie par l'utilisateur : la référence à viser
- **URL** : fichier fourni, `Video_by_viashaan.mp4`
- **Preuve** : vue et transcrite, [panneau monté](evidence/refs/33_ref1_viashaan/panel_edite.jpg), [fiche de style](STYLE_REF1.md)
- **Mouvement** : chaque groupe de mots change l'image : mots derrière la tête, monde papier en silhouette, ruban, cadre de suivi, chiffre géant derrière le sujet.
- **Technique** : grand changement toutes les 1 à 2 s, texte toutes les 0,3 à 0,6 s, transitions de 2 à 4 images.
- **Usage** : tous les clips des campagnes libres.
- **Classement** : `créer`. **Priorité** : P1. **Coût** : L.

"""
marker = "## Rejets techniques"
if "### R33." not in body:
    body = body.replace(marker, "## Références fournies par l'utilisateur\n\n" + entry + marker)
    catalog.write_text(body, encoding="utf-8")
print("ok")
