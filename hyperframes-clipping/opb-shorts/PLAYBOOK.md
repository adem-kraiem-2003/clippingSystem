# PLAYBOOK : monter des Shorts de clipping avec HyperFrames (savoir-faire de la campagne Juvon, 29-31 oct. 2026)

Guide réutilisable pour les prochaines campagnes : rien ici n'est propre à Juvon sauf les exemples. Tout est local, aucun service payant.
Dossier de travail : `D:\hyperframes-clipping\juvon-shorts` (HyperFrames **0.8.141** figé, copie de AURION : ne pas mettre à jour).
Les images d'exemple sont dans `docs/styles/` (extraites des rendus, 540 px de large). Détail des appels : skill `hf-style-library`.

## 0. Carte rapide

| Je veux… | Je lance |
|---|---|
| Un style prêt pour une interview à deux | `python tools/build_podcast.py N` (ou `all`) |
| La même interview avec gameplay en bas | `python tools/build_free.py N` |
| Interview plein cadre, plus de zooms et d'accroches | `python tools/build_free.py N sans-gameplay` |
| Un talking head seul avec B-roll de la personne | `python tools/build_moti.py N`, `tools/build_deserve.py N` |
| Un clip sobre, sentimental | `tools/build_cancun_00X.py` (`soft.py`) |
| Les 16 styles du catalogue | `tools/build_pro_00X.py` (`pro.py`) |
| Mesurer / contrôler avant de montrer | `python tools/master.py rendu.mp4` puis `python tools/check_rules.py <clip>` |
| Qui parle quand (deux personnes) | `python tools/speakers.py N` |
| Un plan de B-roll | `python tools/broll_index.py mot` |

Rendu : `export HYPERFRAMES_SKIP_SKILLS=1` (sur sa propre ligne) puis
`HF=/c/Users/Gigabyte/Desktop/Aurion/aurion-hyperframes/node_modules/.bin/hyperframes.cmd` ;
`(cd clips/<clip> && $HF render . -o renders/<clip>_vN.mp4)`, `$HF lint .`, `$HF snapshot . -o <dossier neuf> --at t1,t2 --no-end --describe false`.
Un rendu prend 2 à 3 fois la durée du clip (HyperFrames photographie chaque image dans un navigateur) : 47 s de clip ≈ 2 min de capture + 30 s d'encodage.

## 1. Chaîne de production

