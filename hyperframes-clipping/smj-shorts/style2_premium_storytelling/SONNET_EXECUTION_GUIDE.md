# Guide d'exécution pour Sonnet : Style 2 « Le Dossier »

Phase 6. **Rien de ce guide ne s'exécute avant l'approbation écrite de l'utilisateur.** Il dit quoi construire, dans quel ordre, avec quels fichiers, et comment savoir que c'est juste. Les choix artistiques sont déjà faits dans les fiches : ne pas en inventer.

## 1. Les règles qui ne se discutent pas

1. **Ne jamais toucher** aux finals existants (`finals/*`), aux cartes v6, v7, v8, aux clips `clips/sNN*`, aux modules existants (`style_rl.py`, `signal_smj_v7.py`, `v7_kit.py`, `v8_fx.py`…), ni à la version conservée `versions/v7_2026-11-12/`. Tout le Style 2 vit dans des **fichiers neufs** : cartes `cartes/sNN_s2.yaml`, clips `sNNs2`, modules `tools/s2_*.py`, script `tools/render_smj_s2.sh`.
2. **Le montage reste identique** à celui de la carte de départ (`source`, `retirer`, `ouverture`, `tenir`, `queue`) : mêmes mots, mêmes instants. Après l'étape `base`, comparer les mots et la durée de `clips/sNNs2/state.json` à ceux de la carte de départ. Les blocs peuvent changer si une ligne change de `cadre`, jamais les mots.
3. **Rien de généré par IA**, aucun logo, aucun texte affiché qui ne soit dit, aucun chiffre ajouté, aucune fausse page qui pourrait passer pour vraie.
4. **Aucun téléchargement sans l'accord de l'utilisateur**, image par image (nom, source, licence, taille). Les fichiers téléchargés vont dans un dossier neuf et vide, ne sont jamais exécutés, et sont inscrits au registre (§5).
5. **Aucune installation** de dépendance. Ce qui manque se fait avec ce qui existe (HTML/CSS, ffmpeg, Python déjà présent), ou se signale.
6. Un effet démarre **sur son mot** (au plus 40 ms avant), d'après l'alignement forcé (`scripts_session/mots_montes.py`, `temps_montes.py`), jamais d'après Whisper.
7. Une commande Bash de plus de 8 Ko est tronquée : écrire les gros fichiers avec l'outil d'écriture, en morceaux de moins de 5 Ko si besoin.
8. **La bibliothèque d'abord** : avant de construire une pièce, reprendre l'animation qui la porte déjà dans la bibliothèque des 16 (`clipping-system/config/motions.yaml`, gabarits `clipping-system/src/clipper/motions/*.html`, fonctions de `hyperframes-clipping/juvon-shorts/tools/pro.py`). On **copie** la fonction dans un module `tools/s2_*.py` et on l'adapte (palette, mots dits seulement, aucune marque). On ne modifie jamais l'original. Tableau des reprises : `REFERENCE_ANALYSIS.md` §5.

## 2. À lire avant de commencer (dans cet ordre)

1. `style2_premium_storytelling/CREATIVE_DIRECTION_STYLE_2.md` (les mondes, les douze pièces, les huit transitions, les seuils).
2. La fiche du clip dans `PRODUCTION_SHEETS/`.
3. `plans_v7_redesign/PRODUCTION_V7.md` (commandes du pipeline, sections v7 et v8).
4. Mémoire `hyperframes_page_gotchas.md` : le moteur ne rejoue pas les animations CSS du **SVG** (tout en HTML) ; pas de `var()` dans les `@keyframes` ; `clip-path` sur un conteneur ; un changement de carte peut changer le montage.
5. `tools/v8_fx.py` et `tools/v7_kit.py` : les briques existantes (`Stage`, `stamp`, `redact`, `counter`, `typed`, `arrow`, `slam`, `drop`, `word_cell`, `serif_cell`, `rule_cell`, `circle_grow`, `panel_cell`, `dot_layer`, `Timeline`).

## 3. Ce qu'il faut construire (tickets), avec le test qui prouve que c'est juste

Construire dans cet ordre ; chaque ticket se teste sur une page d'essai avant d'entrer dans un clip.

