# Playbook Raw Law Media (campagne 4, John Morgan) : guide de reprise

Écrit le 8 nov. 2026 pour qu'une nouvelle session reprenne sans rien perdre. Lire dans cet ordre : §0 (où on en est), §1 (où sont les fichiers), §9 (reprendre), puis le reste selon le besoin.
Le brief du projet (`BRIEF_RAWLAW.md`) et la dernière décision de l'utilisateur priment sur ce guide.
Skill globale équivalente : `~/.claude/skills/rawlaw-campagne-4/` (elle renvoie ici et contient l'historique des décisions depuis le début).

## 0. Où on en est (8 nov. 2026)

**15 masters** dans `finals/<id>_master.mp4` : a14m, f01, f02, f03, f04, f06, f07, f08, f09, f10, f11, f12, f13, f15, f16 (la fiche 05 est abandonnée, il n'y a pas de 14).

| Statut | Clips | Ce qui reste |
|---|---|---|
| APPROVED (13) | a14m f01 f03 f04 f06 f07 f09 f10 f11 f12 f13 f15 f16 | f06, f07, f12 corrigés le 8 nov. (images parasites) |
| MINOR FIX | f02 | l'utilisateur écoute 1,2-6,2 s : l'hôte dit « taking a bunch **and like** things are numbers rather than… », le montage ne retire que « and like » |
| BLOCKED | f08 | l'utilisateur écoute 9,6-14,8 s : « $100 » affiché trois fois (10,83 / 13,13 / 13,99 s), à confirmer ; harmoniser aussi « drive-thru » / « drive-through » |

**Décisions qui reviennent à l'utilisateur, toujours ouvertes :**
1. Gros mots affichés à l'écran dans 8 clips (a14m 30,13 s · f02 7,99 · f03 27,47 · f04 7,22 / 11,40 / 15,22 · f07 11,95 · f08 23,21 · f12 13,05 / 31,69 · f15 8,29). f04 « FUCKED » en très grand est le plus exposé.
2. Noms COACH K / GRANT / CHRISTIAN dans les bulles de f06.
3. Ligne d'attribution CC BY 4.0 (animations Noto) dans la description de f04, f06, f08, f09, f10, f11, f15.
4. Miniatures : concepts et prompts écrits, **rien généré** (attend l'accord).
5. Un seul des cinq masters a14 (a14m) est dans le lot ; confirmer.

**Rien n'est publié, rien n'est commité.** Aucune métadonnée YouTube touchée. Les anciennes versions sont toutes gardées (`finals/<id>_v1_mixte`, `_v2_avant_rapport`, `_v3_avant_variete`, `_v4_avant_correction`).

**Notes de l'utilisateur sur le lot :** 4/10 au premier montage (rythme et vie) ; a14s 8,5/10 ; a14m = référence « master » à 8/10 ; le lot entier 8/10 mais « jolis, mais ça sent l'IA » (7 nov.), d'où la **grammaire anti-formule** du 8 nov. (§5). Les prototypes f04, f08, f12 ont été envoyés, puis l'utilisateur a dit « Continue » et le lot entier a suivi. Il n'a pas encore noté cette version.

## 1. Où sont les fichiers

Racine du projet : `D:\clippingsystem\hyperframes-clipping\rawlaw-shorts\`. Tout le travail a été déplacé de `D:\hyperframes-clipping` vers `D:\clippingsystem\hyperframes-clipping` le 7 nov. : les anciens chemins des skills Juvon et LHM se lisent sous cette nouvelle racine.

| Quoi | Où |
|---|---|
| Brief, fiches, publication d'origine | `BRIEF_RAWLAW.md`, `FICHES_RAWLAW.md` (16 fiches), `PUBLICATION_RAWLAW.md` (textes du 7 nov., remplacés par `docs/campaign_4/final_verification`), `AUDIT_V2.md`, `AVIS_RAPPORT_CAMPAGNE_4.md`, `CLIP_PLAN_RAWLAW.md` (archivé) |
| Cartes mot à mot | `cartes/<id>.yaml` + vue lisible `cartes/<id>.md` ; sauvegardes `.v1_ancien_style`, `.avant_noto`, `.v3_avant_variete`, `.v4_avant_correction` |
| Un clip | `clips/<id>/` : `index.html` (généré, ne jamais éditer à la main), `state.json`, `faces.json`, `windows.json`, `events.json`, `assets/` (vidéo de base, détourages `person_N.webm`, sons, images, polices), `renders/`, `attribution.txt` (si Noto) |
| Sorties | `finals/` (masters 1080x1920, 24 i/s, −14 LUFS), `preview/` (720p), `review/` (planches, `shots.json`, `sfx/<id>.txt`, `ecoute/`, `ouvertures_lot.jpg`) |
| Source | `source/words_aligned.json` (alignement forcé), `source/audio_full.wav`, `source/proxy.mp4` |
| **Vidéo maître 4K** | `C:\Users\Gigabyte\Downloads\0ba4165e-4a72-4bbf-9e8d-d59f51afbd37\John-Morgan_Raw-Law-Media_Full-Podcast_4K_Master.mp4` (3840x2160, 23,976 i/s, 61 min 14, 9,35 Go). Le chemin est écrit dans `tools/build_rl.py` (`MASTER`) : s'il est déplacé, le changer là. |
| Outils du clip | `tools/` (table du §3) ; scripts de session `scripts_session/` (voir son README) |
| Animations ouvertes | `assets/ouvert/` : `noto/*.json` (16 émojis animés Google, CC BY 4.0), `lottie/lottie_svg.min.js` (lottie-web 5.12.2, MIT), `REGISTRE.md` (provenance, licences, empreintes) |
| Références de style | `D:\clippingsystem\hyperframes-clipping\motion-library\` : `CATALOGUE_REFERENCES.md` (R01-R37), `STYLE_REF1.md` à `STYLE_REF5.md`, `STYLE_MIXTE.md`, `evidence/refs/<nn>_*/` |
| Rapports | `D:\clippingsystem\docs\campaign_4\` : `PLAN_ANTI_FORMULE_2026-11-08.md`, `final_verification/` (8 rapports + README). `D:\clippingsystem\docs\CAMPAIGN_4_ANALYSIS_REPORT.md` : avis d'un autre LLM, à lire comme avis seulement. |
| Moteur | HyperFrames **0.8.141** figé (`D:\tools\hyperframes-0.8.141\`) ; détourage dans le venv `D:\clippingsystem\clipping-system\.venv` ; visages : `D:\tools\models\face_detection_yunet_2023mar.onnx` |
| Outils LHM réutilisés sans modification | `D:\clippingsystem\hyperframes-clipping\lhm-shorts\tools\` : `camera_lhm.py` (gelé), `master.py` (−14 LUFS), `sfx_lhm.py`, `shorts.py` ; sons : `lhm-shorts/assets/sfx_web`, `lhm-shorts/assets/sfx`, `clipping-system/assets/sfx` |
| Skills | `C:\Users\Gigabyte\.claude\skills\` : `rawlaw-campagne-4` (nouvelle), `clipping-playbook`, `choisir-motion` ; anciennes versions : `C:\Users\Gigabyte\.claude\skills-backups\2026-11-08\` |
| Mémoire | `C:\Users\Gigabyte\.claude\projects\C--Users-Gigabyte-Desktop-amezwear\memory\` : liée au dossier de projet, une session ouverte ailleurs ne la voit pas, d'où les skills globales |

## 2. Règles

### 2.1 Brief (résumé ; texte complet dans `BRIEF_RAWLAW.md`)
- Vertical 9:16, 1080x1920, **20 à 90 s**, histoire complète, fin non coupée ; sous-titres exacts ; vrai plan du podcast.
- **Filigrane tout le clip** : logo original + `@rawlawmedia`, à gauche, au moins 90 px du bord et 300 px sous le haut, loin des visages, des sous-titres et des boutons.
- **John Morgan identifié à l'écran** ; l'interlocuteur seulement « Raw Law Media podcast host » ; **jamais son nom** (vidéo, légende, titre, tags) ; l'hôte apparaît dans chaque clip ; aucune réaction fabriquée.
- Légende de base : « John Morgan on [sujet réel]. From the Raw Law Media podcast. @rawlawmedia » + promotion payante (`#ad Paid promotion.` et case « Includes paid promotion » de YouTube Studio).
- Interdits : citation inventée, voix clonée, titre trompeur, conditionnel changé en fait, contexte retiré ; présenter comme actuel l'événement Grow or Die, les dépenses, les embauches (interview de mai 2026) ; se faire passer pour John Morgan ou Raw Law ; vues achetées ; changer seulement une couleur ne fait pas une nouvelle version.
- Une URL ne se soumet qu'une fois ; l'utilisateur publie et soumet lui-même.

### 2.2 Règles permanentes de l'utilisateur
- Texte affiché = mots réellement dits. Aucun chiffre non confirmé à l'écoute dans un titre ou une légende.
- **Aucun téléchargement sans accord** (nom, source, taille), sauf les animations open source (autorisées le 7 nov. : « si c'est open source sur internet, utilise-le tel quel » ; chercher d'abord l'existant avant de dessiner).
- **Rien n'est publié ni commité** sans demande. Pas de `git add -A`. Pas d'approbation à sa place.
- Prototype sur un clip, comparaison, **note de l'utilisateur**, puis déploiement ; au début, trois clips à la fois. **Jamais de 9/10 parce que les contrôles passent.**
- « Jamais ennuyeux » (carte mot à mot, règle anti-ennui, `check_pacing_rl`), mais « rien » est un vrai choix quand la séquence est claire.
- Typographie des sous-titres **a14s_v1 verrouillée** : Segoe UI Black en minuscules, 60 px (`cap`). Le 8 nov., sur sa demande (« garder les sous-titres, changer le reste »), on a changé tout le décor typographique autour : mots chromés, serif doré, étiquette jaune.
- L'assistant n'entend pas le son : ce qui demande une oreille est marqué « écoute » et revient à l'utilisateur.
- Bibliothèque de références **cumulative** : on n'en supprime ni n'en remplace aucune ; une nouvelle référence va dans la collection et dans la réserve, et on ne la construit que si un clip la demande.
- Jamais `rm -rf` ni `reveal_path` (refusés). Ne modifier ni skills ni vidéos finales sans accord (accord donné le 8 nov. pour les 3 corrections et pour enregistrer le travail dans les skills).
- Réponses en français ; pronoms neutres pour l'utilisateur.

## 3. Chaîne de production

### 3.1 De la source au master
1. **Source** : `source/words_aligned.json` (alignement forcé avec le moteur LHM, `align_rl.py`) et `review/shots.json` (carte des plans du master 4K, `shots_rl.py`).
2. **Fiche** (`FICHES_RAWLAW.md`) → **carte YAML** `cartes/<id>.yaml` (format au §4). Le montage, les cadres, les effets et les sous-titres viennent tous de la carte ; `clips/<id>/index.html` est généré.
3. **Rendu complet** : `bash tools/render_style.sh <id>` depuis `rawlaw-shorts/`. Les étapes :
   - `style_rl.py <id> base` : montage serré (`edit_rl`), blocs et cadres (`montage_rl`, `framing_rl`), image de base recadrée depuis le 4K (`compose_rl`) → `clips/<id>/assets/video/base.mp4`, `faces.json`, `windows.json`, **`state.json`** ;
   - `matte_rl.py <id>` (venv de clipping-system) : détourage de la personne sur les passages à effet → `person_N.webm` ;
   - `style_rl.py <id> page` : composition HTML (`index.html`), `events.json`, plan des sons ;
   - HyperFrames : `renders/<id>_v1.mp4` ; puis `lhm-shorts/tools/master.py` (−14 LUFS) → `finals/<id>_master.mp4` ; aperçu 720p `preview/<id>.mp4` ; `check_pacing_rl.py`.
4. **Variantes de rendu** (un rendu complet dure 4 à 7 min, une page 2 à 3 min ; deux en parallèle passent bien) :

| Commande | Quand |
|---|---|
| `bash tools/render_style.sh <id>` | le montage, le nombre de lignes, les passages détourés ou les cadres imposés ont changé |
| `bash tools/render_style.sh <id> page` | seul le **code** a changé (CSS, scènes, outils) ; **ne relit pas la carte** |
| `bash tools/render_rows.sh <id>` | seules des **lignes** de la carte ont changé (effets, textes, scènes) ; refuse si le montage, le nombre de lignes, les passages détourés ou les cadres imposés ont changé (alors rendu complet). Vérifier dans le journal qu'il n'a pas écrit « refaire le rendu complet ». |
| `python -X utf8 tools/style_rl.py <id> check` | contrôle à blanc de la carte (chaque mot affiché doit être un mot dit) |

### 3.2 Contrôles à lancer après chaque rendu
- `tools/check_pacing_rl.py <id>` (anti-ennui : premier événement avant 1 s, pas plus de 2 s sans événement, pas plus de 4 s sans grand changement, cadres de 3 s au plus, pauses ≤ 0,2 s).
- `tools/check_variete_rl.py` (grammaire anti-formule sur le lot, §5.4).
- `scripts_session/utiles/final_check.py` (durée, LUFS, crête, silence max, son de fin, rythme, attribution, nom de l'hôte) et `qc_final.py` (format, décodage, noirs, figés, plans de moins de 0,3 s, sons, filigrane).
- Regarder le fichier : `dense.py <id> .5 150 12` (une image toutes les 0,5 s).

### 3.3 Les outils (`tools/`)
| Fichier | Rôle |
|---|---|
| `style_rl.py` | **centre du style** : étapes `base`, `page`, `rows`, `check` ; construit tous les calques (effets, textes, scènes, tampons, images figées, étiquettes, sons) |
| `build_rl.py`, `compose_rl.py`, `framing_rl.py`, `edit_rl.py`, `montage_rl.py`, `shots_rl.py`, `align_rl.py`, `carte_rl.py` | montage, cadrage au sous-pixel, caméra (paliers 1,00 / 1,07 / 1,14), blocs, carte mot à mot |
| `fx_rl.py` | style Ref 1 : pile de texte, mot derrière la tête, arc, monde papier, ruban, suivi |
| `hybrid_rl.py` | style Ref 2 : mot chromé, puces et cartes de verre, panneau strié, chemin lumineux, bulles |
| `drawings_rl.py`, `noto_rl.py`, `lottie_rl.py` | scènes dessinées par code ; scènes qui jouent les animations Noto ; lecteur Lottie |
| `variete_rl.py` | **grammaire anti-formule** : mots géants (contour, aplat, feutre, découpe, tampon, barre), affiche plein écran, image figée annotée, transitions par famille, couleurs d'accent |
| `matte_rl.py` | détourage u2net |
| `check_pacing_rl.py`, `check_variete_rl.py`, `check_zones_rl.py` | contrôles |
| `registre_ouvert.py` | régénère `assets/ouvert/REGISTRE.md` |
| `clips_rl.py`, `fiche_data_rl.py`, `candidates_rl.py`, `recheck_rl.py` | données des 16 moments, candidats, deuxième transcription lente des chiffres et noms |

### 3.4 Modifications d'outils du 8 nov. (corrections d'images parasites)
- `framing_rl.median_eyes` : un bloc de moins de ~0,22 s est mesuré en son milieu, jamais après sa fin.
- `montage_rl.absorb_slivers` : un bout d'une **autre caméra** d'au moins `MIN_OTHER_CAMERA_S` (0,06 s) reste un bloc au lieu d'être absorbé par le bloc voisin (sinon ses images recevaient le cadrage de l'autre caméra : meuble, livre, pièce vide).
- Sauvegardes : `tools/framing_rl.py.bak_avant_correction`, `tools/montage_rl.py.bak_avant_correction`. Seuls f06, f07, f12 ont été re-rendus avec ; les 12 autres gardent leurs anciens blocs.

## 4. Format de la carte (`cartes/<id>.yaml`)

Une ligne de `lignes` par phrase dite, retrouvée dans les mots du montage, dans l'ordre. Tout texte affiché doit être le mot dit à cet endroit.

**Niveau carte :** `clip` (id), `mixte: true`, `sujet`, `source: [début, fin]` (secondes dans le master), `ouverture: [début, fin]` (accroche prise plus loin et mise en tête), `hote: [[début, fin], …]` (plages où l'hôte parle), `retirer: [[début, fin, raison], …]` (retire les **mots** qui commencent dans la plage ; ne rogne pas un temps), `corriger: {temps_du_mot: texte}`, `tenir` (pauses gardées), `cadres: [[début, fin, cadre], …]` (cadre imposé en temps source), **`coupes: {temps_trouvé: temps_exact}`** (corrige une coupe de caméra vue une image trop tard par `exact_cut`), `mots_cles` (mots colorés en accent dans les sous-titres), `cartouches`. Anti-formule : `titre: false` (plus d'étiquette jaune), `accent` (or, rouge, cyan, vert, orange, rose, violet, lime), `transition` (balayage, coupe, poussee, iris, flash), `famille` (étiquettes G T E C S R D F A B pour le contrôle).

**Niveau ligne :** `phrase`, `camera` (punch, poussee, humour, aucune), `intensite`, `son` (statement, transition, payoff, riser, humor, end, caisse…), `raison`, `animation` (note libre), `image_ia`, `y` (haut du texte), `monde: papier`, `cadre` (solo_cu, solo_ms, john, split, split_john, host), `plein: true` (plein cadre, au plus 3,6 s), `sans_texte`, `texte` (lignes `taille:mots`), `puces`, `carte` (carte de verre avec courbe), `bulle` (message de conversation), `vignette` (carte du paresseux), et :
- **`fx`** : `type` ∈ `derriere` (mot géant), `arc`, `papier`, `panneau` (strié), `ruban`, `chemin`, `suivi`, `ecailles` ; selon le type `mot`, `style` (chrome, contour, aplat, feutre, decoupe, tampon, barre), `couleur`, `teinte`, `vide` (trou noir du master : aucune personne), `sans_personne`, `etendre` (nombre de lignes suivantes), `dessin` (scène : voir plus bas), `image`, `decalage`, `revele`, `revele_sur`, `noeuds` (liste de `{mot, label}`), `grille`, `zone`, `label`, `depart`, `eclair`, `vert`, `arrive`, `repli`, **`affiche`** `{fond, encre, cle, cle_couleur}` (phrase plein écran), `transition`.
- **`fige`** `{depuis, mot, marque: cercle|souligne|aucune, duree}` : l'image se fige, un geste au feutre se trace sur le visage (famille E).
- **`mot_geant`** `{mot, texte, style, couleur, y, tenir, taille, barre_sur}` : mot posé **devant** l'image (tampon, feutre, barré). Le démarrage se cale sur `mot` ; un mot final doit démarrer 1 à 2 mots plus tôt.

**Tailles de `texte`** : `cap` (sous-titre a14s_v1, 60 px), `it` (serif italique, au plus 2 lignes par clip), `xl`, `vert`, `gros` (capitales condensées couleur d'accent), `brut` (rouge qui tremble, mot dur), `espace` (capitales fines qui s'écartent, mot calme), `sm`, `md`.

**Scènes dessinées (`dessin`)** : assiette, balance, balance_jeunesse, banque_boucle, banque_depot, bocal, bocal_bloque, bocal_vide, branches, clics, donuts, eglise, famille, foudre, lingot_bois, liste_bilan, liste_marques, liste_noms, livre, notes_choix, notes_debut, poisson, recherche, reseau, ruee_or, sucre_seul, sucres, terrain_boom, terrain_passe, voleur ; **animations Noto** (CC BY 4.0, attribution obligatoire) : `paresseux_noto`, `lion_noto`, `poisson_noto`, `famille_noto`, `fourmis_noto`, `foudre_noto`, `liste_marques_noto`, `liste_bilan_noto`.

**Trous noirs du master** : le groupe de caméra 2 de `review/shots.json` n'a aucune image à 210,4 · 383,2 · 405,2 · 453,6 · 489,4 · 529,0 · 3672,2 s : aucun effet sur la personne là (`vide: true`, panneau ou affiche à la place). `style_rl.py <id> check` le refuse.

## 5. Style

### 5.1 Base : style mixte (6 nov.)
Ref 1 (viashaan) : monde papier crème, mot derrière la tête, arc, ruban, suivi, chiffre géant. Ref 2 (eightsenses.media) : mot chromé avec trait de lumière, puces et cartes de verre, panneau strié avec chemin de nœuds. Sous-titres a14s_v1 (§2.2). Détail et dosage : `motion-library/STYLE_MIXTE.md`.

### 5.2 Grammaire anti-formule (8 nov.)
Cause du « ça sent l'IA » : les 15 clips suivaient le même gabarit (mot chromé et étiquette jaune en ouverture, carte de verre, panneau à nœuds, puces, serif doré répété, même balayage). **Le rythme, les sons et les sous-titres restent ; chaque clip reçoit son traitement.**

Familles : **A** papier (scène dessinée ou Noto) · **B** données en verre · **C** typographie plein écran · **D** collage presse (lettres découpées, tampon) · **E** documentaire brut (image figée, geste au feutre) · **F** réaction (hôte en plein cadre, mot tamponné) · **G** mot derrière la tête · **S** scène dessinée d'abord · **R** caméra seule · **T** mot posé sur l'image.

Règles vérifiées par `check_variete_rl.py` : deux clips voisins (ordre de publication) n'ouvrent jamais pareil ni ne partagent couleur d'accent ou transition ; mot chromé dans 1 clip sur 3 au plus et une fois par clip ; au plus 2 lignes `it`/`xl`/`vert` par clip ; plus d'étiquette jaune ; accent et transition déclarés. Autres règles : emphase par la forme du mot selon son sens (`brut` dur, `espace` calme, `gros` ordinaire) ; puces, cartes de verre et arcs seulement quand la famille les demande.

### 5.3 Le lot (ordre de publication)
| Clip | Ouverture | Accent | Transition | Familles |
|---|---|---|---|---|
| a14m | MONEY en aplat derrière la tête | vert | poussée | G E |
| f01 | tampon « OUT OF BUSINESS » posé sur l'image | violet | balayage | T A |
| f02 | image figée, « mill » au feutre rouge puis barré | cyan | coupe | E B |
| f03 | TURN écrit au feutre sur panneau | rose | flash | G A |
| f04 | phrase plein écran sur aplat vert (reprise en négatif) | vert | iris | A C |
| f06 | LUCK en contour | orange | poussée | G B |
| f07 | affiche rouge « don't hate the player hate the game » | rouge | balayage | C A |
| f08 | image figée, cercle au feutre sur John | cyan | coupe | E B |
| f09 | caméra seule, CERTAINTY en capitales | or | iris | R B |
| f10 | fourmis Noto sur le sucre (scène d'abord) | rose | poussée | S A |
| f11 | « hire » écrit au feutre sur l'image | violet | balayage | T B |
| f12 | SMART en lettres découpées | rouge | flash | D F |
| f13 | balance risk / luck dès la 1re seconde | orange | iris | S F |
| f15 | caméra seule, I HUNT MONEY en capitales | lime | coupe | R A |
| f16 | GOLD chromé teinté or (un des 3 chromés : a14m, f11, f16) | or | poussée | C A |

Les cartes des 12 clips viennent de `scripts_session/utiles/make_variete_lot2.py` (`SPECS`) ; f04, f08, f12 de `make_variete_cards.py` puis d'ajustements à la main. Planche : `review/ouvertures_lot.jpg`.

### 5.4 Choisir selon le contenu (règle fondamentale)
Le choix part de la séquence, jamais de la bibliothèque. Ne pas ajouter un effet parce qu'il existe, ne pas utiliser une référence parce qu'elle vient d'arriver ; **« rien » est un choix valide**.

| La séquence dit | Choix (par ordre de préférence) |
|---|---|
| un mécanisme, une explication | scène dessinée, carte de verre si un chiffre |
| une phrase importante | palier de zoom, une ligne d'emphase, mot derrière la tête si c'est le titre du moment |
| une révélation, une chute | transition marquée, tampon, rappel de l'ouverture |
| une réaction de l'hôte | cadre serré sur l'hôte, tampon court |
| un récit, un souvenir | peu de texte, poussée lente |
| des étapes, une liste | chemin de nœuds, presse-papiers, cartes A B C |
| une phrase calme ou abstraite | rien, ou carte calme (R36, réserve) |
| un passage clair à l'oral | rien : sous-titres seuls |

### 5.5 Réserve de techniques (Refs 3, 4, 5 ; construire seulement si un clip le demande)
Tableau complet dans `STYLE_MIXTE.md` (section « Réserve de techniques ») et fiches `STYLE_REF4.md` (ner.oprime : cartes calmes blanches ou marine, fuite de lumière orange sur la coupe) et `STYLE_REF5.md` (eightsenses n° 2 : cadran et radar, calendrier barré, scène écran en 3D, titre rogné, point devenant puce). Rien n'est construit. Une technique sortie de la réserve compte comme une famille de plus et doit passer `check_variete_rl.py`.

## 6. Pièges et leçons (tous vérifiés pendant la campagne)

**Rendu et état**
- **`render_style.sh <id> page` ne relit pas la carte** : il lit `clips/<id>/state.json`, écrit par l'étape `base`. Un changement de ligne demande `render_rows.sh`, et un rendu complet si le montage, le nombre de lignes, les passages détourés ou les cadres imposés changent.
- Retirer un effet sur la personne change les passages détourés : rendu complet. Ajouter `fige` ou un `cadre` : rendu complet.
- `clips/<id>/index.html` est généré : toute modification graphique passe par la carte ou par les outils.
- Avant tout nouveau rendu d'un master, en garder une copie (`_vN_avant_...`) : le rendu écrase `finals/<id>_master.mp4`.

**Images parasites** (2 à 6 images d'une autre caméra) : une coupe de caméra de la source tombe à 0,07-0,15 s d'une coupe du montage. Détection : plans de moins de 0,3 s via `ffmpeg … select='gt(scene,0.25)'` dans `qc_final.py`, puis image par image. Corrections : `coupes` dans la carte (le temps exact est la première image du nouveau plan, visible en extrayant les images de la source) et les deux changements d'outils du §3.4. `exact_cut` tombe souvent une image trop tard.

**CSS des transitions**
- Une animation de transition **ne doit pas remplacer** le `transform` ni l'`animation` propres d'un élément : la silhouette `.sil` est réduite à 72 % par `transform`, et `fillgreen` a son animation de remplissage. Utiliser la propriété **`translate`** pour la poussée et ne pas appliquer de classe de transition aux éléments `fillgreen`.
- Le texte du monde papier est en **mode différence** : il lui faut du blanc, jamais du noir ; la couleur d'accent sur papier se calcule avec `variete_rl.on_paper()`.
- Les contours (`contour`) et l'écriture au feutre sont peu lisibles sur fond clair : trait de 9 px et ombre portée sombre.
- Un mot géant court (2 à 3 lettres) disparaît derrière la tête : le poser devant l'image (`mot_geant`).
- Un mot posé sur le dernier mot du clip ne vit que 0,2 s : le faire démarrer 1 à 2 mots plus tôt (sinon le contrôle de rythme échoue de quelques centièmes).
- Les étiquettes « John Morgan » et « Raw Law Media podcast host » attendent la fin d'une affiche ou d'un panneau plein écran (`visible_runs`) : sinon elles se posent sur le texte.
- Une nouvelle valeur de carte de verre compte comme un changement visible pour le contrôle de rythme (`overlay_changes`).

**Montage**
- Whisper ne fait pas foi pour les chiffres : le montant de f08 reste à écouter. Les chiffres du cabinet sont des propos de John, jamais des faits.
- La question de l'hôte de f02 est ainsi dans la source ; ne pas la « réparer » sans l'utilisateur.
- Les 5 masters a14 sont des variantes du même moment : n'en publier qu'un.

**Outillage de l'assistant**
- Une commande Bash trop longue (≈ 8 Ko, surtout un `python - <<'PY'` avec beaucoup de guillemets) est tronquée : « unexpected EOF while looking for matching ' ». **Écrire les scripts dans des fichiers par morceaux de moins de 5 Ko.**
- Pas d'antislash dans les motifs de patch passés en ligne : utiliser `chr(10)` et `chr(92)`, ou écrire un fichier.
- `tar` prend `C:` pour un hôte distant (chemins relatifs) ; le navigateur de l'application n'ouvre pas `file://` (utiliser Playwright) ; `WebFetch` n'est pas disponible (agent `web-fetch` ou navigateur).
- vidIQ : 49 crédits au départ, 4 restants le 8 nov. (renouvellement le 1er déc.) ; recherche de mots-clés 5 crédits, note de titre 5, analyse de reel 10.

## 7. Emballage YouTube (rapports dans `docs/campaign_4/final_verification/`)
- `FINAL_QC_REPORT.md` (statuts horodatés + section « Corrections appliquées »), `PUBLICATION_MASTER_REPORT.md` (chaque vidéo → choix visuels → packaging → « avant de publier »), `YOUTUBE_TITLES.md` (5 titres + 1 recommandé par vidéo), `YOUTUBE_DESCRIPTIONS.md` (prêtes à coller, `#ad Paid promotion.`, « Interview recorded in May 2026 », attribution Noto), `YOUTUBE_TAGS.md` (mots-clés mesurés par vidIQ ; « (n.m.) » = non mesuré), `THUMBNAIL_CONCEPTS.md` (3 par vidéo, toujours à partir d'une vraie image du master), `THUMBNAIL_GENERATION_PROMPTS.md`, `REFERENCE_LIBRARY_UPDATE.md`.
- Règles : « john morgan » seul ramène un chanteur country (tags : « john morgan podcast » 26 359 recherches/mois, « john morgan interview » 8 772) ; aucun gros mot en titre, description, tag ou miniature ; jamais le nom de l'hôte ; aucun chiffre non confirmé ; jamais de visage généré.
- Les titres n'ont pas été notés par vidIQ (plus de crédits).

## 8. Bibliothèque de références
`motion-library/CATALOGUE_REFERENCES.md` : R01 à R37, cumulative. R33 Ref 1 viashaan, R34 Ref 2 eightsenses.media (1er reel), R35 Ref 3 (reel DbL2b25tVqV, forme du mot choisie par son sens), **R36 Ref 4 ner.oprime** (typographie calme sur cartes blanches et marine), **R37 Ref 5 eightsenses.media (2e reel)**. Les 16 animations Clipper/Juvon (`D:\clippingsystem\clipping-system\config\motions.yaml`) et le zoom pro (`lhm-shorts/tools/camera_lhm.py`) restent dans la bibliothèque mais ne participent pas aux masters Raw Law. Procédure pour ajouter une référence : copier la source dans `evidence/refs/<nn>_<nom>/` avec des planches, écrire `STYLE_REF<n>.md`, ajouter l'entrée au catalogue, ajouter une ligne à la table de réserve de `STYLE_MIXTE.md`. Index : `REFERENCE_LIBRARY_UPDATE.md`.

## 9. Reprendre dans une nouvelle session
1. Lire ce guide (§0 puis §1), puis `~/.claude/skills/rawlaw-campagne-4/references/historique.md` (chronologie des décisions depuis le début).
2. Vérifier l'état réel : `ls finals/*_master.mp4`, `python -X utf8 tools/check_variete_rl.py`, `python -X utf8 scripts_session/utiles/final_check.py` (15 masters, aucune anomalie attendue).
3. **Ne rien refaire** de ce qui est fait. Les actions en attente dépendent de l'utilisateur : écoutes f02 et f08, gros mots, noms des bulles, accord pour générer les miniatures, note du lot.
4. Si l'utilisateur donne une écoute : f08 confirmé → APPROVED sans retouche ; sinon corriger la ligne dans la carte puis `bash tools/render_rows.sh f08`. f02 : soit garder, soit couper la question plus tôt (carte), puis rendu.
5. Si l'utilisateur donne une note ou un avis sur le style : modifier les cartes via `make_variete_lot2.py` (SPECS) ou à la main, rendre en suivant le tableau du §3.1, relancer les contrôles, **ne jamais écraser un master sans copie**.
6. Si une nouvelle référence arrive : §8, ne pas l'appliquer d'office.
7. Rien ne se publie, rien ne se commite, aucun téléchargement sans accord.
