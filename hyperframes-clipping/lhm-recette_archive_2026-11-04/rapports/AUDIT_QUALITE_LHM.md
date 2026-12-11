# Audit qualité : Shorts « Let Him Mansplain » (campagne 3)

Objectif : passer de 6-6,5/10 à 8,5-9/10 sans refonte du pipeline et **sans toucher à la typographie** (police, tailles,
couleurs, positions, marges, animations des sous-titres, accroche, pastille, cartouches).

Périmètre : les 19 clips de l'épisode 1 (`finals_lhm/`), le code `tools/build_lhm.py`, `sfx_lhm.py`, `reframe_lhm.py`,
`shots_lhm.py`, les journaux de rendu et de contrôle. Mesures faites par des scripts en lecture seule (rien n'a été modifié).
Limite : je ne regarde pas la vidéo en continu et je n'écoute pas. Les notes s'appuient sur des images extraites, des
minutages et des mesures audio. Les sons doivent être validés à l'oreille.

## 1. Ce qui fonctionne déjà (à garder)

- Typographie de marque validée (contrainte de campagne, hors notation).
- Cartouches de nom posés quand la personne est vraiment à l'écran.
- Hésitations et répétitions coupées (9,2 coupes par minute), voix à -14 LUFS (de -14,2 à -14,7 sur les 19).
- Visage bien centré dans les plans recadrés : 94 à 100 % des images à moins de 120 px du centre (mesure sur 01a, 01i,
  01k1 et 01r). Aucun front ni menton coupé, même au zoom maximal de 1,22.
- Bruitages toujours sous la voix : la marge mesurée sur le rendu réel va de 6,0 à 11,1 dB.

## 2. Diagnostic : pourquoi les clips plafonnent autour de 6/10

### A. Zooms et cadrage (note estimée 5,5/10)
1. **Zoom mécanique.** 88 zooms de coupe (7,2 par minute) alternent 1,00 et 1,07 à chaque coupe, quel que soit le
   contenu. 21 d'entre eux tombent sur un changement de caméra, ce qui fait deux changements de cadre au même instant.
   La part du temps en cadre serré varie de 0 % (01j) à 97 % (01o).
2. **La même recette dans les 19 clips.** Le zoom sur un mot fort a toujours la même courbe (1,10) et tous les clips
   finissent par la même poussée de 5 % sur 6 s : c'est prévisible d'un clip à l'autre.
3. **Cadrage trop large.** Le recadrage garde la hauteur entière (608×1080 → 1080×1920) : le haut du crâne est à environ
   170 px du bord et la jupe ou les genoux remplissent le tiers bas. Il n'y a jamais de plan rapproché poitrine, et donc
   aucune alternance entre plan rapproché et plan moyen.
4. **Plans fixes très longs.** 01k1 est un seul plan de 41 s et 01r un seul plan de 38 s : le seul mouvement vient des
   coupes. Il n'y a aucun mouvement latéral ni aucun traitement des réactions.
5. **Flashs de 2 à 3 images.** Un plan de l'autre personne apparaît 0,1 s entre deux coupes : 01d à 7,5 s, 01e à 0,0 s,
   01g à 5,3 s, 33,2 s et 42,9 s. C'est visible à l'image (`review/audit/microplans.jpg`).
6. **Plans larges en bandeau sur fond flou.** 01e (9,1 s), 01f (10,2 s) et 01g (6,9 s, en ouverture). L'image devient petite
   au moment même où le clip devrait accrocher.

### B. Sound design (note estimée 5/10)
1. **Trop de sons, trop mécaniques.** 10,6 sons par minute, dont des glissés sur les zooms de coupe : le son attire
   l'attention sur une coupe qui devrait passer inaperçue.
2. **Aucun lien avec le contenu.** Les passages drôles (01e, 01n, 01o) et graves (01i, 01r) reçoivent la même palette.
   Il n'y a ni montée avant une révélation, ni son de réaction ou d'humour.
3. **Signature répétée.** La même fin (houle puis tintement) clôt les 19 clips, donc toute la page sonne pareil.
4. **Niveau probablement trop bas.** Les sons sont 6 à 11 dB sous la voix locale ; après mastering, leurs crêtes sont
   à environ -15 à -23 dBFS pour une voix à -3. Sur un haut-parleur de téléphone, ils sont sans doute à peine audibles
   (à vérifier à l'oreille).

### C. Accroche et structure (note estimée 6/10)
1. **Ouverture à froid répétée trop tôt.** La même phrase revient 3,3 s plus tard dans 01a, 4,4 s dans 01h, 4,7 s dans
   01f et 7,4 s dans 01e : le spectateur l'entend deux fois coup sur coup.
2. **Textes d'accroche rédigés, pas prononcés.** « Nobody sees the hard part », « His honest answer » ou « Lily Kate's
   theory » sont des titres que j'ai écrits. Ta nouvelle règle demande uniquement des paroles réellement prononcées.
3. **Fins coupées.** 01f coupe « 5% », le mot clé du clip. 01g coupe « works ». 01b, 01e et 01p laissent entendre le
   début du mot suivant (« and », « But », « so »). 01h et 01o perdent les 30 à 90 dernières millisecondes.
4. **Débuts au milieu d'une pensée.** 01n commence par « really a here today… », 01p par « not people get caught up… »,
   01k2 par « If since women… » et 01h par « because in country dancing… ».
5. **Aucun moment fort construit.** 1 à 3 zooms sur des mots choisis à la main, sans montée vers la chute ni respiration
   après.

### D. Rythme et fluidité (note estimée 6,5/10)
Le rythme des coupes est bon, mais les flashs, les clips en plan unique et l'absence de respiration (aucun dézoom
après un passage intense) le cassent. Les coupes du son ne sont pas calées sur les changements de caméra.

### E. Images et motions (note estimée 4,5-5/10)
Aucune motion, aucun graphisme et aucun B-roll dans les 19 clips : les mots géants ont été retirés et rien ne les remplace.
Pourtant, des chiffres et des concepts dits à voix haute s'y prêtent (01f « top 5% / 95% », 01i « 85% / 15% »,
01g « $130,000 », 01c « the gas station test »). Les 16 motions disponibles ne servent pas.

