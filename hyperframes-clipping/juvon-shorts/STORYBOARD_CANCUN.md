---
format: 1080x1920
duration: "29 s, 37 s, 20 s, 21 s"
message: "Les 4 clips Cancún remontés avec les 16 styles du catalogue, au rythme de la parole, sans habillage générique"
source: D:\clipping-system\projects\2026-10-29_spending-7-000-in-cancun-on-a-random\clips_raw
mode: collaborative
---

## Décisions

- **Les 16 styles** viennent de `D:\clipping-system\config\motions.yaml` (tous `verified` dans le pipeline Python). Gabarits
  HyperFrames existants : `D:\clipping-system\src\clipper\motions\*.html` (13) ; les 3 styles à détourage (Frame Break,
  Green Screen, Couch Wall) utilisent le modèle u2net du `.venv` de clipper (onnxruntime présent), en vidéo transparente.
- **Retiré (habillage générique)** : phrases de barre du haut inventées, cartes « citation » en serif identiques sur
  chaque clip, fond musical synthétisé `pad_calm`, fondu noir sur un quart de l'image.
- **Gardé** : cadre jj15, texte affiché = mots prononcés, gros mots bipés et masqués, visage jamais couvert, un seul
  graphisme à la fois, sons CC0 liés à chaque style (rôles de `motions.yaml`), pas de musique sauf piste libre fournie.
- **Rythme** : un évènement visuel toutes les 2 s environ (punch-in sur le mot appuyé, style, coupe), un grand changement
  toutes les 4 à 8 s ; respirations coupées.
- **B-roll** : uniquement des plans de la vidéo de Juvon (villa, ferry, plage), son coupé, 25 % maximum par clip.
- **Temps** : montés (après coupes), en secondes.

## Mots à vérifier à l'oreille (Whisper)

- 003 : « All from **places** YouTube » est probablement « faceless YouTube ».
- 004 : « I go in **ground** mode » est probablement « grind mode ».
Les sous-titres actuels affichent la transcription ; à corriger seulement après confirmation.

## Cancún 001 — « Believing in myself » (29,3 s)

| Temps | Parole | Style |
|---|---|---|
| 0,0–4,7 | « moments like this make you really stop and think » | **Pull-Back Reveal** : serré sur la vue, recul jusqu'à lui à la fenêtre |
| 4,7 | changement de plan | **Zoom-Through Cut** vers la terrasse |
| 5,8–6,9 | « came from believing in myself » | **Headline Wipe** « BELIEVING IN MYSELF » |
| 7,1–8,6 | « just look at this view » | **Doodle Boil** : flèche et cercle tracés sur la vue |
| 8,8–12,2 | « you can achieve anything in the world… » | **Glass Type** : la phrase en cascade sur verre givré, au-dessus de la mer |
| 14,2–15,7 | « what nobody else thinks at all » | **Couch Wall** : « WHAT NOBODY ELSE THINKS » derrière lui, sur l'eau |
| 18,9 | « you lost immediately » | **Digital Zoom** |
| 20,0–21,9 | « no matter if the whole world go against you » | **Frame Break** : il sort du cadre par la barre du haut |
| 24,9–29,3 | « you just gotta grind… every single day » | punch-ins sur « grind », puis **Paper Cut** « EVERY SINGLE DAY » |

## Cancún 002 — « The first one » (37,1 s)

