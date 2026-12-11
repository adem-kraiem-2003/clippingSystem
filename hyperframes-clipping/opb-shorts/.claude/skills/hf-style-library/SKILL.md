---
name: hf-style-library
description: Catalogue and rules of the HyperFrames style library tools/shorts.py (kicker, versus, ticker, shutter, marker, flap, notif, bubble, gauge, todo, confetti, freeze cut-out...), the 16 pro.py styles, house_style (Pop, readable title bar), explain.py inserts, the split-screen gameplay layout and motion_kit.py (multicam, scramble, RGB hit, flash, impact sounds, number curve), and how to add a new style. Use when choosing graphics for a Short or extending the library.
---

# Bibliothèque de styles `tools/shorts.py`

Importer : `sys.path.insert(0, tools_dir); import shorts as S`. Toutes les fonctions renvoient du HTML ; les instants `d` sont **locaux au calque** (`temps monté − début du calque`). Coordonnées dans la bande (0–1080 × 0–1090), graphiques à droite : `left 540–560`, largeur ≤ 490.

| Style | Appel | Quand |
|---|---|---|
| Titre étiqueté | `S.kicker(tag, titre, y, d, couleur)` | nom d'un sujet (« PUERTO RICO / THE EXITS ») |
| Mot projeté | `S.shutter(texte, y, d, couleur)` | mot fort (« WORST », « DAMN ») |
| Tampon | `<span class="stamp">` / `.tag` / `.tag.g/.r/.gold` | verdict (« NOT REAL ») |
| Deux cartes | `S.versus((titre, sous, couleur), (...), y, d)` | opposition |
| Défilement | `S.ticker([mots], x, y, d, lh, couleur)` | mots déjà dits |
| Cercle / soulignement | `S.marker_circle(x, y, w, h, d)`, `S.marker_underline(x, y, w, d)` | attirer l'œil |
| Tableau à palettes | `S.flap("30", "37", x, y, d, lh)` | un nombre qui change |
| Notification | `S.notif(icône, appli, titre, texte, y, d, couleur)` | message / alerte |
| Bulle | `S.bubble(texte, x, y, w, h, d, "left"/"right", fs)` | citation |
| Jauge | `S.gauge(valeur, max, libellé, x, y, w, d)` | une note |
| Liste cochée | `S.todo([(texte, entrée, verdict, fait?)], x, y, w)` | oui / non |
| Compteur | `S.roll(n)` (+ `--go`, `--n`) | chiffre qui monte |
| Confettis / billets | `S.confetti(...)`, `S.bills(...)` | réussite |
| Arrêt sur image détouré | `S.freeze_assets(...)` + classes `.freeze` | moment fort |
| Effets d'écran | `.redflash`, `.glitch`, `.flash` ; caméra `punch`, `shake`, `glitch=` | impacts |
| Icônes | `S.ICONS[ball, bill, cap, hourglass, check, cross]` | pictos |

Variantes de style : écraser le CSS dans `extra_css` (ex. clip 003b « carnet » : papiers `.note`, polaroïd, feuille lignée, sous-titres serif surlignés — voir `tools/build_clip_003b.py`).

## Les 16 styles du catalogue, version HyperFrames : `tools/pro.py`
Portés depuis `D:\clipping-system\src\clipper\motions\*.html` (sans animation de tracé SVG : coche et traits révélés par `clip-path`). Exemples complets : `tools/build_pro_00X.py`.

