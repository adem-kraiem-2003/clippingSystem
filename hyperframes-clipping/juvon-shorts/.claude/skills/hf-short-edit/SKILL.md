---
name: hf-short-edit
description: Edit a raw 9:16 Juvon clip 100 % in HyperFrames (project juvon-shorts) — gather shots/faces/words, write tools/build_clip_00X.py on top of tools/shorts.py, lint, snapshot, render, master to -14 LUFS, send a 720p preview. Use for "monte le clip 00X", "autre version", "render", "master".
---

# Montage d'un Short Juvon dans HyperFrames

Projet : `D:\hyperframes-clipping\juvon-shorts` (HyperFrames 0.8.141, copie locale AURION, jamais mise à jour). Sources brutes : `D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2\clips_raw\clip_00X_source.mp4` et `clip_00X_words.json` ; suivi du visage : `edit\analysis\clip_00X.tracking.json`.

## Règles permanentes de l'utilisateur
- Jamais `clipper edit approve`, jamais de commit ni `git add -A` à sa place ; ne pas affirmer qu'un montage est « libre de droits ».
- Téléchargement seulement avec accord explicite pour chaque fichier (voir skill `hf-cc0-images`).
- Local uniquement (aucun service payant), musique libre de droits seulement, projet Sky Bri interdit, sons AURION exclus.
- Ne pas mettre à jour HyperFrames ni modifier la copie AURION sans autorisation. Clip 004 validé : ne pas toucher à `build_clip_004.py`.
- Texte affiché = parole entendue (pas de réécriture) ; gros mots censurés (`F***`, `SH*T`) ; légende douteuse (ex. « little faith » du 002) : demander à l'utilisateur.

## Commande HyperFrames
```bash
export HYPERFRAMES_SKIP_SKILLS=1          # sur sa propre ligne (préfixe `env VAR=` => code 127)
HF=/c/Users/Gigabyte/Desktop/Aurion/aurion-hyperframes/node_modules/.bin/hyperframes.cmd
```
Un projet HyperFrames par clip : `clips/<clip>/index.html` (le lint refuse plusieurs compositions racines). Compositions en CSS pur avec `data-no-timeline` à la racine (pas de GSAP).

## Déroulé
1. **Données** : copier la vidéo brute dans `assets/video/`; lire `*_words.json` (mots + temps), les changements de plan et les visages (`tracking.json`: `faces[0] = [x, y, w, h, conf]` en fractions de la largeur source), faire une planche d'images (cv2) pour cadrer.
2. **Coupes** : `S.Edit(durée_source, [(début, fin), ...])`, seulement des silences entre deux mots (vérifier `end` du mot précédent et `start` du suivant). `o = EDIT.out` convertit un temps source en temps monté.
3. **Script** `tools/build_clip_00X.py` (copier `build_clip_006.py` ou `build_clip_001.py`) : `SHOTS` (enveloppe caméra, début, fin, décalage `left`), `CAMERAS` (`S.Camera` avec `punch`, `shake`, `glitch`, `follow=S.face_track(...)`), `TONES` (mots colorés), `CORRECT` (ex. `{"fuck": "F***"}`), `SFX`, `CSS`, `overlays()` (calques `S.layer`), `build()`. Générer avec `python tools/build_clip_00X.py`.
4. **Cadrage** : toile 1080×1920, bande vidéo y 410–1500, vidéo mise à l'échelle 1938 px de large ; visage vers x ≈ 420 pour laisser la droite (x 540–1050) aux graphiques ; sous-titres à `top = 1236`.
5. **Contrôle** : `$HF lint .` (0 erreur ; les avertissements de structure sont connus), puis `$HF snapshot . -o snap_vN --at t1,t2,... --no-end --describe false` (dossier neuf à chaque fois : `rm` est refusé) et planche d'images (`review/*.jpg`) à regarder. Corriger débordements (x > 1050), chevauchements du visage, textes sur 3 lignes.
6. **Rendu** : `(cd clips/<clip> && $HF render . -o renders/<clip>_vN.mp4)` (≈ 2 min pour 30 s), à lancer en arrière-plan.
7. **Master** : `python tools/master.py <rendu.mp4>` → `<rendu>_master.mp4` (loudnorm 2 passes -14 LUFS + limiteur 4× suréchantillonné 0.75, vidéo copiée). HyperFrames local n'a pas `truepeak` (rendu bloqué) et son limiteur/compresseur n'atteint pas -14 LUFS : le bus audio reste sans effet.
8. **Aperçu** : `ffmpeg -vf scale=720:-2 -c:v libx264 -crf 26 -c:a copy review/<clip>_vN_apercu.mp4` puis `SendUserFile` (limite 30 Mo ; le 1080p dépasse). Donner le chemin du 1080p et les niveaux mesurés (dire qu'on n'a pas écouté).

