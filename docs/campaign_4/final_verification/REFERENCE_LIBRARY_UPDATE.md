# Bibliothèque de références : mise à jour du 8 nov. 2026

**Ce qui change :** deux références ajoutées, **R36 (ner.oprime)** et **R37 (eightsenses.media, deuxième reel)**.
**Ce qui ne change pas :**
- aucune référence supprimée ni remplacée ;
- R01 à R35 gardent leur numéro et leur texte.

Seul déplacement : R34 et R35 étaient rangées par erreur sous « Rejets techniques » et sont passées dans « Références fournies par l'utilisateur », sans modification de leur contenu.

**Règle d'usage :**
- la bibliothèque est cumulative : chaque campagne y puise selon le contenu de la séquence ;
- les deux nouvelles références sont des options de plus, jamais un passage obligé ;
- ne rien mettre est un choix valide.

## 1. Où vit la bibliothèque (fichiers permanents)

| Élément | Fichier | Rôle |
|---|---|---|
| Catalogue des références R01-R37 | `hyperframes-clipping/motion-library/CATALOGUE_REFERENCES.md` | fiche courte de chaque référence, preuve, classement |
| Fiches de style détaillées | `motion-library/STYLE_REF1.md`, `STYLE_REF2.md`, `STYLE_REF4.md`, `STYLE_REF5.md` | décomposition seconde par seconde, règles, ce qu'on sait faire |
| Règles de mélange et réserve | `motion-library/STYLE_MIXTE.md` | dosage Ref 1 + Ref 2, grammaire anti-formule, table « Réserve de techniques » |
| Preuves (planches, sources copiées) | `motion-library/evidence/refs/<nn>_<nom>/` | images, audio, vidéo d'origine quand elle a été fournie |
| Les 16 animations | `clipping-system/config/motions.yaml`, `src/clipper/motions/` | moteur Clipper/Juvon |
| Systèmes de caméra | `lhm-shorts/tools/camera_lhm.py`, `rawlaw-shorts/tools/compose_rl.py`, `framing_rl.py` | zoom pro, cadrage par visage |
| Techniques Raw Law | `rawlaw-shorts/tools/fx_rl.py`, `hybrid_rl.py`, `drawings_rl.py`, `noto_rl.py`, `variete_rl.py` | ce que les 15 clips utilisent réellement |

## 2. Les deux nouvelles références

### R36 · Ref 4 · ner.oprime, « typographie calme sur cartes »

- **Source :** fichier fourni le 8 nov. 2026, `Video by ner.oprime.mp4` (12,0 s, 720x1280), copié dans `motion-library/evidence/refs/36_ref4_neroprime/source_neroprime.mp4`. Présentation « avant / après » d'un montage d'extrait d'interview.
- **Description :** le montage alterne des cartes pleines (blanc ou bleu marine) et la vidéo, un mot à la fois. C'est un style sobre, éditorial, sans décor.
- **Caractéristiques visuelles :**
  - cartes blanches `#FFFFFF` et marine `#022457` ;
  - mot fort en gras bleu marine serré `#082571` ;
  - deux niveaux dans un même mot : petit mot de liaison au-dessus (« the »), ou serif italique minuscule dessous (« certainty » sous « absolute ») ;
  - petite icône grise qui illustre un mot ;
  - mots très espacés sur la carte marine ;
  - sur la vidéo, un seul mot blanc centré.
- **Mouvements et transitions :**
  - mot qui apparaît sur son instant, flou en sortie avant la coupe ;
  - texte tapé lettre par lettre ;
  - fuite de lumière orange de 1 à 2 images sur la coupe carte vers vidéo (4,93 s) ;
  - coupes sèches.
- **Timing :** un changement toutes les 0,2 à 0,6 s. Les segments de carte durent de 0,2 à 1,4 s.
- **Caméra :** aucun mouvement de caméra ; deux plans de source (profil, face plus serrée) alternés par coupes.
- **Contextes adaptés :** phrase calme, abstraite ou philosophique, conclusion posée, clip qui doit respirer après une série de clips chargés. **Pas pour** l'humour, le récit physique ou une liste d'étapes.
- **Reproduction chez nous :**
  - déjà possible : carte pleine plein écran (`variete_rl.poster`, mais en version bruyante) et serif italique (police déjà embarquée) ;
  - à construire : carte « calme » à deux niveaux (coût S), transition `fuite` (coût S), mot flou en sortie et texte tapé (CSS, coût S) ;
  - le mot centré sur la vidéo **entre en conflit** avec les sous-titres a14s_v1 que tu as validés : à ne faire que si tu changes cette règle.