| Temps | Parole | Style |
|---|---|---|
| 0,0–2,0 | « I'm such a nerd to this YouTube SH*T » | **Couch Wall** : « NERD » sur le siège derrière lui |
| 3,8–8,5 | « let's check on one of the channels… mandatory, need, ASAP » | **Phone Mockup** côté opposé au visage ; « MANDATORY / NEED / ASAP » arrivent en messages |
| 8,8–12,5 | « my guy just hit me back, got a big project coming » | **UI World** : carte « MY GUY JUST HIT ME BACK » |
| 15,3 | « take over the internet » | **Digital Zoom** |
| 16,3–19,2 | « I was the first one to launch an AI avatar YouTube channel » | **Headline Wipe** « THE FIRST ONE » |
| 19,2–25,0 | « the 425k in 100 days » | **Chart Grow** : compteur jusqu'à 425K sur une barre « 100 DAYS » |
| 25,1 | changement de plan | **Zoom-Through Cut** |
| 25,0–31,9 | « great projects, great money, great things » | **Orbit** : 3 pastilles qui basculent sur chaque mot |
| 31,9–37,1 | « you gotta think further… what's next » | **Cover Story** : couverture « WHAT'S NEXT? », accroches « THE FIRST ONE », « 425K IN 100 DAYS » |

## Cancún 003 — « On accident » (20,5 s)

| Temps | Parole | Style |
|---|---|---|
| 0,1–1,8 | « we don't get here on accident » | **Couch Wall** : « ON ACCIDENT » sur le mur du jardin |
| 2,0–5,6 | « all from [faceless?] YouTube… really breathe that SH*T » | **Green Screen** : lui détouré devant un plan de la villa tiré de la vidéo |
| 5,8–9,1 | « having fun and I'm working the whole time » | **Checklist** : « HAVING FUN ✓ », « WORKING THE WHOLE TIME ✓ » |
| 11,1–11,7 | « work, work » | **Frame Break** |
| 13,6–18,1 | « get back to my computer… just strategizing » | punch-ins, **Doodle Boil** sous « STRATEGIZING » |
| 18,4–20,5 | « more channels, more money » | **Headline Wipe** « MORE CHANNELS, MORE MONEY » |

## Cancún 004 — « For generations » (21,1 s)

| Temps | Parole | Style |
|---|---|---|
| 0,1–4,7 | « literally cut everybody off… don't talk to them » | punch-ins seulement (passage sensible, pas mis en avant) |
| 5,1–7,8 | « for 90 days, go as hard as you can » | **Chart Grow** : compteur jusqu'à 90 « DAYS » |
| 8,1–10,9 | « monk mode, grind mode » | **Glass Type** « MONK MODE / GRIND MODE » |
| 11,0 | changement de plan | **Zoom-Through Cut** |
| 10,9–15,1 | « not financial freedom for me, I already achieved that » | **Doodle Boil** : « FOR ME » barré à la main, coche sur « ACHIEVED » |
| 15,2–17,5 | « financial freedom for my son's son » | **Headline Wipe** « MY SON'S SON » |
| 18,2–21,1 | « take care of my family for generations » | **Pull-Back Reveal** sur la scène des danseurs, puis **Paper Cut** « FOR GENERATIONS » |

Les 16 styles sont couverts : Digital Zoom, Zoom-Through Cut, Pull-Back Reveal, Checklist, Chart Grow, Headline Wipe,
Doodle Boil, Phone Mockup, Glass Type, Orbit, UI World, Cover Story, Paper Cut, Frame Break, Green Screen, Couch Wall.

## Style ajouté : Kinetic Type

Nouveau style relevé sur un Reel de pub IA (captures de l'utilisateur, 29 oct.), disponible dans `tools/shorts.py` (`ktype`, `arc_text`, `tile`, `ribbon`, `micro`, `mosaic`, `KINETIC_STYLE`). Il peut remplacer l'habillage Headline Wipe / Glass Type sur les passages à fort rythme.

## Statut

Construit le 29 oct. après « créer les meilleurs clips comme un pro » : `tools/build_pro_001.py` à `build_pro_004.py`,
projets `clips/pro_00X`. Écarts avec la planche :
- 001 : ouverture sur le drone (3,3 s, Juvon hors cadre au début de la source), autocollant détouré de Juvon sur le plan
  de la vue, Frame Break déplacé sur « anybody else think, you lost » (la caméra d'origine quitte Juvon ensuite).
- 004 : « 90 days » en Kinetic Type au lieu de Chart Grow (déjà utilisé dans 002).
- Pas de musique : voix et sons de la bibliothèque seulement.