| Style | Appel |
|---|---|
| Headline Wipe | `pro.headline(["LIGNE", "AVEC *MOT ROUGE*"], y, d, kicker, corps, x)` |
| Glass Type | `pro.glass([(mot, instant, rouge?)], y, kicker, corps)` |
| Checklist | `pro.checklist([(texte, entrée, coche)], x, y, w, titre, corps)` |
| Chart Grow | `pro.chart(titre, [(étiquette, hauteur 0-1, "425K", instant)], x, y, w)` (compteur `pro.digits`) |
| Doodle Boil | `pro.doodle(pro.doodle_arrow / doodle_circle / doodle_line / chemin, t)`, `pro.doodle_label(texte, x, y, t)` |
| Phone Mockup | `pro.phone([(texte, instant, "me"/"them")], "left"/"right")` |
| Orbit | `pro.orbit(centre, [(texte, instant, x, y)], anneau, cœur)` |
| UI World | `pro.ui_card(petit, grand, x, y, t, rotation)` |
| Cover Story | `pro.cover(titre, [(étiquette, texte, t)], accroche, t, t_titre)` |
| Paper Cut | `pro.paper(TEXTE, y, h, d, corps)` (mots jamais coupés) |
| Digital Zoom | `pro.digital_zoom(t, base)` → échelle + glitch de la caméra, calque `.scan` |
| Zoom-Through Cut | `pro.zoom_through_out(cut, base)` / `zoom_through_in(cut, base)`, calque `.burst` |
| Pull-Back Reveal | `pro.pull_back(t0, t1, départ, fin)` dans `scale=` |
| Couch Wall | `pro.wall_tag(...)` + `pro.cutout_tag(...)` ajoutés à l'enveloppe caméra du plan |
| Green Screen | `pro.green_bg_tag(...)` (image de `pro.still_from_source`) + `pro.cutout_tag(...)` |
| Frame Break | `pro.frame_break(enveloppe, caméra, détourage, début, fin, left, ancre, facteur)` dans les calques plein cadre |