- **Vidéos adaptées dans la campagne 4 :** aucune n'en a besoin aujourd'hui. Seuls candidats naturels en cas de nouvelle version : f09 (« people want certainty ») ou la chute de f04 (« because it wasn't »).
- **Fiche :** `motion-library/STYLE_REF4.md`.

### R37 · Ref 5 · eightsenses.media, deuxième reel (« Claude can't edit. It's garbage. »)

- **Source :** fichier fourni le 8 nov. 2026, `Video by eightsenses.media.mp4` (10,0 s, 1080x1920), copié dans `motion-library/evidence/refs/37_ref5_eightsenses2/source_eightsenses2.mp4`. Fausse conversation où une IA monte une vidéo « dans mon style ». La vidéo montée est en bas à gauche.
- **Description :** c'est la même famille que la Ref 2 (R34), en plus riche. Sa liste de fabrication, « Cut the pauses, Room graded, Word behind the head, Captions on words, Infographics, Sound », est exactement la nôtre.
- **Caractéristiques visuelles :**
  - mot chromé condensé derrière la tête avec trait de lumière cyan `#ABDDEC` ;
  - panneau strié sombre avec diagonale ;
  - puces de verre penchées de quelques degrés ;
  - cadran gradué avec secteur de radar autour de la personne ;
  - calendrier en verre dont les semaines se barrent d'un trait cyan ;
  - tampon « NEW LIFE » ;
  - titre vert-jaune rogné qui entre par le bas.
- **Mouvements et transitions :**
  - balayage du radar (0,3 à 1,5 s, puis 3,0 à 4,2 s) ;
  - semaines barrées une à une sur les mots (1,5 / 1,8 / 2,1 s) ;
  - tampon qui claque (4,5 s) ;
  - bascule vers une scène « écran » en perspective où la caméra recule (5,7 à 7,5 s) ;
  - titre rogné en pont entre deux scènes (8,1 s) ;
  - point lumineux qui devient une puce de statut (9,0 s).
- **Timing :** un changement visible toutes les 0,3 à 0,9 s.
- **Caméra :** avancée sur la personne (5,1 à 5,4 s) ; caméra virtuelle 3D dans la scène écran (bascule et recul).
- **Contextes adaptés :**
  - temps, cycle, répétition (radar, calendrier) ;
  - verdict (tampon) ;
  - outil, interface, étapes (scène écran) ;
  - démarrage d'une action (point qui devient une puce).
- **Reproduction chez nous :**
  - déjà là : mot chromé, panneau strié, verre, tampon, point lumineux ;
  - à construire : cadran et radar (S à M), calendrier barré (M), puces penchées (S), titre rogné (S), point qui devient une puce (S), scène écran 3D (L).
- **Vidéos adaptées dans la campagne 4 :** aucune n'en a besoin aujourd'hui. Candidats si un jour un clip le demande : f01 (« years in and years out » pour le calendrier), f08 (« repetition » pour le radar), f16 (« AI is here » pour le point qui devient une puce).
- **Fiche :** `motion-library/STYLE_REF5.md`.

## 3. Index cumulatif de toutes les références

« Chez nous » renvoie à l'outil qui reprend la technique. « Exemples adaptés » cite des clips de la campagne 4 où la technique sert, ou servirait.

### Références fournies par l'utilisateur (le style de la maison)

| ID | Nom | Source | Description et caractéristiques visuelles | Cas d'usage | Techniques associées (chez nous) | Exemples adaptés | Statut |
|---|---|---|---|---|---|---|---|
| R33 | Ref 1 · viashaan | fichier `Video_by_viashaan.mp4`, fiche `STYLE_REF1.md` | chaque groupe de mots change l'image : mots derrière la tête, monde papier crème en silhouette, ruban, cadre de suivi, chiffre géant ; grand changement toutes les 1 à 2 s | toute campagne d'interview à rythmer | `fx_rl` : papier, arc, ruban, suivi, mot derrière | a14m (iceberg, DOUBLE CHIN), f01 (parking), f15 (arc) | en service |
| R34 | Ref 2 · eightsenses.media (1er reel) | reel DfN1SHaPOVQ, fiche `STYLE_REF2.md` | sous-titres à deux niveaux, mot chromé derrière la tête, puces et cartes de verre, panneau strié à chemin de nœuds, accent cyan | chiffres, étapes, mot-titre | `hybrid_rl` : `chrome_word`, `glass_card`, `chips`, `ribbed`, `path_nodes` | f02 (carte 100-150), f06 (score), f03 (nœuds), f11 (DEVASTATION chromé) | en service, chromé limité à 1 clip sur 3 |
| R35 | Ref 3 · projet After Effects | reel DbL2b25tVqV (analyse vidIQ) | la forme du mot vient de son sens (dur, calme, précieux), couleur selon l'émotion, personnes détourées dans des décors graphiques | emphase des mots forts | `variete_rl` : tailles `gros`, `brut`, `espace` | f04 FUCKED (brut), a14m ANONYMOUS (espace), f13 I'M A DISRUPTOR (gros) | en service |
| R36 | Ref 4 · ner.oprime | fichier fourni, fiche `STYLE_REF4.md` | voir section 2 | phrase calme et abstraite | carte calme à construire | f09, f04 (si besoin) | **nouveau**, en réserve |
| R37 | Ref 5 · eightsenses.media (2e reel) | fichier fourni, fiche `STYLE_REF5.md` | voir section 2 | temps, verdict, outil | chromé, verre, tampon existants ; HUD, calendrier, scène écran à construire | f01, f08, f16 (si besoin) | **nouveau**, en réserve |

### Shorts et podcasts réels

| ID | Nom | Source | Description et caractéristiques visuelles | Cas d'usage | Techniques associées | Exemples adaptés | Statut |
|---|---|---|---|---|---|---|---|
| R01 | Screen Studio, zoom automatique | screen.studio | le cadre fonce vers la zone utile, ralentit longuement, tient, ressort pareil | punch sur un mot, détail | paliers de zoom `compose_rl`, `camera_lhm` | f12 « I'm not a smart person », f07 « don't hate the player » | appliqué |
| R02 | Diary of a CEO, pile de texte cinétique | youtube.com/shorts/k-ldMhfIuJE | mots empilés sur la poitrine en 2 ou 3 tailles, capitales pour le mot fort, serif pour le lien | phrase forte, conclusion, sujet grave | sous-titres a14s_v1, `gros`, serif limité à 2 lignes | f04 « because it wasn't », f16 « wood painted yellow » | appliqué |
| R03 | Diary of a CEO, scène d'insert sur plateau noir | même Short (5-8 s) | personnes détourées sur fond noir, barres, logos réels | — | — | — | rejeté (logos réels, droits) |
| R04 | Diary of a CEO, carte d'objet et plaque de nom | même Short (19-23 s) | polaroid incliné près du visage, plaque de nom géante | personne, objet ou lieu cité | vignette `sloth_card`, étiquettes de nom | f04 (vignette du paresseux) | appliqué |
| R05 | Diary of a CEO (Mark Cuban), deux caméras | youtube.com/shorts/fbesn7XrRGY | plan moyen, plan serré par coupe franche, écran partagé pour la question de l'hôte | tout podcast à deux caméras | cadres `split`, `split_john`, `host` | les 15 clips (question de l'hôte) | appliqué |
| R06 | Diary of a CEO, « interview mistake » | youtube.com/shorts/Eisgc6cyBRQ | presque rien : profil, plan fixe, bloc de titre | contre-exemple | — | — | rejeté comme technique, gardé comme repère |
| R07 | Hormozi, « 6 Sales Fixes » | youtube.com/shorts/QC1yYIYQVhI | aucun changement de cadre, petits schémas au trait fin devant les mains | chiffres, durées, comparaisons, étapes | scènes de `drawings_rl` | f09 (clics, bocal), f10 (cubes) | appliqué |
| R08 | Ali Abdaal, tableau persistant | youtube.com/shorts/AMZ0uEmXXAk | trois colonnes fixes en haut, chaque élément cité les rejoint | liste racontée sur la durée | presse-papiers, cartes A/B/C | f11 | appliqué en partie |
| R09 | Colin and Samir, Instagram 2027 | youtube.com/shorts/qgEGgPlpD80 | bloc de titre jaune, sous-titres d'un mot, plans fixes | contre-exemple | — | — | rejeté comme technique |
| R10 | Vox, carte et bloc de nom | youtube.com/shorts/_D7cWaUoERw | carte qui plonge par étapes, bloc jaune lisible | lieu | — | — | rejeté (carte) |