### F. Cohérence (note estimée 7,5/10)
L'identité est constante : typographie, cartouches, carte de fin, niveau sonore. Ce qui pèse, c'est la monotonie
d'un clip à l'autre (même recette de caméra, même fin sonore).

### Note actuelle estimée

| Critère | Poids | Note | Raison principale |
|---|---|---|---|
| Zooms et cadrages | 20 % | 5,5 | mécanique, plan trop large, flashs, plans fixes très longs |
| Sound design et synchronisation | 20 % | 5,0 | sons mécaniques, sans lien avec le contenu, signature répétée |
| Accroche et structure | 20 % | 6,0 | répétitions, fins coupées, débuts au milieu d'une phrase |
| Rythme et fluidité | 15 % | 6,5 | coupes bonnes, flashs et monotonie |
| Images et motions | 15 % | 4,5 | aucune |
| Cohérence | 10 % | 7,5 | identité constante |
| **Total pondéré** | | **≈ 5,7** | cohérent avec ton estimation de 6-6,5 |

Défauts par clip (preuves : `review/audit/`, `review/lhm_finals_sheet.jpg`, `review/sfx/`) :

| Clip | Défauts mesurés |
|---|---|
| 01a | phrase d'ouverture répétée 3,3 s après |
| 01b | fragment « and » à la fin |
| 01c | correct (3 zooms forts, 6 sons) |
| 01d | flash de 0,08 s à 7,5 s, 11 zooms de coupe |
| 01e | ouverture répétée 7,4 s après, flash à 0 s, 9,1 s de plan large, fragment « But » |
| 01f | ouverture répétée 4,7 s après, 10,2 s de plan large, fin coupée sur « 5% » |
| 01g | s'ouvre sur un plan large, 3 flashs, fin coupée sur « works » |
| 01h | ouverture répétée 4,4 s après, commence par « because » |
| 01i | correct sur la structure, sons mécaniques |
| 01j | aucun zoom de coupe (0 % de cadre serré), 5 plans en 50 s |
| 01k1 | un seul plan de 41 s, 13 zooms de coupe |
| 01k2 | commence par « If since » |
| 01l, 01m, 01q | corrects sur la structure, recette de caméra identique aux autres |
| 01n | commence au milieu d'une phrase |
| 01o | cadre serré 97 % du temps |
| 01p | commence par « not », fragment « so » à la fin |
| 01r | un seul plan de 38 s |

