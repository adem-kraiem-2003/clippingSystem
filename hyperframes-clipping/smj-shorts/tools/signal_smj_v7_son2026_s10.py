"""Passe son 2026 du clip 10 (13 nov. 2026) : comme signal_smj_v7_son2026.py (clip 9), plus les ticks et la note de fin.

Aucun module existant n'est modifié : ce script règle les recettes (sons de assets/sfx_2026/, CC0, voir LICENSES.md) puis lance l'étape `page` de signal_smj_v7.py.
Le clip 10 n'utilise que des ticks (tic, detail), les accents de mots (mot) et la note de fin : les « tambours » y sont les accents de mots.

Usage : python -X utf8 tools/signal_smj_v7_son2026_s10.py <carte> page
"""
import runpy
from pathlib import Path

import montage_rl as M
import sfx_lhm as SFX

NEW_SOUNDS = Path("D:/clippingsystem/hyperframes-clipping/smj-shorts/assets/sfx_2026")

# recette -> (fichier de assets/sfx_2026 sans .wav, passe-haut Hz, passe-bas Hz, durée gardée en s ou None)
SUB_HIT = ("sub_a_201526", 30, 220, .7)                                  # remplace boom_low (Kenney Sci-Fi)
END_TINK = ("end_ping_638851", 300, 9000, None)                         # remplace tink_glass (Kenney Impact) : un ping de téléphone, extrait et remonté
EVENT_CHANGES = {"word_plate": ("stamp_short_362624", 80, 9000),        # remplace hit_plate : un tampon
                 "word_soft": ("hole_puncher_460352", 80, 9000),        # remplace hit_soft : accent bref
                 "tick_select": ("ping_supershort_495650", 300, 10000)}  # remplace ui_select_a : le tic de signature du clip (un ping très court)

M.SOUND_FOLDERS = (NEW_SOUNDS,) + tuple(M.SOUND_FOLDERS)
SFX.RECIPES["sub_hit"] = SUB_HIT
SFX.RECIPES["end_tink"] = END_TINK
M.EVENT_RECIPES = tuple((name, *EVENT_CHANGES[name]) if name in EVENT_CHANGES else (name, base, low, high)
                        for name, base, low, high in M.EVENT_RECIPES)

runpy.run_module("signal_smj_v7", run_name="__main__", alter_sys=True)
