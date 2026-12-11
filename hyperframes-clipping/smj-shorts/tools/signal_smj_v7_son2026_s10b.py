"""Passe son 2026 du clip 10, version 2 (13 nov. 2026) : comme signal_smj_v7_son2026_s10.py, mais les ticks ne sont plus un seul ping répété.

Raison : la v1 (8,5/10) répétait environ huit fois le même ping très court. Ici chaque famille a son son :
- tic (apparition d'un texte)        : ping très court (MATRIXXX_), inchangé
- detail (billets, boutons, détails) : déclencheur d'appareil photo (ToxicFilmzSRsounds), perforatrice (Tycoh) et ping en rotation
- mot (accents)                      : grave (waveplaySFX), tampon (kermite607), perforatrice
- end (note de fin)                  : ping de téléphone extrait et remonté (TimmyManfg)
Aucun module existant n'est modifié ; sons de assets/sfx_2026/ (CC0, voir LICENSES.md).

Usage : python -X utf8 tools/signal_smj_v7_son2026_s10b.py <carte> page
"""
import runpy
from pathlib import Path

import montage_rl as M
import sfx_lhm as SFX

NEW_SOUNDS = Path("D:/clippingsystem/hyperframes-clipping/smj-shorts/assets/sfx_2026")

SUB_HIT = ("sub_a_201526", 30, 220, .7)
END_TINK = ("end_ping_638851", 300, 9000, None)
EVENT_CHANGES = {"word_plate": ("stamp_short_362624", 80, 9000),
                 "word_soft": ("hole_puncher_460352", 80, 9000),
                 "tick_select": ("ping_supershort_495650", 300, 10000),
                 "tick_a": ("shutter_fast_391518", 200, 12000),
                 "tick_b": ("hole_puncher_460352", 120, 10000)}

M.SOUND_FOLDERS = (NEW_SOUNDS,) + tuple(M.SOUND_FOLDERS)
SFX.RECIPES["sub_hit"] = SUB_HIT
SFX.RECIPES["end_tink"] = END_TINK
M.EVENT_RECIPES = tuple((name, *EVENT_CHANGES[name]) if name in EVENT_CHANGES else (name, base, low, high)
                        for name, base, low, high in M.EVENT_RECIPES)

runpy.run_module("signal_smj_v7", run_name="__main__", alter_sys=True)