## 3. Plan d'amélioration (même pipeline)

Chaîne inchangée : recadrage → plans → `build_lhm.py` (décisions en Python) → rendu HyperFrames → mastering → contrôle.
La nouveauté est une **carte des moments** par clip qui pilote ensemble la caméra, les sons et la structure.

1. **Carte des moments** (nouveau `tools/beats_lhm.py`, données dans `CLIPS`) : fins de phrase, questions, affirmations
   fortes (avec une intensité de 1 à 3), chute, humour, réactions (plan de la personne qui écoute pendant que l'autre parle,
   déduit de `shots_lhm`), silences. Les choix éditoriaux restent annotés à la main dans `CLIPS`, comme aujourd'hui.
2. **Grammaire de caméra** (remplace `card_camera` et `jump_cuts` dans `build_lhm.py`, sans nouveau moteur :
   `S.Camera` sait déjà faire `tx`, `follow` et `ty`) :
   - deux cadres de base, plan moyen (1,00) et plan rapproché (environ 1,15, centré sur la tête suivie à 4 images/s) ;
     le cadre change avec la caméra source et le sens, pas à chaque coupe ;
   - affirmation forte : poussée lente (1,00 → 1,06) jusqu'à la chute, petit punch sur le mot, puis dézoom pour respirer ;
   - réaction : micro-zoom de 1,00 à 1,04 sur la durée du plan ;
   - zoom de coupe seulement sur une coupe à l'intérieur d'un même plan (67 sur 88), jamais sur un changement de caméra ;
   - plan de plus de 8 s : léger glissement latéral (± 25 px, 3 px/s au plus) ou recentrage si la tête bouge ;
   - garde-fou visage : à chaque image clé, front, menton et joues restent dans le cadre, sinon l'échelle est réduite ;
   - plus de poussée finale systématique : seulement si la fin est une chute.
3. **Flashs supprimés** (`segments` et `cut_video`) : la coupe du son est calée sur le changement de caméra s'il est
   à moins de 0,25 s et dans un creux ; sinon la dernière image du plan précédent tient les 2 ou 3 images du flash.
4. **Plans larges** : sur le prototype, comparer le bandeau actuel à un recadrage 608×1080 sur la personne qui parle
   dans le plan large, avec une poussée lente.
5. **Structure** :
   - contrôle automatique des bords : début sur un début de phrase, fin après une phrase complète plus 0,15 s, aucun
     fragment du mot suivant, aucun mot clé coupé ;
   - ouverture à froid seulement si la phrase est complète, dure au plus 4 s et ne revient pas avant 8 s ; sinon, pas
     d'ouverture à froid ;
   - texte d'accroche fait de paroles prononcées (la phrase d'ouverture ou une question du clip), dans **le même style
     typographique** ;
   - corrections ciblées : fins de 01f, 01g, 01b, 01e et 01p ; débuts de 01n, 01p, 01k2 et 01h ; ouvertures de 01a,
     01e, 01f et 01h.
