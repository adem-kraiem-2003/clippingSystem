# Journal de production v7 (clips 2 à 10)

Journal tenu au fur et à mesure (12 nov. 2026, après « contunier tout »). **À lire en premier pour reprendre.** Règles : fichiers neufs seulement (cartes `cartes/sNN_v7.yaml`, identifiant de clip `sNNv7`), originaux intacts, rien de publié ni de téléchargé, `finals/sNN_master.mp4` (v6) jamais touchés.

## Comment reconstruire un clip

```bash
cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
python -X utf8 tools/style_rl.py sNN_v7 base                                   # montage, cadrage, voix (≈ 3 à 5 min)
PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py sNNv7   # seulement si un mot d'affiche derrière la tête
bash tools/render_smj_v7.sh sNN_v7 snap 1.5,3.0,...                            # images fixes avant tout rendu (≈ 35 s)
bash tools/render_smj_v7.sh sNN_v7 page                                        # page + rendu + master + aperçu + contrôle de rythme (≈ 3,5 min)
python -X utf8 scripts_session/controles_master.py sNNv7                       # format, sonie, images noires
python -X utf8 scripts_session/verifier_transcription.py sNN_v7                # sous-titres contre l'audio final (Whisper)
python -X utf8 scripts_session/comparer_clip_v7.py sNN sNNv7 "0.1,2,..."       # v6 en haut, v7 en bas
```

## Code (tous neufs)

| Fichier | Rôle |
|---|---|
| `tools/v7_kit.py` | boîte à outils : `Timeline` (vraie courbe de Bézier), le point (`dot_layer`), mots (`word_cell`, `serif_cell`, `letter_cell`, `static_cell`), filets, graduations, cadran (`dial_cell`), fenêtre (`panel_cell`), cercle qui grossit |
| `tools/v7_stories.py` | une histoire par clip (`like_v7`, `documents_v7`, `cadrans_v7`, …), choisie par la clé `histoire` de la carte ; `v7_roles` (un seul tic de signature) |
| `tools/signal_smj_v7.py` | copie de la page du moteur ; appelle l'histoire ; mot d'affiche avec `sortie: ligne` (sort avec la fenêtre de détourage) |
| `tools/render_smj_v7.sh` | copie du script de rendu |

**Pièges connus** : voir `hyperframes_page_gotchas.md` en mémoire (le moteur de rejeu HyperFrames **ne rejoue pas le SVG** ; un changement de carte peut changer le montage : toujours comparer `state.json` à celui de la v6).

## État