1. **Source** : `D:\clipping-system\.venv\Scripts\clipper.exe` (`new`, `transcribe`, `signals`, `plan validate/approve`, `extract`, `edit prepare`). Ne jamais modifier `D:\clipping-system` (un autre outil l'édite) ; on lit `projects/<p>/clips_raw/clip_00X_source.mp4`, `*_words.json`, `edit/analysis/clip_00X.tracking.json` (visages à 5 i/s, fractions de la largeur).
2. **Coupes** : segments `(début son, fin son, début image)` (`moti.Cut`) ; pour l'interview, silences > 0,35 s coupés d'après `silencedetect` (−35 dB), pas d'après Whisper (ses mots se touchent) : `build_free.jump_cut`.
3. **Montage** : un script `tools/build_*.py` par série, qui écrit `clips/<clip>/index.html` (un projet HyperFrames par clip). Compositions en CSS pur, `data-no-timeline`, pas de GSAP.
4. **Rendu** puis **mastering** (`tools/master.py`) puis **contrôle** (`tools/check_rules.py`) puis **aperçu 720p** (`ffmpeg … scale=720:-2 -crf 26`) puis copie dans `preview/` et `finals_*/`.
5. **Publication** : `PUBLISH.md` (titre, description, légendes, tags par vidéo) ; suivi des chiffres `SUIVI.csv` + `tools/suivi.py` (règle 80/20 : refaire ce qui retient).

Ne jamais approuver (`clipper edit approve`) ni commiter à la place de l'utilisateur sans demande explicite.

## 2. Mise en page de base (toile 1080×1920)

- `shorts.py` : bande vidéo y 410–1500, vidéo à 1938 px de large. `pro.py` / style maison : barre de titre au-dessus, bande vidéo **y 520, 800 px**, sous-titres à y 1352.
- Interview + gameplay : bande 600 px, sous-titres y 1138, gameplay y 1400. Podcast : plein cadre 1920 px, sous-titres y 910, barre de titre y 190 (sur la vidéo).
- La zone y 446–522 est interdite aux textes dans le style maison (barre de titre + progression) : `house_style.fit_above_bar` remonte les mots qui la toucheraient.
- Le visage du talking head est suivi (`S.face_track`, `S.Camera(follow=…)`) ; les sous-titres incrustés de la source sont cachés par le cadrage (vidéo remontée de 110 px dans deserve) ou un fondu noir (`soft.py`).

## 3. Styles de montage

Choisir un style par série, pas un par clip : la page doit avoir une identité (couleurs vert `#2BFF6B` gain, rouge `#FF3B3B` perte, or `#F5C451` chiffres ; polices Black / UI / Serif).

### 3.1 Pop maison (`tools/house_style.py`) : par défaut
Sous-titres en capitales Black à contour, mot dit en vert, boîtes vert / rouge / doré, barre de titre lisible (`topbar_css`, jusqu'à 66 px, ajustée à la longueur), barre de progression verte, accroche en deux lignes (`hook`), mots à l'écran (`kt` : `w` blanc, `r` vert, `L` rouge, `R` chiffre en serif doré), noir et blanc + grain pour le passé (`bw`), étiquette de compte (`tag`).
Images : `deserve_car_talking_head.jpg`, `motivation_pool_talking_head.jpg`. Série modèle : `build_deserve.py`, `build_moti.py`.

### 3.2 Podcast : recadrage sur celui qui parle (`tools/build_podcast.py`)
![split](docs/styles/podcast_split.jpg) ![full](docs/styles/podcast_full.jpg) ![card](docs/styles/podcast_card_image.jpg)
- Celui qui parle est cadré : **plein écran** 9:16 sur la personne principale, **écran partagé** (autre personne en haut, personne principale en bas) quand l'autre parle, pour garder la personne principale à l'écran ≥ 75 %. Coupe nette à chaque changement de voix, souffle discret.
- Le cadre suit les visages (suivi de clipper, médiane ± 1 s, un point toutes les 0,5 s). Zoom exponentiel ×1,14 sur les mots forts (montée 0,3 s, tenue 0,8 s, retour sec), sans texte en haut sauf la barre de titre.
- Tours de parole : `PODCAST[n]["turns"] = [(qui, phrase de départ)]`, proposés par `tools/speakers.py` (le son est mono et les voix se recouvrent : on mesure le mouvement autour de chaque visage) puis **corrigés au sens des phrases**.
- Cartes d'images explicatives : `PODCAST[n]["cards"]`.
- Moteur : `S.page(..., windows=True)` (fenêtres animées en `clip-path`), `S.Camera(ty=…)`.

### 3.3 Interview + gameplay (`build_free.py`)
![gameplay](docs/styles/interview_gameplay_below.jpg)
Interview en bande de 600 px, sous-titres au milieu, gameplay muet en bas (extrait différent par clip). Le gameplay d'un jeu n'est pas libre de droits (risque de refus par la campagne) : voir l'essai suivant.

### 3.4 Interview plein cadre avec plus de zooms et d'accroches (`build_free.py N sans-gameplay`)
![nogp](docs/styles/interview_no_gameplay_hooks.jpg) ![bw](docs/styles/black_and_white_doubt.jpg)
Bande de 800 px, alternance de zoom ×1,12 dès 0,5 s de plan (`K.multicam`), punch-ins sur les mots forts (`K.add_punches`), accroches `NOGP[n]["pops"]` au-dessus de la barre (mot décodé, séparation rouge / cyan, flash + sons d'impact, billets), noir et blanc sur le passage du doute (`bw`). Rythme : une accroche ou un zoom toutes les 2 à 3 s.
L'utilisateur a préféré, pour la suite, **le recadrage sur celui qui parle (3.2) avec peu de texte en haut**.

### 3.5 Kinetic Type (`S.ktype`, `tools/demo_kinetic.py`, `build_pro_001b.py`)
![kinetic](docs/styles/kinetic_type.jpg)
Mots géants qui se superposent, un mot par temps fort ; relevé d'un Reel de pub (rouge + blanc, interlettrage serré). À réserver à 1 ou 2 accents par clip.

### 3.6 Les 16 styles du catalogue (`tools/pro.py`, exemples `build_pro_00X.py`)
![phone](docs/styles/pro_phone_style.jpg) ![checklist](docs/styles/pro_checklist_style.jpg)
Headline Wipe, Glass Type, Checklist, Chart Grow, Doodle Boil, Phone Mockup, Orbit, UI World, Cover Story, Paper Cut, Digital Zoom, Zoom-Through, Pull-Back Reveal, Couch Wall, Green Screen, Frame Break. Un seul de ces styles par moment, posé sur le mot dit (liste des appels dans `hf-style-library`).

### 3.7 Sobre / sentimental (`tools/soft.py`)
![soft](docs/styles/soft_sentimental.jpg)
Sous-titres doux, titres en serif, fondu noir sous les sous-titres incrustés, musique de fond (`soft.music_tag`), bips sur les gros mots (`soft.bleep_source`). Pour les moments émotionnels : jamais d'accroche agressive.

### 3.8 Inserts explicatifs : écran noir + petite animation (`tools/explain.py`)
![flow](docs/styles/explain_insert_flow.jpg) ![crowd](docs/styles/explain_insert_crowd.jpg)
La bande vidéo passe au noir, une animation illustre la phrase (`flow` étapes fléchées, `crowd` foule + héros, `timeline` ligne du temps), puis retour sur le visage ; la voix continue. Le calque porte `data-juvon="no"` : il compte contre la règle des 75 %. À limiter à 1 ou 2 par clip.

### 3.9 Cartes d'images (`K.card`, `assets/explain_img/`)
Petite carte blanche inclinée avec un logo, un lieu ou un objet cité, sur le mot dit. Sources : Wikimedia Commons (`SOURCES.md`). Voir §5.

### 3.10 Clip officiel déjà vertical + schémas explicatifs en carte (`tools/build_opb.py`, `tools/graphics.py`, campagne MasterClass, 31 oct.)
Quand la source est déjà un Short vertical en multicam (aucun recadrage à faire) : accroche notée avec `hookscore.py`, mention
de l'émission en haut, sous-titres maison sur la poitrine (y 1270), chiffre clé décodé, zoom exponentiel sur les visages.
**Version 2** : pendant chaque explication, la vidéo se réduit en **carte arrondie** (échelle 0,55, haut à y 690, transition
0,35 s : `card_camera`, fenêtre `#win-A` en `clip-path` arrondi) et un **schéma** s'anime au-dessus au rythme des mots
(`graphics.py` : `chips`, `dots` grille de 100 points, `steps` étapes qui s'éteignent, `tags` étiquettes de prix, `bars`
dépense / gain, `phones` grille, `gx-stamp` tampon, `crosses` liste barrée, `big` mot décodé ; zone x 40-1040, y 280-680).
Schémas par clip = fonctions `exNN(at)` accrochées aux phrases dites. Contrôle : `tools/check_opb.py` (marque à l'écran,
aucun nom tiers dans nos textes y compris les schémas, bips, pas de musique).

**Version 3 (note de l'utilisateur 6,5/10 → objectif 8,5)** : chaque séquence est montée selon ce qu'elle dit
(`EDIT_PLAN_OPB.md` : phrase-choc → ouverture à froid ; question → plein écran + cartouche ; énumération / chiffres /
processus → carte + schéma ; récit → zoom doux ; réaction → la carte se rouvre dessus ; conclusion → « Out now »).
Ouverture à froid (`cold` dans CLIPS, montage dans l'ordre par `cut_video` avec trim + concat, coupes posées sur une image),
flou de mouvement à la sortie (`S.Camera(blur=…)`), cartouches de nom (`G.name_tag`, vérifier que la personne est bien
à l'image : dans opb_05 David n'apparaît jamais), habillage premium (`G.GX_PREMIUM_CSS`, `OPB_CSS` : sous-titres blancs, mot
dit éclairé, un seul accent rouge), illustrations dessinées (`G.ICONS` billet, contrat, CD, micro), clips longs ramenés
à 42-45 s (détours, répétitions, noms d'autres artistes). Transitions : carte en 0,6 s (`ease` cubique, 16 images clés),
schéma qui apparaît une fois la carte en place (0,5 s) et s'efface avant qu'elle ne se rouvre (`lead`).

**Signe de la page** (demandé le 31 oct. : « un signe comme celui-ci, un peu changé pour qu'il soit à nous, sans rien changer d'autre ») :
`G.sign(...)` (graphics.py) ajoute un calque sur la piste 8 (le nom de l'émission sur trois lignes dans NOTRE typographie : capitales
noires, italique à empattements, trait rouge tracé à la main, « CLIPS » dessous), plaque sombre inclinée de 3° en haut à gauche
(x 46, y 56), au-dessus de la barre de titre, apparition à 0,35 s, présent jusqu'à la fin. On ne reprend pas le lettrage du logo officiel :
un signe qui l'imiterait risquerait de passer pour le logo de MasterClass ; « CLIPS » dit que la page n'est pas officielle.
Vérification « rien d'autre n'a changé » : PSNR entre l'ancienne et la nouvelle version sur tout ce qui est sous le signe (y ≥ 215).

**Version 4 : maximiser le nombre de clips (31 oct., demande de l'utilisateur : « si tu utilises une vidéo, crée une autre version, un autre sujet »)**
Méthode : lire chaque transcription mot à mot, noter les **sujets distincts** (une question et sa réponse complète = un sujet), n'en
tirer un clip que si la première phrase tient sans le reste et si la fin est une phrase entière ; un fichier long (03, 05, 10) donne deux
clips plus courts (18-31 s au lieu de 43 s) qui remplacent la version longue (jamais les deux : même moment) ; un fichier court à une seule
idée (02, 04, 07, 08) ne se découpe pas. 10 fichiers → 13 clips. Les noms d'artistes, d'émissions et de titres tiers sont coupés
du son quand la phrase le permet (`keep`) ; ceux qui restent sont dits, jamais écrits par nous.
Outils (`tools/build_opb.py`) : identifiant à suffixe (`03a`, clé de `CLIPS` ; `source_no`, `key_of`), `cold` = une plage ou une liste de
plages (ouverture à froid reconstruite sans faux départ), `snap=True` (chaque coupe intérieure à la parole va au creux sonore le plus proche,
seulement si ce creux est sous −48 dB, sinon la coupe ne bouge pas : une consonne douce comme « s » n'est pas un silence), `tail` (dernière
image figée : un dernier élément de schéma doit rester visible 1 s + 0,85 s d'effacement, donc le clip peut devoir s'allonger), `G.ranking`
(lignes numérotées d'un classement, marqueur `data-hold` lu par `fit_panels` pour les garder 1,4 s), étiquettes de nom arrêtées au premier
changement de plan (`scene_cuts`, `fit_name_tag` : une étiquette « DJ Drama » restait affichée sur un plan de David), hésitations
(`um`, `uh`) retirées des sous-titres (`FILLERS`), `python tools/build_opb.py 03a 05b --dry` = texte monté avec ses instants, fenêtres des
schémas et changements de plan, **à lire avant chaque rendu**.
`montage_words` : Whisper étire la fin d'un mot jusqu'au mot suivant, par-dessus un silence retiré : un mot appartient au passage où il
commence (recouvrement ≥ min(0,15 s, la moitié du mot)), sinon « intentional? » disparaissait des sous-titres. Plages contiguës dans la
source = une seule plage (sinon un mot à cheval sur la jonction est perdu).
Rédaction des posts : `tools/publish_opb.py` (données + contrôles + génération de `PUBLISH_OPB.md`, `SUIVI_OPB.csv`, `publier_opb/`) :
titre YouTube avec @masterclass ≤ 100 caractères, légende finissant par « #Ad » seul, aucun nom tiers, 15 mots-clés au plus, et le
**test des requêtes** de `yt-seo` (chaque requête visée figure dans le titre ou les deux premières lignes : il a fait réécrire 9 textes).

## 4. Types de caméra (tout est en CSS, déterministe)

| Mouvement | Où | Quand |
|---|---|---|
| Suivi du visage | `S.face_track`, `S.Camera(follow=…)` | talking head qui bouge |
| Punch-in / secousse / glitch | `S.punch`, `S.shake`, `S.Camera(glitch=…)` | mot fort, impact |
| Zoom alterné à chaque coupe de silence | `K.multicam` (`motion_kit.py`) | cacher les coupes |
| Punch sur les mots forts | `K.add_punches` | interview |
| Zoom exponentiel autour du visage | `build_podcast.zoom_curve` | emphase sur un mot |
| Recadrage plein écran / partagé selon qui parle | `build_podcast.py` | interview à deux |
| Décalage vertical | `S.Camera(ty=…)` | gros plan : visage dans la moitié haute |
| Digital zoom, zoom-through, pull-back | `pro.digital_zoom`, `zoom_through_out/in`, `pull_back` | changements de plan |
| Frame break, détourage | `pro.frame_break`, `pro.matte_file` + `tools/matte.py` | moment fort (la personne sort du cadre) |

Règle : un changement visuel toutes les 2 à 4 s, un gros changement toutes les 6 à 8 s (skill `shorts-hook-retention`). Sous 15 s de clip, les punch-ins fatiguent.

## 5. B-roll et images

- **Index du B-roll de la personne** : `assets/broll_index.json` (plans avec drapeau `juvon` yes / partial / no, mots-clés), recherche `python tools/broll_index.py car money`, pose `moti.broll_id("nom", début, fin)`. Un plan marqué `no` compte contre la règle des 75 %.
- **B-roll qui illustre le mot dit**, jamais de stock au hasard ; le stock sans la personne reste sous 25 % du clip. Sources : dossier Drive de la campagne, vlogs.
- **Passé / négatif** : plan en noir et blanc + grain (`bw`).
- **Images explicatives** : `K.card(...)` ; images dans `assets/explain_img/` (YouTube, Netflix, TikTok, Target) téléchargées de Wikimedia Commons (API `/w/api.php`, licence dans `extmetadata`), source notée dans `SOURCES.md`. Décision du 30 oct. 2026 : l'utilisateur ne tient pas compte des licences d'images (partage sur Instagram et TikTok), mais on note toujours la source ; **toujours demander l'accord avant tout téléchargement**, en donnant nom, source et taille.
- **Gameplay** en bas : efficace pour la rétention mais à risque de droits (voir §3.3).

## 6. Texte et motions (`tools/house_style.py`, `tools/motion_kit.py`)

- Texte affiché = mot réellement dit ; gros mots bipés dans le son et censurés à l'écran (`F***`, `SH*T`).
- Accroche en deux lignes 2,8 s ; durée minimale pour qu'elle soit lisible (une ouverture à froid de 1,2 s est illisible).
- `motion_kit.py` : `scramble_html` / `K.kt(scramble=…)` (décodage), `hits=` (séparation rouge / cyan tenue 35 % de 0,45 s), `K.flash` (3 images), `K.impact_sfx` (montée puis coup grave), `K.spark` (courbe de chiffres dits : 11 → 10K → 50K → 500K).
- Très peu d'écriture en haut en style podcast : la barre de titre seule.

## 7. Son

- Rôles : whoosh pour les transitions, swipe pour les changements de voix, pop pour les cartes, impact pour les chiffres. `S.sfx_tags(events)` règle le gain d'après le niveau moyen mesuré du fichier.
- Sources : `D:\clipping-system\assets\sfx` (bibliothèque), `assets/sfx_web/` (sons téléchargés, licences dans `LICENSES.md`), Openverse (`https://api.openverse.org/v1/audio/?q=…&license=cc0`, **à interroger par le navigateur** : `curl` expire, l'API renvoie parfois 504).
- Sons de mèmes (« faah ») refusés par l'utilisateur ; musique libre de droits seulement, ou ajoutée dans l'appli au moment de publier.
- **Mastering** (`tools/master.py`) : EBU R128 en deux passes à −14 LUFS, limiteur (attaque 5 ms, plafond 0,708), AAC 256 k vérifié (essais plus lourds si la crête dépasse −1,5 dBTP), nouveau passage si le niveau sort sous −14,6 LUFS. Vidéo copiée sans réencodage.

## 8. Contrôles automatiques (`tools/check_rules.py`, `tools/layout_check.py`)

Avant de montrer un clip : durée ≥ 10 s, rendu plus récent que la composition, fichiers lisibles, voix présente, aucun gros mot lisible ni audible (bip au niveau de la voix), −15 à −13 LUFS et crête vraie < −1 dB, **personne à l'écran ≥ 75 %** (B-roll `data-juvon` + index, ou suivi du visage), mise en page (aucun texte sur la barre de titre : composition puis image rendue), mots à relire (vocabulaire négatif, avertissement). `python tools/check_rules.py <clip>` ou `all`. En style podcast (`class="win"`), la comparaison d'images de la zone de la barre est désactivée.

Règles de campagne types (Clingman Clips) : la personne à l'écran 75 %, 10 s minimum, parole de la personne, pas d'image négative, pas de voix off IA, page dédiée avec bio obligatoire, posts en ligne 30 jours, `#ad` à décider avec l'organisateur (`PUBLISH.md`).
Durée idéale d'un Short : 20 à 45 s ; couper les silences.

## 9. Leçons apprises (à ne pas redécouvrir)

- Les animations d'un `<svg>` / `<path>` sont **ignorées au rendu** (le tracé s'affiche fini) : animer des éléments HTML (`transform`, `opacity`, `clip-path`), courbes en `div` tournés.
- Une animation trop rapide ne se voit pas à 30 i/s : tenir la séparation de couleurs 35 % du temps, vérifier par `snapshot` aux instants de l'effet.
- Whisper : les mots se touchent, les silences se mesurent sur le son ; les nombres arrivent coupés (`6` + `.5k`) : `FreeCut.words` les recolle.
- Le son d'une interview peut être **mono** : pas de séparation des voix possible localement ; on mesure le mouvement des visages (`speakers.py`) et on corrige à la main. Les tours de moins de 2 s sont rendus au voisin.
- L'encodeur AAC à 192 kb/s recrée des crêtes : 256 kb/s et mesure après encodage.
- Les gros mots du son doivent être bipés dans la vidéo de projet, pas seulement masqués à l'écran.
- Les sous-titres incrustés d'une source se cachent par le cadrage ou un fondu ; une source filmée en voiture le soir demande vidéo remontée, zoom faible et luminosité (`SERIES_CSS` de `build_deserve.py`).
- Shell Windows : `rm` et `>` destructifs refusés → dossiers de snapshot neufs à chaque fois ; dans un heredoc Python l'antislash disparaît (`chr(92)`) ; `sed` avec `\\c` abîme les chemins ; fichiers longs avec l'outil d'écriture.
- Barre de titre trop petite : l'utilisateur l'a refusée ; `topbar_css` partout.
- Sons / images : l'API Openverse expire souvent ; passer par le navigateur et lancer les requêtes en tâche de fond.

- Une source déjà verticale (1080 px de large) : `S.Camera(width=1080)`, sinon les butées prévues pour une vidéo de 1938 px
  décalent l'image ; les butées ne s'appliquent que si la vidéo couvre la largeur (une carte réduite est plus étroite).
- Noms de classes CSS déjà pris dans `shorts.py` (`.stamp` en position absolue, `.tag`…) : préfixer (`gx-`), sinon un élément
  sort du flux et se superpose aux autres.
- Un schéma qui s'efface avant que la carte vidéo ne se rouvre perd son dernier élément si la fenêtre se termine au dernier
  mot : calculer la fin de fenêtre à partir de l'instant du dernier élément + 1 s + marge d'effacement (`fit_panels`), et
  vérifier sur une image prise juste avant l'effacement. Cartes qui changent de contenu : `G.scene` (fondu enchaîné), pas
  deux cartes à moins de 1,2 s d'écart.
- Coupes au milieu d'une phrase : fondue de 12 ms de chaque côté (`afade`), sinon claquement.
- Transcrire sans projet clipper : `tools/transcribe_local.py` avec le Python de clipper ; ajouter les dossiers `nvidia/*/bin`
  (`cublas64_12.dll`) et `HF_HOME=D:/tools/cache/huggingface`, sinon erreur DLL ou modèle retéléchargé.

- Un schéma dont le premier élément arrive plus de 1 s après l'ouverture de la carte laisse une carte vide (vu sur 09 : 3 s) : commencer
  la fenêtre sur le mot qui déclenche le premier élément, ou remplacer la carte par un mot qui apparaît (`pops`) quand la phrase est courte.
- Shell : un heredoc avec une apostrophe non appariée casse la commande (même quotée) et `\\` devient `\` : scripts de modification avec
  l'outil d'écriture, jamais en ligne. Python 3.9 sur ce poste : pas de guillemets identiques dans une f-string.
- Détecter qui est à l'image par la couleur (casquette noire, rouge moins bleu) **ne marche pas** d'un clip à l'autre (essayé, abandonné) :
  les changements de plan (`ffmpeg select=gt(scene,0.25)`) suffisent pour qu'une étiquette de nom ne chevauche pas deux personnes.

## 10. Où est quoi

| Chose | Emplacement |
|---|---|
| Outils | `tools/` (`shorts.py`, `house_style.py`, `moti.py`, `pro.py`, `soft.py`, `explain.py`, `motion_kit.py`, `speakers.py`, `master.py`, `check_rules.py`, `layout_check.py`, `broll_index.py`, `matte.py`, `suivi.py`, `build_*.py`) |
| Skills du projet | `.claude/skills/` : `hf-short-edit`, `hf-style-library`, `hf-cc0-images`, `shorts-hook-retention`, `juvon-publish-sheet` |
| Images des styles | `docs/styles/` |
| Rendus | `clips/<clip>/renders/`, `finals_*/` (versions finales), `preview/` (dernières versions 1080p), `review/` (aperçus 720p, journaux de contrôle) |
| B-roll, sons, polices | `assets/broll_index.json`, `assets/broll_drive/`, `assets/sfx*`, `assets/fonts`, `assets/explain_img` |
| Publication | `PUBLISH.md`, `SUIVI.csv` (Juvon) ; `PUBLISH_OPB.md`, `SUIVI_OPB.csv`, `publier_opb/`, `tools/publish_opb.py` (MasterClass) |
| Autres notes | `AMELIORATIONS*.md`, `STORYBOARD*.md`, `BRIEF.md`, `frame.md` |
| Savoir-faire global | skill `clipping-playbook` (dans `~/.claude/skills`) qui renvoie à ce guide |