## Clips sentimentaux (vidéo Cancún) : style sobre
Source : projet clipper `2026-10-29_spending-7-000-in-cancun-on-a-random` (clips extraits dans `clips_raw`, ids `clip_001`…`clip_004`) ; projets HyperFrames `clips/cancun_00X/` pour ne pas écraser les clips Juvon `clip_00X`. Scripts `tools/build_cancun_00X.py` sur `tools/soft.py` (qui s'appuie sur `shorts.py`) :
- `soft.build_clip(raw, name, titre, edit, spec, overlays, tones, sfx, topbar)` fait tout : bips sur les gros mots (`bleep_source`, copie de la vidéo avec le son masqué), projet, plans (`spec` = `(enveloppe, début, fin, abscisse du visage, y d'origine, échelle début, échelle fin, suivi)`), sous-titres doux (mots atténués, mot clé en or, `F***` / `SH*T` / `A**`), titres en serif `soft.title(étiquette, texte, y, durée, taille)`, fond musical `pad_calm` (musique locale originale) à −33 dB.
- Sous-titres incrustés dans la source (clips 001 et 004) : `plate-solid` (fondu noir) sous la parole ; garder l'origine y haut (≥ 600) ou un zoom ≥ 1,2 pour que le sujet reste au-dessus du fondu. Sans sous-titres incrustés : `plate-lite`.
- Visage très grand (face à la caméra) : échelle 1,0 à 1,1 ; titres à y = 30 (ou 560–610 si la tête est haute).
- Pas de flash rouge, glitch, secousse ni arrêt sur image sur un clip sentimental.

## Contrôle avant publication (cahier des charges Juvon)
- Pas d'image négative : pas d'insulte audible ni lisible (bip + masque), pas de plainte ni de critique, pas d'échec sans leçon.
- Juvon parle dans chaque clip (pas de montage musique seule), voix d'origine uniquement, pas de voix off IA.
- Juvon à l'écran ≥ 75 % (compter les plans sans lui : paysage, autre personne au premier plan) ; durée ≥ 10 s ; image nette.
- Légende et bio : voir `juvon-publish-sheet`. La mention `#ad` reste la décision de l'utilisateur.

## Pièges connus
- `animation-fill-mode: forwards` pour les mots (avec `both`, la 1re image clé s'affiche avant le délai) ; base `opacity:0` sur les éléments qui apparaissent tard.
- Les animations de **tracés SVG** (`stroke-dashoffset`, `scaleY` sur un `<path>`) ne suivent pas la timeline : animer un habillage HTML en `clip-path` (voir `hf-style-library`).
- Python 3.9 ici : pas de backslash dans une expression d'f-string (calculer la chaîne avant).
- `S.freeze_assets` (détourage u2net) a besoin de `onnxruntime` ; si les fichiers `*_freeze_cut.png` existent déjà, ne pas les régénérer.
- Le projet doit s'appeler comme le dossier `clips/<nom>` ; une variante (`clip_003b`) utilise `S.prepare_project("clip_003b", source="clip_003")`.
- Le nom de classe `cap` est pris par les sous-titres : ne pas le réutiliser pour des icônes.
- Les sons viennent de `D:\clipping-system\assets\sfx` (CC0/générés), copiés et mesurés par `S.sfx_tags`.

## Clips motivation avec B-roll (`tools/moti.py`, `tools/build_moti.py`)
- `M.Cut(raw, segs)` : segments (début son, fin son, début image) ; le premier segment peut être l'accroche prise plus loin (cold open). `cut.am(t)` convertit un temps source en temps monté.
- B-roll de Juvon : `M.broll(nom, source, t, début, fin)` (sources : vlog Cancún, `assets/broll_drive/` du Drive de la campagne, stock Pixabay `assets/broll_stock/`), recadré 1080x800 par ffmpeg, son coupé. Rester à Juvon ≥ 75 % (le stock sans lui ≤ 25 %).
- `M.bw()` : noir et blanc + grain (backdrop-filter) sur le passé ou la négativité ; `M.hook()` : accroche 2 lignes les premières secondes ; `M.kt()` : mots cinétiques.
- Source à sous-titres incrustés au milieu (lignes 725-767) : caméra ancrée en haut (`origin y = 0`), échelle ≥ 1,15.
- Voir aussi le skill `shorts-hook-retention`.

## Contrôles automatiques avant de montrer ou publier (29 oct.)
- `python tools/check_rules.py <clip> [...]` (ou sans argument pour les 10 finals, `all` pour tout) : durée ≥ 10 s, rendu à jour, fichiers présents et lisibles, mise en page (aucun texte `kt` sur la barre de titre), voix, gros mots masqués à l'écran et au son (bip au niveau de la voix), niveau −15 à −13 LUFS et crête vraie < −1 dB, Juvon à l'écran ≥ 75 %, mots négatifs à relire. Sortie 1 s'il y a un échec.
- Pour que le calcul des 75 % marche, chaque plan d'illustration porte `data-juvon="yes|partial|no"` (posé par `pro.broll` et `moti.broll`), et les plans du clip sont décrits dans `assets/broll_index.json` (rubrique `shots`) ou lus dans le suivi du visage.
- `python tools/broll_index.py car money` classe les plans de Juvon par mots-clés (Juvon visible d'abord) ; `moti.broll_id("new_car", début, fin)` pose le plan choisi. Les fichiers marqués `telecharge: false` (jet privé 384 Mo, hôtel 841 Mo, club 185 Mo, rushes 6,7 Go) demandent l'accord de l'utilisateur avant téléchargement.
- Mastering : `tools/master.py` utilise maintenant un limiteur à attaque de 5 ms et plafond 0,708 (cible −13,7 LUFS avant limiteur) ; avec 1 ms, des crêtes de voix passaient à −0,3 et −0,6 dB.
- Mastering, suite : l'encodeur AAC à 192 kb/s a recréé une crête (pro_001b : −3,0 dBTP après le limiteur, −0,9 après l'AAC). `master.py` encode maintenant à 256 kb/s, mesure le résultat et passe à des essais plus lourds (320 kb/s, sans M/S, puis plafond du limiteur abaissé) tant que la crête vraie dépasse −1,5 dBTP ; la sortie indique le réglage retenu (`aac`).
- Mise en page : `house_style.kt` remonte (puis rétrécit si besoin) les mots du haut pour laisser libre la barre de titre (y 446 à 522) ; `python tools/layout_check.py` relit la composition finale. Un bloc qui ne tient pas lève une ValueError : refaire la disposition (mots côte à côte, corps plus petit).
- Suivi des résultats : `SUIVI.csv` (à remplir 48 h après chaque post) et `python tools/suivi.py` pour classer les clips et les accroches.