### Exemples et composants HyperFrames

| ID | Nom | Source | Description et caractéristiques visuelles | Cas d'usage | Techniques associées | Exemples adaptés | Statut |
|---|---|---|---|---|---|---|---|
| R11 | Texte derrière la tête, carte sur la poitrine | HyperFrames, examples (aiwithsachi) | titre géant derrière la personne détourée | accroche forte | `chrome_word`, `variete_rl.giant` | a14m, f06, f12, f16 (ouvertures) | appliqué |
| R12 | Alternance personne / carte plein écran | HyperFrames, clone Ali Abdaal | personne, carte 3 s, et ainsi de suite | — | — | — | rejeté |
| R13 | Écran partagé avec décor animé | HyperFrames, mattfarmerai | — | — | — | — | rejeté |
| R14 | Camera Punch-In | catalogue HyperFrames `yt-camera-move` | +11 %, courbe cubique, voile sur les bords | punch d'insistance | paliers 1,07 / 1,14 | tous | référence de réglage |
| R15 | Whip Pan Cut | catalogue `whip-pan-cut` | A sort sur le côté, B entre à la même vitesse | changement de sujet ou de personne | non utilisé | f16 (question de l'hôte vers la réponse), si besoin | disponible |
| R16 | Camera Shake | catalogue `camera-shake` | secousse | — | tremblement réservé au mot `brut` | — | rejeté pour les podcasts |
| R17 | Vox Annotate | catalogue `vox-annotate` | trait à la main qui entoure, fil, petite note | préciser, pointer | `fige` + feutre, style `barre` | f08 (cercle), f02 (« mill » barré), f12 (« not smart ») | appliqué |
| R18 | Background Emphasis Type | catalogue `mk-emphasis-type` | mot géant peu contrasté qui dérive derrière le sujet | passage long et calme | non utilisé | f03 (récit), si besoin | disponible |
| R19 | Feathered Spotlight | catalogue `yt-feather-highlight` | assombrit tout sauf une ellipse qui glisse | désigner qui réagit sur un plan large | non utilisé | réaction de l'hôte sur plan large | disponible |
| R20 | Text Match Cut | catalogue | — | — | — | — | rejeté |
| R21 | Focus Rack | catalogue | — | — | — | — | rejeté |
| R22 | Règles de mouvement HyperFrames | hyperframes prompting/motion | ce qui arrive s'arrête et tient ; la caméra va quelque part | grille de relecture | appliquées dans toutes les animations | tous | appliqué |
| R23 | Flou de mouvement | guide motion-blur | obturateur 240° | mouvements rapides | non utilisé | — | disponible |

### Transitions et systèmes de mouvement

| ID | Nom | Source | Description | Cas d'usage | Techniques associées | Exemples adaptés | Statut |
|---|---|---|---|---|---|---|---|
| R24 | Remotion, zoom blur et cross zoom | remotion.dev | transitions par zoom flouté | changement de scène | `iris`, `poussee`, `flash`, `coupe`, `balayage` (`variete_rl`) | f04 (iris), f12 (flash) | appliqué sous une autre forme |
| R25 | IBM Carbon, productif et expressif | carbondesignsystem.com | deux familles de mouvement : discret courant, expressif rare | dosage | grammaire anti-formule, chromé rare | tous | appliqué |
| R26 | Material 3, courbes accentuées | m3.material.io | décélération `cubic-bezier(0.05, 0.7, 0.1, 1.0)` | courbes | courbes CSS des entrées de mots | tous | appliqué |
| R27 | Langage de caméra au cinéma | nofilmschool, indep. | poussée lente pour un moment intérieur, recul qui révèle | moment intime, révélation | dérive lente `DRIFT 2,5 %`, paliers | f03 (« go »), f15 (« purpose of life ») | appliqué |
| R28 | Google AutoFlip | research.google | un mode par plan : fixe, panoramique, suivi | cadrage | `framing_rl` (cadres fixes par plan) | tous | appliqué |
| R29 | Unity Cinemachine | docs.unity3d.com | zone morte et zone souple | suivi de tête | `camera_lhm.head_follow` | — (Raw Law en cadres fixes) | disponible |

### Rejets techniques (gardés pour mémoire)

| ID | Nom | Source | Pourquoi rejeté |
|---|---|---|---|
| R30 | DepthFlow, parallaxe | github.com/BrokenSource/DepthFlow | licence AGPL ou commerciale, faux sur un visage en mouvement |
| R31 | Ordinary Folk, showreel | ordinaryfolk.co | hors format podcast |
| R32 | Submagic, démo | submagic.co | sous-titres génériques, contraire au style recherché |

## 4. Les 16 animations (moteur Clipper/Juvon)

Elles ne participent pas aux masters de la campagne 4 : Raw Law a son propre moteur HyperFrames. Elles restent dans la bibliothèque, avec la décision du 5 nov. (`motion-library/RAPPORT_2026-11-05.md`).

| Animation | Ce qu'elle fait | Décision du 5 nov. | Équivalent Raw Law | Quand la choisir |
|---|---|---|---|---|
| Digital Zoom | zoom avec glitch et lignes d'écran | garder, réserver à l'humour | — | gag, très rare |
| Zoom-Through | traversée floutée 0,26 + 0,34 s | garder tel quel | transition `poussee` / `iris` | changement de scène net |
| Pull-Back Reveal | recul qui révèle | garder, usage à préciser | écran partagé natif | révéler l'hôte sur le plan large |
| Checklist | liste à cocher sur panneau | garder, version sans panneau à faire | presse-papiers (f11) | étapes cochées |
| Chart Grow | barres qui montent | garder, version poitrine à faire | clics et barres (f09) | chiffre en progression |
| Headline Wipe | titre balayé | ajuster (pas de rebond) | affiche `poster` | titre de section |
| Doodle Boil | trait à la main qui vibre | garder | feutre, `barre`, cercle | annotation |
| Phone Mockup | maquette de téléphone | geler | silhouette derrière l'écran (a14m) | — |
| Glass Type | texte sur verre | à compléter en premier | `glass_card`, `chips` | chiffre, mot-titre |
| Orbit | éléments en orbite | geler | — | — |
| UI World | fausse interface flottante | geler | scène écran R37 (à construire) | — |
| Cover Story | couverture de magazine | garder, à finir | — | portrait, titre éditorial |
| Paper Cut | papier découpé | garder tel quel | style `decoupe` | collage, gros titre |
| Frame Break | la personne sort du cadre | garder, tester sur Raw Law | — | moment fort, une fois par clip |
| Green Screen | fond remplacé | garder, usage rare | monde papier | décor sous licence |
| Couch Wall | texte derrière la personne | garder, version accroche | mot derrière la tête | accroche |

## 5. Les systèmes de zoom et de caméra

| Système | Où | Réglages | Utilisé par |
|---|---|---|---|
| Zoom pro LHM | `lhm-shorts/tools/camera_lhm.py` | origine au-dessus des yeux (540, 240), échelle max 1,24, courbes `ease` et `ease_out`, coups de zoom sur les temps forts, suivi de tête, flou à la coupe | campagne LHM ; pas les masters Raw Law (rapport du 5 nov.) |
| Caméra Raw Law | `rawlaw-shorts/tools/compose_rl.py` | paliers 1,00 / 1,07 / 1,14, dérive lente 2,5 %, zoom source max 2,0, coups `punch`, `poussee`, `humour` par ligne de carte | les 15 masters |
| Cadrage Raw Law | `rawlaw-shorts/tools/framing_rl.py` | visages YuNet, cadres `solo_cu`, `solo_ms`, `john`, `split`, `split_john`, `host`, plan tenu 1,9 s au plus | les 15 masters |

## 6. Techniques développées dans le projet (réutilisables)

- **Mondes et scènes (Ref 1)** : monde papier crème, silhouettes, arc de mots, ruban, cadre de suivi, chemin lumineux autour de la personne.
- **Verre et panneaux (Ref 2)** : mot chromé (teintes or, rouge), carte de verre avec courbe, puces, bulles de conversation, panneau strié, chemin de nœuds, grille de points.
- **Scènes dessinées** (`drawings_rl.py`) :
  - quotidien : parking plein et vide, église et semaine, voleur, banque, boucle et donuts, bocal (plein, bloqué, vide), cubes de sucre, assiette ;
  - schémas : chemins ramifiés, clics et barres, presse-papiers et cartes A/B/C, livre, recherche, réseau ;
  - images : balances (risque et chance, jeunesse), montagne de la ruée vers l'or, lingot en bois, terrain de basket et éclair.
- **Animations ouvertes Noto** (CC BY 4.0, attribution obligatoire) : paresseux, lion et couronne, poisson et canne, cœurs de la famille, fourmis, éclair, coches et croix, pièces.
- **Grammaire anti-formule** (`variete_rl.py`) :
  - mots géants : contour, aplat, feutre, découpe, tampon, barre ;
  - autres éléments : affiche plein écran, image figée annotée, mot posé sur l'image ;
  - tailles de sous-titre `gros`, `brut`, `espace` ;
  - transitions `balayage`, `coupe`, `poussee`, `iris`, `flash` ;
  - une couleur d'accent par clip ;
  - contrôle `check_variete_rl.py`.

## 7. Guide de sélection selon le contenu (règle fondamentale)

Le choix part de la séquence, jamais de la bibliothèque. Avant chaque effet : « qu'est-ce que la séquence dit, et l'image doit-elle l'aider ? » Le skill `choisir-motion` applique déjà cette logique, passage par passage, avec l'option « rien ».

| Ce que dit la séquence | Choix possibles (par ordre de préférence) | Exemple dans la campagne 4 |
|---|---|---|
| Une explication, un mécanisme | schéma ou scène dessinée (R07, `drawings_rl`), carte de verre si un chiffre | f09 bocal, f10 cubes de sucre, f08 banque |
| Une phrase importante | palier de zoom (R01, R14), une ligne d'emphase, mot derrière la tête si c'est le titre du moment | f12 « I'm not a smart person », a14m MONEY |
| Une révélation, une chute | transition marquée (flash, iris, coupe sèche), tampon, rappel de l'ouverture | f04 affiche en négatif, f08 cercle rappelé |
| Une réaction de l'hôte | cadre serré sur l'hôte (cadre `host`), tampon court sur la réaction | f12 « Bullshit » |
| Un récit, un souvenir | scènes simples, peu de texte, poussée lente (R27) | f03 la messe du mercredi |
| Une énumération, des étapes | chemin de nœuds, presse-papiers, cartes A/B/C | f03 nœuds, f11 liste |
| Une phrase calme ou abstraite | aucune animation, ou carte calme (R36), ou mot de fond peu contrasté (R18) | f09 ouverture caméra seule |
| Un passage déjà clair à l'oral | **rien** : sous-titres seuls | f15 ouverture, nombreuses lignes `cap` dans tous les clips |

Garde-fous :
- jamais un effet parce qu'il existe ;
- jamais une référence parce qu'elle vient d'arriver ;
- deux clips voisins n'ouvrent jamais pareil ;
- au plus 2 lignes en serif par clip ;
- chromé dans 1 clip sur 3 au plus.

## 8. Ajouter une référence (procédure)

1. Copier la source dans `motion-library/evidence/refs/<nn>_<nom>/`, avec des planches à 0,2-0,3 s de la partie utile.
2. Écrire `STYLE_REF<n>.md` : tableau seconde par seconde, règles, colonnes « déjà chez nous » et « à construire ».
3. Ajouter l'entrée R<n> au catalogue, dans la bonne section, sans toucher aux autres.
4. Ajouter une ligne à la table « Réserve de techniques » de `STYLE_MIXTE.md`.
5. Ne construire une technique que lorsqu'un clip la demande.