6. **Sound design contextuel** (`sfx_lhm.py`) :
   - les sons partent de la carte des moments, plus des coupes : transition de l'ouverture à froid, impact doux ou basse
     discrète selon l'intensité, montée courte seulement avant une vraie révélation, pop ou scratch court seulement sur un
     moment drôle, plus rien sur les zooms de coupe ;
   - 3 à 6 sons par clip, jamais deux en moins de 2 s, aucun fichier deux fois dans un clip (variantes à part) ;
   - fin variée ou muette selon le clip ;
   - niveaux réglés par rapport aux crêtes de la voix locale (accents environ 12 dB dessous, posés dans les micro-pauses de
     plus de 120 ms), contrôle des 6 dB conservé ;
   - nouveaux sons fabriqués à partir de la bibliothèque, sans téléchargement (basse courte tirée de `boom_low`, impact de
     révélation en couches, montée raccourcie). Tout téléchargement se fera seulement avec ton accord, fichier par fichier.
7. **Motions** (facultatif, au plus 1 par clip) : un chiffre ou un concept dit à voix haute (01f, 01i, 01g, 01c), dans la
   **même police et les mêmes couleurs** que les sous-titres, au-dessus d'eux, rendu par HyperFrames. Je compare le
   temps de rendu avant de l'adopter.
8. **Notation** (nouveau `tools/score_lhm.py`) : la grille ci-dessus, avec des repères mesurés par critère (cadence des
   zooms, flashs, bords des phrases, répétition de l'ouverture, nombre et niveau des sons, monotonie) et des images aux
   moments clés. La note d'un critère ne dépasse 8 qu'après ta validation à l'œil et à l'oreille : les contrôles qui passent
   ne valent jamais 9 à eux seuls.

## 4. Prototype proposé : 01f (« top 5% », 54 s)

Il réunit presque tous les défauts : 10 s de plan large, ouverture répétée 4,7 s après, fin coupée sur « 5% », chiffres
dits à voix haute, deux personnes, réactions. Je livrerais :
- v1 (actuelle) et v2 améliorée, sur les mêmes sources ;
- une vidéo côte à côte et des planches aux mêmes instants ;
- le tableau des sons (avant / après) ;
- les deux notations avec les preuves.

Rien n'est étendu aux 18 autres clips avant ta validation.

## 5. Risques

- **Netteté** : le plan rapproché agrandit la source environ 2 fois. Test d'une netteté légère au recadrage sur le
  prototype ; si l'image se dégrade, le plan rapproché reste à 1,10.
- **Trop de mouvement** : budgets par clip et notation ; un seul mouvement important à la fois.
- **Niveau des sons** : je ne peux pas écouter. Le prototype te sera soumis avec deux niveaux (A/B).
- **Accroches** : retirer une ouverture à froid peut affaiblir un clip ; la décision se fait clip par clip.
- **Temps** : environ 4 min de rendu par clip, environ 1 h 30 pour redéployer les 19.
- **Autres campagnes** : aucun changement hors de `lhm-shorts/` (`shorts.py` y est une copie locale) ; pas de changement des
  mécanismes de score de `clipping-system`.

## 6. Fichiers concernés

| Fichier | Changement |
|---|---|
| `tools/build_lhm.py` | carte des moments dans `CLIPS`, grammaire de caméra, contrôle des bords, flashs, accroches parlées |
| `tools/beats_lhm.py` (nouveau) | détection des moments (phrases, questions, réactions, silences) |
| `tools/sfx_lhm.py` | rôles contextuels, budgets, niveaux sur les crêtes, fin variée |
| `tools/score_lhm.py` (nouveau) | grille de notation et rapport par clip |
| `tools/reframe_lhm.py` | export des positions de tête ; netteté légère (si validée) |
| `tools/qa_sfx_lhm.py` | adapté aux nouveaux rôles |
| **Inchangés** | `LHM_CSS` (typographie), polices, couleurs, positions ; les autres campagnes |
