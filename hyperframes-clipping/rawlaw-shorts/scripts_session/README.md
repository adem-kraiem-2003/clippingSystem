# Scripts de session (campagne 4, 5-8 nov. 2026)

Copie des scripts qui n'existaient que dans le dossier temporaire de la session (scratchpad). Rien ici n'est lancé par la chaîne de rendu : ce sont des **générateurs de cartes**, des **contrôles** et des **outils de relecture**. Ils écrivent en dur les chemins de `D:/clippingsystem/hyperframes-clipping/rawlaw-shorts` ; ils se lancent depuis `rawlaw-shorts/` avec `python -X utf8`.
Le scratchpad passé en argument (`$S` ci-dessous) est n'importe quel dossier temporaire où écrire les images.

## `utiles/` : à réutiliser

| Script | Rôle | Lancer |
|---|---|---|
| `make_variete_lot2.py` | **Source de vérité des 12 cartes anti-formule** (dictionnaire `SPECS` : ouverture, accent, transition, style de chaque ligne). Repart de `cartes/<id>.yaml.v3_avant_variete`, sauvegarde si besoin le master en `_v3_avant_variete`, écrit `cartes/<id>.yaml`. | `python -X utf8 make_variete_lot2.py f03` (un clip) ou sans argument (les 12) |
| `make_variete_cards.py` | Même chose pour les 3 prototypes f04, f08, f12 (sans les ajustements faits ensuite à la main : voir les cartes). | idem |
| `make_hybrid_cards.py`, `make_lot2.py` à `make_lot5.py`, `make_cards.py` | Historique : cartes du style mixte (a14m, puis lots 2 à 5), avant la grammaire anti-formule. | à ne relancer que pour retrouver l'ancien style |
| `make_prompts.py` | Prompts d'images par clip (jamais utilisés, aucun modèle d'image disponible). | |
| `qc_final.py` | Contrôle technique final des 15 masters : format, décodage, noirs, figés, LUFS, plans < 0,3 s, silences, sons, filigrane, étiquettes. Écrit un JSON (`qc_final_2026-11-08.json` est le résultat du 8 nov.). | `python -X utf8 qc_final.py <dossier_temp>/qc.json` |
| `final_check.py` | Vérification du lot : durée, LUFS, crête, silence max, son de fin, rythme, attribution, nom de l'hôte. `final_check3.py` : variante pour trois clips. | `python -X utf8 final_check.py` |
| `verify_fix.py` | Compare un master corrigé à son archive `_v4_avant_correction` : durée, volume, corrélation audio, plans courts, images du passage. | `python -X utf8 verify_fix.py <dossier_temp>` |
| `contact_sheet.py` | Planche des 15 ouvertures (`review/ouvertures_lot.jpg`). | `python -X utf8 contact_sheet.py <dossier_temp>` |
| `dense.py` | Planche dense d'un master : une image toutes les 0,5 s (`review/<id>_dense.jpg`). | `python -X utf8 dense.py f09 .5 150 12` |
| `block_sheet.py`, `big_frames.py` | Une image au milieu de chaque bloc ; images agrandies. | |
| `show_card.py` | Vue compacte d'une carte (une ligne par phrase). | `python -X utf8 show_card.py f09 f10` |
| `read_montage.py`, `dump_words.py`, `span.py` | Texte monté avec les coupes ; mots minutés ; plage d'un bloc. | |
| `ref_sheet.py`, `ref1_panel.py` | Planches de contact d'une vidéo de référence (0,2-0,3 s). | `python -X utf8 ref_sheet.py <dossier> 0.3 8` |
| `make_essai_*.py` | Pages d'essai : lecteur Lottie, scènes Noto, traitements variés. | |

## `historique/` : à garder, pas à relancer

- `patch_*.py` : les corrections appliquées une à une aux outils pendant la campagne (rythme, trous noirs, cadrage, son, publications). Le résultat est dans `tools/` ; ces fichiers servent à comprendre pourquoi un réglage existe.
- `*.before_*.py`, `*.bak.py` : états des outils avant chaque lot de modifications (retour en arrière possible).
- `drawings_add*.py` : ajouts de scènes dessinées. `update_skill.py` : mise à jour antérieure de `choisir-motion`.