Détourage : `pro.matte_file()` appelle `tools/matte.py` avec le Python de clipper (onnxruntime, modèle u2net local) et produit une vidéo WebM alpha de la taille de la source. Elle se pose dans la même enveloppe caméra que la vidéo, donc elle suit le cadrage. Pour Frame Break, choisir une fenêtre où la personne reste en gros plan (la caméra d'origine ne doit pas partir). B-roll : `pro.broll(nom, début dans la vidéo source, début, fin)`, son coupé.

Mise en page pro : titre parlé en haut (`pro.top_title`), bande vidéo 1080×800 à y = 520 (coupe les sous-titres incrustés), sous-titres à y = 1352, mot dit en rouge.

## Kinetic Type (lot 3, style relevé sur un Reel de pub IA ; captures dans `assets/refs/kinetic_type/`)
Typographie cinétique serrée, rouge `#D8321F` + blanc sur image chaude et contrastée. Polices : Arial Bold / Bold Italic / Black (dans `assets/fonts`), interlettrage −0,04 à −0,06 em. Démonstration : `tools/demo_kinetic.py`. Aucun logo ni nom de marque : les tuiles prennent un pictogramme neutre (`spark`, `cube`, `ring`) ou le SVG fourni.

| Composant | Appel | Rôle |
|---|---|---|
| Mots cinétiques | `S.ktype([(texte, 'w'/'r'/'R', x, y, corps, entrée[, sortie])])` | `w` blanc minuscule, `r` rouge italique gras, `R` rouge lourd capitales ; les mots se superposent et peuvent déborder du cadre |
| Mot en arc | `S.arc_text(texte, cx, cy, r, d, corps, début°, fin°, uid)` | mot lourd courbé autour de la tête (270° = sommet), révélé de gauche à droite |
| Tuile | `S.tile(icône, x, y, d, taille)` | carré à bord fin translucide |
| Ruban | `S.ribbon(chemin SVG, d, durée)` | dégradé rouge, rose, violet, bleu qui relie les tuiles |
| Micro-étiquette | `S.micro([lignes], x, y, d, 'left'/'right')` | petit texte de coin, lignes répétées possibles |
| Mosaïque | `S.mosaic(colonnes, lignes, tenue, graine, couleur)` | transition en cases (tache blanche et fenêtres sur l'image) qui recouvre puis dévoile |
| Style de clip | `extra_css = S.KINETIC_STYLE` | sous-titre minuscule en bas à gauche (`top` ≈ 1400), étalonnage chaud, pas de barre du haut |

Cadrage : décaler le visage (`origin` x ≈ 720 avec `S.Camera(follow=…)`) pour laisser la gauche aux mots. Texte affiché = mots prononcés.

Style sobre pour les clips sentimentaux : `tools/soft.py` (`SOFT_CSS`, `soft.title`, `soft.build_clip`, `soft.music_tag`, `soft.bleep_source`). Voir le skill `hf-short-edit`.

## Règles pour ajouter un style
1. Écrire le CSS dans un bloc `MORE_CSS_N` puis `BASE_CSS += MORE_CSS_N`, et une fonction Python à côté.
2. Animer des **éléments HTML** (transform, opacity, `clip-path`). **Jamais** un `<path>`/`<svg>` interne (le rendu ignore ces animations : le tracé s'affiche déjà fini). Pour « dessiner » : habillage `div` en `clip-path: inset(... 100% ... ...)` → `inset(0)` (`@keyframes reveal`).
3. Base `opacity: 0` (ou `clip-path` fermé) + `animation-fill-mode: both/forwards` + délai `var(--d)` pour tout ce qui apparaît tard.
4. Pas de `rm`/`>` destructifs sur les anciens rendus ; vérifier avec un snapshot à un instant **avant** l'apparition (rien ne doit être visible).
5. Inspirations : catalogue HyperFrames (`$HF catalog --json`), regardé avec le MCP Playwright ; on **recrée** en CSS, on n'installe rien.
6. Textes : mots réellement prononcés, capitales, 2 lignes max ; adapter la taille pour tenir dans 490 px.

## Style maison de la page : `tools/house_style.py` (à utiliser par défaut)
Le style « Pop » du premier projet clipper, regroupé en un seul module (depuis le 29 oct., sur demande de l'utilisateur : « utiliser le style de premier video clipper ») :
- `HOUSE_CSS` : sous-titres de `shorts.py` (Segoe UI Black en capitales, contour noir, mot dit en vert, boîtes vert / rouge / doré), barre de titre (`#topbar`) et barre de progression verte au-dessus de la bande vidéo (bande à y = 520, voir `pro.py`), noir et blanc + grain, textes à l'écran.
- Couleurs : vert `#2BFF6B` = gain, rouge `#FF3B3B` = perte, or `#F5C451` = chiffres ; polices `Black`, `UI`, `Impact`, `Serif` (Georgia gras italique). Les polices Arial du Kinetic Type d'origine ne servent plus (`pro.py` utilise les polices maison).
- Fonctions : `hook(a, b, début, fin, y, fa, fb)` (accroche 2 lignes, la 2e passe à la ligne), `kt(id, début, fin, [(texte, style, x, y, corps, instant)])` avec les styles `w` blanc, `r` vert, `L` rouge, `R` chiffre en serif doré ; `bw(id, début, fin)` noir et blanc + grain ; `tag(durée)` étiquette @dwnengine.
- `kt` place lui-même les mots du haut au-dessus de la barre de titre (`fit_above_bar` : remontée en bloc, puis réduction jusqu'à 0,8, sinon ValueError) ; la zone interdite est y 446 à 522, l'encre mesurée par `ink_span`. Vérification : `python tools/layout_check.py`.
- Dans un montage : `pro.page(..., tones, sfx, raw, topbar="résumé court")` ou `moti.build(...)`. Tons des mots : `TONES = {"mot": "green" | "red" | "gold"}` (clés sans ponctuation, en minuscules).
- Les 16 styles de `pro.py` utilisent déjà ces couleurs et ces polices ; les accents (Kinetic, mosaïque, arc) : 1 ou 2 par clip.

## Barre de titre lisible : `house_style.topbar_css(texte)` (30 oct., demande de l'utilisateur)
Black blanc à contour noir, jusqu'à 66 px, réduit selon la longueur pour tenir sur une ligne (largeur 1000 px), boîte y 438 à 512.
Appliqué automatiquement par `moti.build` et `pro.page` ; un script qui assemble sa page lui-même l'ajoute au CSS
(`build_pro_001b.py` : `H.topbar_css(BAR)`). Toutes les séries publiées l'ont depuis les rendus « bar » du 30 oct.

## Inserts explicatifs : `tools/explain.py` (30 oct.)
La bande vidéo passe au noir (y 520 à 1320), une petite animation illustre la phrase, puis retour sur Juvon ; la voix continue,
barre de titre et sous-titres restent. Calque `data-juvon="no"` (compté par `check_rules.py`). CSS : `X.EXPLAIN_CSS`.
| Insert | Appel | Exemple |
|---|---|---|
| Étapes fléchées | `X.flow(id, début, fin, [(icône 'bill'/'cap'/'speed', mot dit, ton, instant local)])` | money → information → faster (deserve_007) |
| Foule + héros | `X.crowd(id, début, fin, (texte haut, t), (texte héros, t), premier, pas)` | nine millionaires → the 10th one (deserve_010) |
| Ligne du temps | `X.timeline(id, début, fin, (mot, t), (mot, t), (début remplissage, durée))` | fast forward → four years later (deserve_002) |
Dans `build_deserve.py` : clé `explain=[(type, début source, fin source, arguments)]`, `sans-insert` en argument pour la version sans.

## Écran partagé interview + gameplay : `tools/build_free.py` (30 oct.)
Interview en haut (bande 600 px, plan large fixe), sous-titres à y 1138, gameplay muet en bas (y 1400, filet vert `.gp::before`),
extrait différent par clip (`gameplay(n, durée)`). Silences de plus de 0,35 s coupés d'après `silencedetect` (-35 dB),
pas d'après Whisper (ses mots se touchent) ; `FreeCut.words` recolle « 6 » + « .5k » et retire mm / uh.

## Motions de `tools/motion_kit.py` (30 oct., idées de prompt-motion.com et promptslove.com, rien de copié)
CSS : `K.MOTION_CSS` dans `extra_css`. Essais validés au rendu : free_004 (courbe, multicam) et deserve_007 (impact sur « reality »).
| Motion | Appel | Quand |
|---|---|---|
| Multicam d'un plan fixe à deux | `K.multicam(cut.starts, durée, large, gros_plan, focus, x_visage)` → `(scale, follow)` de `S.Camera` | zoom alterné x1,1 à chaque coupe de silence ; gros plan sur Juvon pendant `focus` (passages où il parle) ; clé `juvon=[(début, fin source)]` dans build_free |
| Décodage | `K.scramble_html(texte, d)` ou `K.kt(..., scramble=(indices,))` | chiffre ou mot clé qui se résout, de gauche à droite |
| Séparation rouge / cyan | `K.kt(..., hits=(indices,))` ou `<div class="rgb" style="--h:…">` | arrivée d'un mot fort |
| Flash | `K.flash(id, t)` (3 images, 70 % de blanc) | sur l'impact, une seule fois par moment |
| Sons d'impact | `K.impact_sfx(t)` : `riser_build` qui finit sur t + `impact_boom` | avec flash / séparation |
| Courbe de chiffres | `K.spark(id, début, fin, [(étiquette, hauteur 0-1, instant)], x, y, w, h)` | chiffres dits à la suite (11 → 10K → 50K → 500K) ; clé `spark=[(mot dit, hauteur)]` dans build_free, instants pris dans la transcription, `click_tick` sur chaque point |
| Impact dans deserve | clé `impact=(indice du kt,)` | décodage + séparation + flash + sons sur le dernier mot du bloc |
Règle apprise : la courbe en `<svg>` s'affichait finie dès le début (animations SVG ignorées au rendu) → blocs `div` tournés
(`--r`, `scaleX`). Séparation : tenue 35 % de 0,45 s puis refermée, sinon invisible. Idées restantes (priorité 2) : mots en
profondeur autour de Juvon (skill camera-3d-captions, Apache-2.0, téléchargement à faire accepter), vidéo à travers les lettres
de l'accroche, lignes du mot en contour qui défilent, étiquette reliée à un objet du B-roll, ouverture en cercle / panoramique
rapide / glitch vers le B-roll, viseur REC, mots qui s'empilent en structure.

### Version interview sans gameplay : `python tools/build_free.py N sans-gameplay` (30 oct., essai free_004)
Bande vidéo de pro.py (y 520, 800 px), sous-titres à y 1352, plan large 0,76 à 0,80, gros plan Juvon 1,15 à 1,2 remonté de
150 px (`S.Camera(ty=…)`, nouveau champ : décalage vertical sans butée), alternance x1,12 dès 0,5 s de plan, punch-in x1,08
(`K.add_punches`) sur les mots de `punch`. Accroches visuelles `NOGP[n]` : `pops` (phrase dite → mot décodé avec séparation
au-dessus de la barre, `flash` = flash + riser + boom, `bills` = billets + caisse), `bw` (passage du doute en noir et blanc).
Rythme obtenu sur free_004 (47,7 s) : une accroche ou un zoom toutes les 2 à 3 s.

## Style podcast : `tools/build_podcast.py N` (30 oct., essai free_004, demandé par l'utilisateur)
Recadrage sur celui qui parle, comme une émission à plusieurs caméras : Juvon parle → plein écran 9:16 sur lui (échelle 1,8) ;
Gabe parle → écran partagé, Gabe en haut (0-890), sous-titres dans la bande noire (y 910), Juvon qui écoute en bas (1030-1920),
pour garder Juvon à l'écran 75 % du temps. Coupe nette à chaque changement de voix (`swoosh_fast`). Le cadre suit les visages
d'après le suivi de clipper (`edit/analysis/<clip>.tracking.json`, médiane sur ± 1 s, un point toutes les 0,5 s). Zoom
exponentiel x1,14 sur les mots de `zooms` (montée 0,3 s, tenue 0,8 s, retour sec), autour du visage. En haut : barre de titre
seule (y 190), pas d'accroche ni de mots ajoutés. Moteur : `S.page(..., windows=True)` (fenêtres `.win` animées en clip-path)
et `S.Camera(ty=…)`. Qui parle quand : à la main dans `PODCAST[n]["speakers"]` (pas de séparation des voix en local).
`check_rules.py` ne compare pas les images de la zone de la barre quand elle est sur la vidéo.

### Cartes d'images explicatives : `K.card(...)` + `assets/explain_img/` (30 oct.)
Petite carte blanche inclinée avec une image (logo, lieu, objet) qui apparaît sur le mot dit, sort 0,22 s avant la fin, son `pop_bubble`.
`K.card(id, début, fin, fichier, x, y, largeur, hauteur, instant du mot, rot, photo)` ; fichiers de `assets/explain_img/` (liste et
licences dans SOURCES.md : youtube.png, netflix.png, tiktok.png, target_logo.png, target_store.jpg, tous Wikimedia Commons, domaine
public ou CC0 ; l'utilisateur a dit d'ignorer les licences, la page partage sur Instagram et TikTok). Dans build_podcast :
`PODCAST[n]["cards"] = [(mot dit, fichier, CARD_WIDE | CARD_SQUARE | CARD_PHOTO)]`, en haut à gauche pour ne pas couvrir le visage.
Pour d'autres images (lieux, événements, personnes célèbres) : Wikimedia Commons (API `/w/api.php`, licence dans `extmetadata`),
téléchargement avec l'accord de l'utilisateur, ajouter la source à SOURCES.md. Exemples d'après les 12 clips : Target (001),
YouTube (003, 004, 006), Netflix et TikTok (006).
Tours de parole des 12 clips : `PODCAST[n]["turns"] = [(qui, phrase où il commence)]`, proposés par `python tools/speakers.py N`
(le son est mono et les hauteurs de voix de Juvon et Gabe se recouvrent : on mesure le mouvement autour de chaque visage, score
log gauche/droite lissé ± 1,5 s, seuil 0,6, tours de moins de 2 s rendus au voisin), puis corrigés au sens des phrases.
Sons du style podcast (Openverse / Freesound CC0, `assets/sfx_web/LICENSES.md`) : `ov_swipe_whoosh` (changement de voix),
`ov_air_swoosh` (zoom), `ov_pop_drip` (carte) ; en réserve `ov_glitch`, `ov_bubble` (presque silencieux, pic seul : à éviter avec
la compensation de niveau de sfx_tags). Recherche : `https://api.openverse.org/v1/audio/?q=…&license=cc0` (passe par le navigateur ;
curl expire, le serveur renvoie parfois 504).
