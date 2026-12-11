---
name: hf-style-library
description: Catalogue and rules of the HyperFrames style library tools/shorts.py (kicker, versus, ticker, shutter, marker, flap, notif, bubble, gauge, todo, confetti, freeze cut-out...) and how to add a new style. Use when choosing graphics for a Short or extending the library.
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
