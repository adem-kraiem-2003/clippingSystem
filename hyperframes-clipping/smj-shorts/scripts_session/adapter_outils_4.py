"""Quatrième adaptation : marge au-dessus de la tête.

Dans la source de Social Media Justice, la tête d'AJ touche presque le haut de l'image : le recadrage vertical était bloqué en haut et
ne laissait aucune place à un mot d'affiche ni à une carte au-dessus de lui. Le recadrage peut maintenant dépasser le haut de l'image de
HEADROOM fois sa hauteur ; les lignes manquantes répètent la première ligne de l'image (`BORDER_REPLICATE`, déjà utilisé par la caméra). Le fond
est un mur à lamelles verticales sombres : la répétition le prolonge sans couture. Rien d'autre n'est modifié dans l'image.
À lancer une seule fois, après adapter_outils_3.py.
"""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"
PATCHES = {
    "framing_rl.py": [
        ("MAX_EYE_Y = 800 ", "HEADROOM = 0.30           # part de la hauteur du cadre qu'on peut prendre au-dessus du haut de l'image (fond répété)\nMAX_EYE_Y = 800 ", 1),
        ("    y = int(min(max(eye[1] - frame.eye_y * height, 0), SOURCE_H - height)) // 2 * 2\n",
         "    y = int(min(max(eye[1] - frame.eye_y * height, -HEADROOM * height), SOURCE_H - height)) // 2 * 2\n", 1),
    ],
    "compose_rl.py": [
        ("    top = min(max(eyes[1] - (eyes[1] - y) / zoom, 0), FR.SOURCE_H - height_z)\n",
         "    top = min(max(eyes[1] - (eyes[1] - y) / zoom, -FR.HEADROOM * height_z), FR.SOURCE_H - height_z)\n", 1),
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
        with open(TOOLS / name, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print(f"adapté : {name} ({len(PATCHES[name])} remplacements)")


if __name__ == "__main__":
    main()