| Ticket | Quoi | Où | Spécification | Test d'acceptation |
|---|---|---|---|---|
| **T0** | Branchement du Style 2 | `tools/signal_smj_s2.py` (copie de `signal_smj_v7.py`) qui importe `s2_stories` ; `tools/render_smj_s2.sh` (copie de `render_smj_v7.sh` qui appelle `signal_smj_s2.py`) | aucune modification des fichiers v7 | `bash tools/render_smj_s2.sh s03_s2 snap 1` produit une image identique à la v7 tant qu'aucune histoire n'est branchée |
| **T1** | Calque vidéo B-roll | `tools/s2_media.py` : `broll_layer(...)`, **copié de `pro.broll` / `pro.broll_file`** (Juvon : `<video class="clip">` dans un conteneur `.kb .zoom` qui fait la poussée) | recadré en 9:16 (`object-fit: cover` + `object-position`), étalonnage `filter: saturate(.85) brightness(1.03)`, son coupé ; option demi-bande (`broll_top_half`) | image fixe à 0 %, 50 %, 100 % de l'insert : bon cadre, bonne image de la source, aucun logo |
| **T2** | Image d'archive en poussée lente | `s2_media.py` : `still_layer(...)`, même conteneur `.kb .zoom` que T1 | `<img>` dans le conteneur, poussée de 4 à 6 %, étiquette en bas à gauche (Bahnschrift + Consolas) | trois images fixes, la poussée est régulière |
| **T3** | AJ détouré dans le Dossier | `s2_media.py` : `cutout_layer(...)`, **copié de `pro.cutout_tag` + `pro.green_bg_tag`** (animation `green_screen`) ; détourage par `matte_rl.py` comme pour `derriere`, fenêtres ouvertes pour les lignes `monde: dossier` | vidéo détourée à l'échelle 0,55, ancrée en bas à droite (x 560-1080, y 1150-1920), devant la page | l'image fixe montre AJ en entier, bords propres, aucune image de fond qui déborde |
| **T4** | Kit Dossier | `tools/s2_dossier.py` | P1 page (feuille, ombre, barres grises, onglets), P2 surligneur (marches de 70 ms), P11 image figée (capture du fond à l'instant donné, désaturée, feutre rouge irrégulier), glissement et sortie de feuille ; réutiliser `stamp`, `redact`, `counter`, `typed` de `v8_fx.py` | page d'essai : chaque pièce à 3 instants, aucun texte qui déborde |
| **T5** | Kit Transitions | `tools/s2_transitions.py` | glissement de feuille, retour par la feuille qui sort, plongée dans l'écran (zoom ×1,8 + flou 6 px), zoom arrière, coup de fouet (flou directionnel par `filter: blur` sur un conteneur décalé en `translate`), fuite de lumière 2 images ; `circle_grow` existant pour l'iris. **Tout en HTML** (pas de SVG animé) | chaque transition rendue seule sur deux fonds tests ; durée exacte à l'image près |
| **T6** | Kit Écran (P9) | `tools/s2_ecran.py`, **à partir de `pro.phone` + `pro.ui_card`** (animations `phone_mockup` et `ui_world`) ; plongée et zoom arrière à partir de `zoom_through` et `pull_back_reveal` | spécification complète dans `S02_LIKE_STYLE2.md` (« La pièce P9 ») : retirer heure, barre d'état et îlot ; carte de publication, cœur, toucher, fil, grille de pubs, incrustation ronde d'AJ, fissure | page d'essai : téléphone à l'échelle 0,62 et 1,7, fil qui défile, grille 3 × 4 |
| **T6b** | Compteur à barres et trait de feutre | `tools/s2_dossier.py`, **à partir de `pro.chart` / `pro.digits`** (`chart_grow`) et de `pro.doodle` / `doodle_line` / `doodle_circle` (`doodle_boil`) | recolorés (encre, gris, rouge signal), valeurs et libellés dits ; tremblement du feutre porté par le conteneur HTML (le `<svg>` n'est pas rejoué image par image) | images fixes : barres et chiffres justes ; trait au bon endroit à 3 instants |
| **T7** | Carte et épingle (P7) | `tools/s2_dossier.py` | carte du domaine public affichée comme `<img>` (SVG statique accepté en image), zoom par images clés CSS sur le conteneur, épingle HTML | la position de LA est vérifiée sur une image fixe avant le rendu |
| **T8** | Sons par famille | `s2_stories.py` : rôles de son supplémentaires sur le modèle de `v7_roles()` | une famille par pièce (fichiers listés dans chaque fiche), un son par apparition, jamais deux en moins de 250 ms, ≥ 9 dB sous la voix | le rapport de sons (`plan_sounds`) liste chaque son, son gain et sa marge |
| **T9** | Contrôles Style 2 | `scripts_session/controle_style2.py` | lit la carte et la page : part du visage plein, part sans AJ, durée de chaque insert sans AJ (≤ 3,5 s), types de transitions (≤ 4), éléments rouges simultanés (≤ 1), textes de plus de 6 mots, effets avant leur mot | sort un JSON et échoue si un seuil est dépassé |
| **T10** | Registre des images | `assets/style2/REGISTRE.md` | une ligne par fichier (§5) | complet avant tout rendu |

## 4. Procédure pour un clip (exemple : clip 3, le pilote)

```bash
cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
```

1. **Carte** : copier `cartes/s03_v7.yaml` en `cartes/s03_s2.yaml` ; changer `clip: s03s2` et `histoire: dossier_s03` ; ajouter aux lignes concernées `monde: dossier` (fenêtres de détourage) ; ne toucher ni `source`, ni `retirer`, ni `ouverture`, ni `tenir`.
2. **Montage** : `python -X utf8 scripts_session/mots_montes.py s03_s2`, puis comparer mots et durée avec `s03_v7` (identiques, sinon arrêter et signaler).
3. **Base** : `python -X utf8 tools/style_rl.py s03_s2 base` (3 à 5 min), puis le détourage : `PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py s03s2`.
4. **Images** : demander l'accord pour A1, A2, A3 (nom, source, licence, taille) ; les ranger dans `assets/style2/s03/` ; remplir le registre ; sinon, appliquer le repli de la fiche.
5. **Histoire** : écrire `dossier_s03` dans `tools/s2_stories.py`, séquence par séquence, en recopiant les instants de la fiche (chaque instant est retrouvé par son mot avec `W(rows, mot, n, ligne_debut, ligne_fin)`).
6. **Images fixes d'abord** : `bash tools/render_smj_s2.sh s03_s2 snap <2 ou 3 instants par séquence>` ; regarder la planche ; corriger ; recommencer jusqu'à ce que chaque séquence ressemble à sa fiche.
7. **Rendu** : `bash tools/render_smj_s2.sh s03_s2 page` (3 à 4 min).
8. **Contrôles** : `controles_master.py s03s2`, `verifier_transcription.py s03_s2`, `controle_style2.py s03s2`, rythme (dans le journal de rendu), puis `QUALITY_CONTROL_GUIDE.md` en entier.
9. **Livraison** : aperçu + planche + comparaison avec la v7 (`comparer_clip_v7.py s03v7 s03s2 "…"`) envoyés à l'utilisateur, avec la liste des écarts à la fiche et la liste d'écoute. **Ne jamais annoncer une note** : la note est celle de l'utilisateur.

## 5. Images et sons : protocole

- **Demande d'accord** (un message) : pour chaque fichier, le code de la fiche, l'adresse, la licence telle que lue sur la page, la taille, et ce qu'on voit (personnes, logos, textes).
- **Rangement** : `assets/style2/<clip>/<code>_<description>.<ext>`, dossier neuf et vide.
- **Registre** (`assets/style2/REGISTRE.md`) : code, fichier, adresse source, licence, date, auteur, ce qu'on voit, logos (aucun / recadré / flouté), personnes (adultes / aucune), passage utilisé (début-fin), clip.
- **Refus automatique** : logo ou marque lisible, écran d'appli lisible, enfant identifiable en détresse, filigrane, licence non commerciale ou incertaine, image générée ou retouchée par IA.
- **Sons** : seulement ceux des dossiers existants (`clipping-system/assets/sfx`, `lhm-shorts/assets/sfx_web`), jamais les fichiers « faah ». Un son manquant (papier, feutre, tampon dédié) se signale ; on utilise le remplaçant indiqué dans la fiche.

## 6. Quand la fiche ne suffit pas

1. Une image manque ou est refusée : appliquer le **repli** de la fiche, le noter dans le compte rendu.
2. Un instant ne tombe pas (mot mal aligné) : vérifier avec `temps_montes.py --tout`, jamais deviner ; signaler.
3. Une pièce ne rentre pas (texte trop long, chevauchement du visage) : réduire la taille du texte jusqu'à 44 px minimum, puis déplacer ; si ça ne suffit pas, signaler sans inventer d'autre solution artistique.
4. Un seuil de contrôle échoue : corriger dans les limites de la fiche (durée d'un insert, rouge en trop) ; sinon, signaler.
5. Toute autre question artistique : **demander**.

## 7. Compte rendu attendu après chaque clip

Ce qui a été fait (fichiers créés), les écarts à la fiche et pourquoi, les mesures (contrôles), les images utilisées (registre), la liste d'écoute (ce que Whisper signale, les sons), ce qui reste à décider. Court, factuel, sans auto-évaluation.