| Clip | Carte | Montage = v6 ? | Rendu | Contrôles | Remarque |
|---|---|---|---|---|---|
| 1 | publié en v6 | — | — | — | non refait |
| 2 | `s02_v7` | oui | `finals/s02_v7_prototype.mp4` | ok (voir RAPPORT_v4) | prototype |
| 3 | `s03_v7` | oui, sauf 22,1–23,5 s (plan moyen imposé pour la fenêtre) | `finals/s03v7_master.mp4` | rythme ok (93,5/min), −14,4 LUFS, Whisper 0,984 (« you're » entendu « you » à 0,0 et 24,4 s) | une planche (2,9 s, 91,2 % de visage contre 64 %) |
| 4 | `s04_v7` | oui | `finals/s04v7_master.mp4` | rythme ok (91,8/min), −14,7 LUFS, Whisper 0,996 (un « or » à 14,4 s) | quatre cadrans (D12), envoyé |
| 5 | `s05_v7` | sans v6 | `finals/s05v7_master.mp4` | rythme ok (13 grands changements), −14,3 LUFS, Whisper : fillers « like » + « gonna » à écouter | lignes 1 et 2 coupées en deux pour tenir les 4 s ; envoyé |
| 6 | `s06_v7` | sans v6 | `finals/s06v7_master.mp4` | rythme ok (87,5/min), −14,5 LUFS, Whisper 0,976 (un « cause » à 25,1 s au raccord : à écouter) | frise d'âges, DIFFERENT → DELAY, « we didn't know » ; envoyé |
| 7 | `s07_v7` | sans v6 | `finals/s07v7_master.mp4` | rythme ok (88,5/min), −14,4 LUFS, Whisper 0,992 | fenêtre du mécanisme, règle d'âge ; envoyé |
| 8 | `s08_v7` | sans v6 | `finals/s08v7_master.mp4` | rythme ok (109/min), −14,5 LUFS, Whisper : deux « and » non entendus (1,9 s, 11,9 s) | LOST derrière la tête, barres 6 → 3 + 3 ; durée 23,65 s ; envoyé |
| 9 | `s09_v7` | sans v6 | `finals/s09v7_master.mp4` | rythme ok (103/min), −14,6 LUFS, Whisper : graphies seulement | point seul à l'image 0, chaîne de trois mots ; durée 21,55 s ; envoyé |
| 10 | `s10_v7` | sans v6 | `finals/s10v7_master.mp4` | rythme ok (110,9/min), −14,4 LUFS, Whisper 0,986 | IT fixe + verbes qui défilent, THE MOST ADDICTIVE ; durée 24,35 s ; envoyé |

## Ce que j'ai appris en construisant 5 à 10 (12 nov. 2026)

- **Les phrases d'une carte doivent être les mots réellement montés** : `scripts_session/mots_montes.py <carte>` les imprime, `temps_montes.py` montre les lignes (un mot orphelin = ligne en trop qui décale les indices).
- **Un retirer qui coupe un mot en deux laisse un morceau audible** : finir le retirer sur la limite du mot (ex. clip 7, « there's » gardé en fermant à 469,72 s).
- **Contrôle de rythme** : « grands changements » = changement de cadre entre blocs (`layout`) + `changes` de l'histoire ; plus de 4 s sans l'un ni l'autre échoue. Couper une ligne de 5 s en deux lignes de cadres différents règle presque tout. Ajouter un `changes` seulement pour un vrai changement d'écran (mot qui arrive, fenêtre, point qui voyage).
- Les histoires 6 à 10 sont dans `tools/v7_stories2.py` (enregistrées par `v7_stories.py`) ; `scripts_session/planche_v7.py <clip> "t1,t2,…"` fait la planche de contrôle ; `file_bases3.sh` / `file_rendus.sh` sont les files d'attente.

## v8 « un effet par mot » : prototypes (12 nov. 2026, après « Start working and keep a version »)

- **Version v7 conservée** : `versions/v7_2026-11-12/` (masters, aperçus, cartes, code v7, journaux ; `LISEZMOI.md`). La v8 s'ajoute à côté.
- **Code neuf** : `tools/v8_fx.py` (compteur, tampon, éclair, secousse, tombée, machine à écrire, flèche, censure, barre qui s'écrase, lettres qui s'écartent, barres, impulsion d'anneau), `tools/v8_stories.py` (clip 8, rythme B), `tools/v8_stories_a.py` (clip 7, rythme A amélioré) ; enregistrés en bas de `v7_stories.py`. Même page (`signal_smj_v7.py`) et même rendu (`render_smj_v7.sh`).
- **Cartes** : `cartes/s07_v8.yaml` (identique à la v7, histoire `produit_v8`), `cartes/s08_v8.yaml` (lignes plus courtes, cadres qui alternent, LOST posé à son mot : `affiche: {depuis: lost, sortie: ligne}`).
- **Clips** : `clips/s07v8` (copie de la base v7), `clips/s08v8` (base refaite + détourage).
- **Résultats** : clip 8 v8 : 195 événements/min (v7 : 109), 31 grands changements, −14,5 LUFS, Whisper : graphies seulement ; clip 7 v8 : 126/min (v7 : 88,5), 29 grands changements, −14,4 LUFS, Whisper 0,980.
- Pour refaire un clip v8 : mêmes commandes qu'en v7 avec `sNN_v8` (`bash tools/render_smj_v7.sh s08_v8 snap t1,t2,…` puis `page`). Un effet = une fonction de `v8_fx.py` ; chaque temps vient d'un mot (`W(rows, mot, n, ligne_debut, ligne_fin)`).
- Piège rencontré : un script shell de plus de 8 Ko est tronqué ; écrire les gros modules avec l'outil d'écriture de fichier.
