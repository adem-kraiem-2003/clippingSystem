"""Passe son 2026 (13 nov. 2026) : même montage, mêmes événements, trois recettes de son changées.

Aucun module existant n'est modifié : ce script règle les recettes (sons de assets/sfx_2026/, Openverse / Freesound CC0, voir
LICENSES.md) puis lance l'étape `page` de signal_smj_v7.py telle quelle.
Raison : les « tambours » du clip 9 (note 9/10) venaient de packs Kenney pour jeux vidéo ; l'utilisateur les trouve datés.

Usage : python -X utf8 tools/signal_smj_v7_son2026.py <carte> page
"""
import runpy
from pathlib import Path

import montage_rl as M
import sfx_lhm as SFX

NEW_SOUNDS = Path("D:/clippingsystem/hyperframes-clipping/smj-shorts/assets/sfx_2026")

# recette -> (fichier de assets/sfx_2026 sans .wav, passe-haut Hz, passe-bas Hz, durée gardée en s ou None)
SUB_HIT = ("sub_a_201526", 30, 220, .7)                        # remplace boom_low (Kenney Sci-Fi) ; même bande, même durée
EVENT_CHANGES = {"word_plate": ("stamp_short_362624", 80, 9000),     # remplace hit_plate (Kenney Impact) : un tampon, univers « Dossier »
                 "word_soft": ("hole_puncher_460352", 80, 9000)}     # remplace hit_soft : accent bref, plus léger

M.SOUND_FOLDERS = (NEW_SOUNDS,) + tuple(M.SOUND_FOLDERS)       # nos fichiers d'abord, les anciens restent trouvables
SFX.RECIPES["sub_hit"] = SUB_HIT
M.EVENT_RECIPES = tuple((name, *EVENT_CHANGES[name]) if name in EVENT_CHANGES else (name, base, low, high)
                        for name, base, low, high in M.EVENT_RECIPES)

runpy.run_module("signal_smj_v7", run_name="__main__", alter_sys=True)
