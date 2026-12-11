"""Retire de `tools/signal_smj.py` l'ancienne petite carte du haut (remplacée par les scènes papier) : constantes, règles CSS, `draw_keyframes`, `card_layers`
et la branche de `stage_page` qui les appelait.

    python -X utf8 scripts_session/nettoyer_carte_ancienne.py

Rien n'est écrit si un repère manque.
"""
import re
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "tools" / "signal_smj.py"


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        sys.exit(f"{label} : trouvé {text.count(old)} fois au lieu d'une ; rien n'est écrit")
    return text.replace(old, new)


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    text = replace_once(text, "CARD_TOP, CARD_H, CARD_LEFT, LEFT_W, RIGHT_LEFT, RIGHT_W = 176, 150, 72, 400, 488, 440\n", "", "constantes de la carte")
    text = replace_once(text, 'CHART = "M 4 62 L 60 54 L 118 58 L 184 38 L 246 42 L 316 20 L 392 4"\n', "", "courbe de la carte")
    text, count = re.subn(r"(?m)^\.cd[^\n]*\n(?:  [^\n]*\n)*", "", text)
    if count != 12:
        sys.exit(f"règles .cd : {count} retirées au lieu de 12 ; rien n'est écrit")
    text, count = re.subn(r"def draw_keyframes.*?(?=def tag_layer)", "", text, count=1, flags=re.S)
    if count != 1:
        sys.exit("draw_keyframes / card_layers introuvables ; rien n'est écrit")
    text = replace_once(text, '''        if row.get("carte") and not row["carte"].get("plein"):
            layer, start, end, flip, line_start = card_layers(f"card{i}", row, rows, i, track)
            layers.append(layer)
            track += 1
            graphics += [start, line_start, flip]
            changes += [start, end]
            events.append(("detail", flip))
        builders = [free_pay_scene] if (row.get("carte") or {}).get("plein") else []
''', '''        builders = [free_pay_scene] if row.get("carte") else []
''', "branche de l'ancienne carte")
    text = replace_once(text, "carte à deux cellules, cartouche de nom, sous-titres", "scènes plein cadre sur papier avec animations Noto, cartouche de nom, sous-titres", "docstring")
    with open(TARGET, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("signal_smj.py : ancienne carte retirée")


if __name__ == "__main__":
    main()
