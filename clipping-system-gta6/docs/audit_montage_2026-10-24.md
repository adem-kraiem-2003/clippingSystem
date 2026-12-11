# Audit du montage, des motions et du sound design (24 oct. 2026)

Périmètre : les 10 aperçus montés avec motions, soit les 8 clips Juvon (`2026-10-20_spending-9-700-in-72-hours-in-2`),
Speed clip_007 et Trae clip_011. Sky Bri n'est pas utilisé.

Tout ce qui suit a été vérifié dans le code, dans les plans de rendu (`edit/*.render.json`), dans les rapports QC et
dans les images des aperçus. Une image prise au milieu de chaque motion et de chaque image est dans
`docs/audit_2026-10-24/images_et_motions_1.jpg` et `_2.jpg`. Ce qui est dit sous chaque événement est dans
`usage_par_clip.txt`. La suite de tests est verte : 617 réussis, 1 désélectionné (lent).

---

## Étape 1. Ce qui fonctionne vraiment

| Fonction | Code | Tests | Vu dans un rendu réel |
|---|---|---|---|
| Catalogue `config/motions.yaml`, validation, chaîne de replis | oui | oui | sans objet |
| Ordonnanceur (densité, délais, conflits, prolongation, une principale + un accent) | oui | oui | oui (10 clips) |
| Gabarits HyperFrames → WebM alpha, cache par hash | oui | binaire simulé seulement | oui (9 types) |
| Composition alpha, demi-bande, courbes de caméra, glitch, flou | oui | oui | oui |
| Placement `on_face` à partir du suivi du visage | oui | oui | oui (doodles, orbite) |
| SFX par rôle, rotation, `impact_s`, budget séparé pour les motions | oui | oui | oui (39 sons joués) |
| Protection de la voix (effets plafonnés à voix −6 dB) et QC de masquage | oui | oui | oui (0 échec) |
| Timeline unifiée `edit/<clip>.timeline.json/.md` | oui | oui | oui |
| Détection des passages (`clipper edit beats`) | oui | oui | utilisée, mais bruitée (voir 2.4) |
| Maquettes `clipper motion mockups` | oui | oui | oui (13 maquettes) |
| Repli automatique quand une ressource manque (`fallback`) | **non** | non | non |
| Test de rendu réel de chaque gabarit | **non** | les tests simulent HyperFrames | 9 types en production, 4 en maquette seulement |

### Les trois styles réellement utilisés

Sur les 8 clips Juvon, il y a 39 événements visuels (17 motions et 22 B-roll), plus 15 zooms simples à ×1,08 :

1. **Panneau sombre en demi-bande : 19 événements sur 39 (49 %).**
   - Il regroupe glass_type ×6, headline_wipe ×3, checklist ×1 et les 9 anciennes listes B-roll `juvon_00x`.
   - La composition est toujours la même : un fond bleu nuit flou en haut, du texte blanc et vert, et le présentateur
     réduit dans la moitié basse.
   - Ce panneau couvre en moyenne **46 % de la durée** d'un clip Juvon, et jusqu'à 75 % pour clip_004.
2. **Zoom de caméra.**
   - Il regroupe digital_zoom ×3, pull_back_reveal ×1 et les 15 zooms à ×1,08.
   - L'effet est bref et peu reconnaissable, car le zoom est plafonné à 1,45 et le glitch dure 3 images.
   - Digital Zoom tombe **à chaque fois sur un juron** (3 fois sur 3).
3. **Photo ou plan du vlog.**
   - 4 cartes photo à halo vert et 5 plans tirés du vlog, en demi-bande ou en plein écran.

À côté de ces trois styles, on ne trouve que doodle_boil ×2, orbit ×1 et money_burst ×4. Presque chaque clip suit
la même formule : une citation en glass_type, un titre ou un zoom sur un juron, et une liste. C'est cette formule
répétée qui donne l'impression de trois effets seulement.

### Les 16 motions de référence

| Motion | Code | Maquette | Rendu réel | État | Ce qui manque |
|---|---|---|---|---|---|
| Digital Zoom | oui | oui | 4 | **Existante** | effet bref ; à varier (pas seulement sur les jurons) |
| Pull-Back Reveal | oui | oui | 2 | **Existante** | sur un plan fixe, le recul ne révèle rien |
| Checklist | oui | oui | 1 | **Existante** | fait doublon avec les anciennes listes B-roll |
| Headline Wipe | oui | oui | 4 | **Existante** | même fond sombre que les autres panneaux |
| Doodle Boil | oui | oui | 3 | **Existante** | — |
| Orbit | oui | oui | 1 | **Existante** | dans clip_005, elle recouvre le visage avec l'effet argent |
| UI World | oui | oui | 1 | **Existante** | cartes inventées (abonnés), à relier au texte |
| Zoom-Through Cut | oui | oui | 1 | **Partielle** | n'est liée à aucune coupe réelle (pic posé sur un mot) ; zoom plafonné à 1,45 |
| Glass Type | oui | oui | 6 | **Partielle** | le verre repose sur une copie sombre et floue de la bande, pas sur la vidéo ; texte plus petit que les sous-titres |
| Chart Grow | oui | oui | 0 | **Partielle** | jamais rendue dans un vrai clip |
| Phone Mockup | oui | oui | 0 | **Partielle** | jamais rendue dans un vrai clip ; contenu de l'écran illustratif |
| Cover Story | oui | oui | 0 | **Partielle** | pas d'image figée ; jamais rendue dans un vrai clip |
| Paper Cut | oui | oui | 0 | **Partielle** | jamais rendue dans un vrai clip |
| Frame Break | non | non | 0 | **Manquante** | détourage de la personne (lot 2) |
| Green Screen | non | non | 0 | **Manquante** | détourage (lot 2) |
| Couch Wall | non | non | 0 | **Manquante** | détourage (lot 2) |

Bilan : **7 existantes, 6 partielles, 3 manquantes.** Le catalogue en déclare 13 « available », c'est trop
optimiste. Je corrige ce statut dans le plan (voir 3.2).

---

## Étape 2. Diagnostic

### 2.1 Images qui ne correspondent pas au propos

| Clip | Temps | Image | Ce qui est dit | Verdict |
|---|---|---|---|---|
| 005 | 13,5 s | route en forêt, plein écran | « towards that every single day since the age of [16] » | **hors sujet et hors contexte** : une route du voyage illustre un rêve d'enfance |
| 006 | 35,4 s | la même route, demi-bande | « Success is not easy… it does take sacrifice » | **décoratif**, et le même plan sert deux fois dans le lot |
| 002 | 6,0 s | palmiers et piscine, plein écran | « jump off the ledge and do it » | **décoratif**, sans lien avec « sauter le pas » ; le visage disparaît |
| 004 | 0,0 s | plateau d'oxtail, plein écran | « y'all got real oxtails » | pertinent, mais il cache le présentateur pendant l'accroche |
| 007 | 7,9 s | photo de pain perdu | « I don't like French toast » | pertinent mais **redondant** : le pain perdu est déjà dans la liste (5,3 s) puis dans le titre (13,7 s) |
| 008 | 2,1 s et 3,3 s | dauphin 1,2 s, singe 1,7 s | « swim with dolphins… monkeys » | pertinents, mais **trop courts pour être lus** |
| 006 | 23,2 s | pyrite | « it's really fool's gold » | littéral : la photo illustre le mot, pas l'idée (acceptable) |
| 005 | 4 fois | effet argent | à chaque « millionaire » | **répétitif** : il recouvre le titre (22,3 s) et le visage (11,3 s) |
| 001 | 16,8 s | rue de Porto Rico | « thinking about moving out here » | pertinent |

Pourquoi ça arrive :

1. **Je suis parti des ressources disponibles, pas du besoin.**
   - Aucune description visuelle n'est écrite avant de choisir.
   - Le champ `reason` est vide pour les 22 B-roll (timelines « Raison » vides).
2. **Le stock est trop petit.**
   - Il n'y a que 6 plans tirés du vlog et 5 photos CC0.
   - Le même plan sert donc de bouche-trou.
3. **Les plans du vlog n'ont aucune information de contexte** (jour, lieu, ce qui se passe). On ne peut donc pas
   détecter une incohérence d'époque ou de lieu.
4. **Les règles de détection classent des mots abstraits comme de l'argent.**
   - « success » et « rich » font proposer chart_grow, money_burst ou phone_mockup.
   - « a thousand times more » est pris pour un chiffre à mettre en graphique.
5. **Aucun contrôle ne vérifie la pertinence d'une image, sa durée minimale d'affichage ni sa redondance.**
6. **L'effet argent (B-roll en overlay) échappe aux règles de chevauchement** (`_montage_problems` ignore
   `layout: overlay`).

### 2.2 Composition

- **Le même panneau sombre revient tout le temps** : 46 % du temps en moyenne (voir les trois styles).
- **Le présentateur rétrécit pendant les demi-bandes.**
  - Il n'occupe plus que 545 px sur 1 920, soit 28 % de la hauteur.
  - Dans clip_006, sur un plan large, la personne devient minuscule. Le QC n'y trouve d'ailleurs aucun visage suivi.
- **Les barres noires (environ 43 % de l'écran) restent vides**, à part la barre d'accroche. C'est la place
  libre la plus évidente pour les graphismes.
- **Des effets s'empilent.**
  - clip_005, de 20,6 à 23,5 s : titre, effet argent et zoom en même temps. L'argent rend « MILLIONAIRE » illisible.
  - clip_005, de 10,4 à 11,9 s : orbite et effet argent sur le visage.
  - Fin de clip_005 : doodle, argent et zoom.
- **Le texte du panneau de verre est plus petit que les sous-titres.**

### 2.3 Texte à l'écran

- **clip_002** : la carte affiche « take that *little* faith » alors qu'il dit « leap of faith », et les sous-titres
  sont justes. Erreur de ma part, et rien dans le code ne compare le texte d'une carte aux mots prononcés.
- **clip_005** : l'orbite affiche trois éléments (NBA, Millionaire, College) alors qu'il parle de deux rêves.
  « College » n'en est pas un.

### 2.4 Rythme et synchronisation

- **Les événements sont mal répartis.**
  - Il y a de longues plages vides : 10 s dans clip_006 (5,2 → 15,2 s), 7 s dans clip_003, 6,3 s dans clip_001.
  - Ailleurs, trois couches s'empilent.
- **La même formule revient d'un clip à l'autre** et **Digital Zoom tombe sur chaque juron**.
- **Les fins de clip se chargent** : dans 003 et 005, un doodle, souvent avec un zoom, s'ajoute dans les 2 à 3
  dernières secondes.
- **Les règles de détection sont bruitées.** Dans clip_006, 9 des 15 passages détectés sont des mots « money »
  abstraits.
- **Ce qui marche** : le QC ne trouve aucun son décalé de son animation (« synchro des sons » ok sur les 10 clips).

### 2.5 Sound design

- **56 % des sons joués sont des sons synthétisés provisoires** (22 sur 39), alors que les 42 sons Kenney CC0 sont
  installés.
  - `pop_bubble` sert 8 fois, à presque chaque apparition de liste ou de photo. C'est devenu le son par défaut.
- **Les effets sont tous retenus sous la voix.** Pendant la parole, ils sont plafonnés à voix −6 dB : le pire écart
  va de −6,1 à −11 dB selon le clip. On les entend, mais ils sont mous, et on ne profite pas des micro-pauses.
- **`cash_register` revient 4 fois dans clip_005** (avertissement « sons répétés »).
- **Aucune vérification d'un clip à l'autre** : les mêmes fichiers reviennent dans tout le lot.
- **Les effets du plan n'ont pas de raison éditoriale notée** (« effet du plan » dans la timeline).
- **Il n'y a pas de fond musical** (aucune musique fournie). Le mix sonne vide entre la voix et les effets.
- **Trae clip_011 est muet**, ce qui est normal : la campagne Curious Mike interdit les SFX.

### 2.6 Ce que je garde (sans refonte)

Tout le moteur reste :

- **la chaîne** : resolve, ancres de mots, compositeur alpha, demi-bande, courbes de caméra ;
- **l'ordonnanceur** de motions ;
- **les 13 gabarits** et le cache par hash ;
- **les sons** : `sfx_cues` (rôles, rotation, impact) et `protect_voice` avec le QC de masquage ;
- **les sorties** : la timeline, les maquettes et le QC actuel.

Les scores humor_score et clip_score ne sont pas touchés.

Les défauts sont surtout **dans la décision** :

- quoi montrer et pourquoi ;
- des garde-fous absents (empilement, fidélité du texte, durée d'affichage) ;
- un style visuel unique pour tous les textes ;
- un stock d'images trop pauvre et sans contexte.

Il faut aussi **remplacer peu à peu les anciennes listes B-roll** (`motion_list`) par `checklist`, qui passe par les
règles de l'ordonnanceur.

---

## Étape 3. Plan d'amélioration et conception de la skill

### 3.1 Garde-fous immédiats (petit, rapide)

Tests écrits d'abord.

1. **Empilement.** Un overlay B-roll compte dans les conflits. Au plus une motion principale plus un accent,
   overlay compris. Le même overlay ne revient pas avant 10 s.
2. **Fidélité du texte.**
   - Le texte d'une carte (glass, titre, liste, orbite) doit venir des mots du passage ancré, avec une tolérance
     sur l'orthographe.
   - Une paraphrase doit être déclarée (`paraphrase: true`) et elle donne un avertissement.
   - QC « texte fidèle ».
3. **Raison obligatoire** pour chaque B-roll et chaque effet du plan, affichée dans la timeline.
4. **Durée d'affichage minimale** : 1,5 s pour une photo, et un temps de lecture pour le texte (déjà calculé pour
   les motions).
5. **Plan large.** Pas de demi-bande quand le visage est plus étroit que `wide_face_width`. On propose alors une
   motion de bande ou rien.
6. **Détection des passages.**
   - On sépare les mots d'argent concrets (montants, « dollars », « paid ») des mots de valeur abstraits
     (« success », « rich »).
   - Une locution (« a thousand times ») n'est pas un chiffre à mettre en graphique.

### 3.2 Registre honnête et tests de rendu des 16 motions

- **Nouveaux statuts dans `config/motions.yaml`** : `planned`, `partial`, `available`, `verified`, avec
  `prerequisites`, `limits` et `verified_at`.
  - Les statuts sont corrigés selon le tableau ci-dessus.
- **Nouvelle commande `clipper motion verify [--motion X]`.**
  - Elle rend chaque motion avec un **vrai** HyperFrames et le compositeur, sur un clip de référence.
  - Elle mesure une signature visuelle propre à chaque motion :
    - la checklist : N changements de texte ;
    - Chart Grow : les barres qui montent ;
    - Doodle Boil : le tremblement d'une image à l'autre ;
    - les zooms : le changement d'échelle mesuré sur le visage ;
    - Frame Break : des pixels de la personne sur les barres.
  - Elle écrit `assets/motion_cache/verification.json` et une planche.
  - Un test `slow` l'appelle pour les 16 motions.
- **Un statut passe à `verified` seulement après un rendu réel réussi.**

### 3.3 Finir les motions partielles et sortir du panneau sombre

- **Nouvelle zone « barres ».**
  - Titres, listes, graphiques et verre peuvent occuper les barres noires et déborder un peu sur la bande.
  - Le présentateur garde toute la bande.
  - Les règles des 75 % de visage et des sous-titres restent vérifiées.
  - Seulement pour les profils letterbox (Juvon).
- **Des fonds différents selon la motion** : vrai verre sur la vidéo floutée sous le panneau, papier, carte claire,
  interface. Fini le fond bleu nuit pour tout.
- **Zoom-Through** : le pic doit tomber sur une coupe réelle du montage (jointure ou changement de plan), à 2 images
  près, avec une traînée de flou directionnelle.
- **Cover Story** : option `freeze` pour figer l'image sous la couverture pendant que le son continue.
- **Chart Grow, Phone Mockup, Paper Cut** :
  - un premier rendu sur un vrai clip ;
  - contenu tiré uniquement de ce qui est dit (pas de chiffre ni de notification inventés).
- **Glass Type** : texte au moins de la taille des sous-titres.

### 3.4 Lot 2 : Frame Break, Green Screen, Couch Wall

**Ce lot demande votre accord** pour télécharger `u2net_human_seg.onnx` (environ 168 Mo, GitHub rembg).
- `onnxruntime` est déjà installé, donc rembg n'est pas nécessaire. Aucun modèle de détourage n'est présent en local.
- Les masques sont calculés seulement sur les fenêtres utilisées et mis en cache.
- Si la qualité est faible (masque instable d'une image à l'autre), la motion passe à son repli.

**Lot 2 réalisé (26-27 oct. 2026).** Modèle installé à `D:/tools/models/u2net_human_seg.onnx`
(u2net_human_seg de rembg, v0.0.0, sha256 `01eb6a29…73c`), câblé par `paths.mask_model` dans `hardware.yaml` ;
`clipper motion verify` refuse de tourner sans lui. Nouveau module `clipper/motion_mask.py` : modèle du détourage
(onnxruntime CPU, binarisation 0,5), stabilisation par vote majoritaire sur trois images, mesure de qualité
(couverture, IoU moyen, part d'images vides, stabilité) qui rejette honnêtement un détourage douteux, cache PNG des
masques par fenêtre (clé = version | sha du modèle | plan rendu | fenêtre | bande), et les trois compositors :
Frame Break (agrandissement ancré dans le haut du corps), Green Screen (fond de la bibliothèque B-roll assombri
derrière la personne, `web_nba_game`, CC0), Couch Wall (texte peint sur le mur, jamais devant la personne). Chaque
technique porte ses propres mesures de preuve, évaluées sur le mp4 composé en temps locaux (l'artefact ne contient
que la fenêtre) : Frame Break `dépassement / atterrissage / visage au poste`, Green Screen `personne préservée /
fond remplacé / sous-titres lisibles / retour`, Couch Wall `texte posé / occlusion / visage dégagé / mur assez uni /
retour`. Corrections d'honnêteté faites au passage : le « retour » compare la dernière image à sa bande de base au
même instant (la bande dérive avec le zoom, l'image 0 n'est pas une référence) ; l'artefact de vérification n'est
plus tagué bt709 (le décodeur ne respectait pas le tag, plancher couleur mesuré à 33 niveaux dans les teintes
saturées ; sans tag le plancher tombe à ~3) ; encodage vérif en mono-thread ; « visage au poste » utilise une
corrélation pondérée par les pixels de la personne, cherchée à ±6 % de dérive de zoom. Vérification réelle sur la
maquette Juvon (clip_005) : 11421 px de dépassement dans la barre (4000 min), atterrissage 0 px, visage 0,88 ;
fond remplacé 67 %, personne préservée 3,6/6,0 ; surface de texte 0,87, contraste 243, mur 64/75. Les trois
motions, promues `available` puis revérifiées avec les treize du lot 1, sont `verified` dans le catalogue. La
maquette porte des échantillons réels : frame_break 2,5 s (facteur 1,6), green_screen 3,2 s, couch_wall 4,0 s
(« NBA or bust »). Bogue corrigé au passage : `--no-catalog` de `motion verify` écrivait le catalogue à cause d'un
pair de drapeaux typer inversé ; son défaut est maintenant « ne pas écrire » et un test CLI le verrouille. Suite
complète : 654 tests verts. Le modèle tourne localement, jamais d'API ; l'exécution reste ~2 s par image CPU, le
cache rend les re-lances presque gratuites.

### 3.5 Choisir des images pertinentes

1. **Une fiche visuelle avant toute recherche** : `edit/<clip>.visuals.yaml`, avec un schéma validé. Elle contient :
   - le passage exact ;
   - le concept ;
   - le type d'image (photo, capture, interface, graphique, illustration, plan du vlog) ;
   - les détails attendus ;
   - l'époque, le lieu et le sujet ;
   - le moment et la durée ;
   - les sources et licences permises.
2. **Le stock local avec son contexte.** `assets/broll/library.yaml` gagne les champs `subject`, `place`, `day`,
   `shot`, `source_time` et `context`.
   - `clipper assets find` classe les candidats locaux d'après la fiche et rejette ce qui ne colle pas au contexte.
3. **La recherche en ligne** : Wikimedia Commons et Openverse, CC0 et domaine public seulement.
   - On ne récupère que les métadonnées et l'adresse de la vignette.
   - **Aucun fichier n'est téléchargé sans votre accord, fichier par fichier.**
4. **Les contrôles.**
   - Je compare la vignette à la fiche.
   - On vérifie la lisibilité en 9:16 : résolution, sujet dans la zone, durée d'affichage.
   - Sont refusés :
     - les logos ;
     - une personne réelle sans droits ;
     - le même plan dans deux clips d'un même lot ;
     - un plan d'un autre jour ou d'un autre lieu présenté comme réel.
5. **Le repli** : sans image pertinente, on garde le présentateur et on ajoute une animation de texte simple (ou rien).

### 3.6 Claude comme directeur du montage (dans la skill)

- **Pour chaque passage, je choisis une seule action, avec une raison** : rien, accent sur un mot, image, graphique,
  interface, transition ou son.
- **Il y a des règles de lot :**
  - au moins 40 % du temps sans rien d'ajouté ;
  - pas deux fois le même type de motion dans un clip (sauf les accents) ;
  - aucun type dans plus de 40 % des clips d'un lot ;
  - pas de formule qui se répète.
  - Un fichier `edit/motion_usage.json` suit l'usage sur tout le lot.
- La séparation humor_score / clip_score reste telle quelle.

### 3.7 Sound design

- **Caler les impacts dans les micro-pauses.** Un impact glisse jusqu'à la pause entre deux mots la plus proche, à
  ±120 ms au plus. Il peut alors être joué plus fort sans masquer la voix.
- **Varier sur tout le lot**, pas seulement à l'intérieur d'un clip.
- **Limiter les sons synthétisés** et faire passer `pop_bubble` au second plan.
- **Ne mettre aucun son par défaut** quand un texte apparaît pendant la parole.
- **Nouveaux contrôles QC** : effet inaudible (inutile), effet sans raison, répétition dans le lot.
- **Nouvelles sources** :
  - je vous propose une liste de sons CC0 supplémentaires, avec un accord par fichier et sans téléchargement avant ;
  - la musique reste à fournir, libre de droits.

### 3.8 Vos décisions sur le montage

- **Nouvelle commande `clipper edit review <projet> [clips]`.** Avant l'aperçu, elle produit une page locale par
  clip (aucune publication en ligne). Chaque événement y figure avec :
  - les mots ;
  - mon choix et ma raison ;
  - deux alternatives (une autre motion ou une autre image) ;
  - une image fixe de la motion avec ses vrais paramètres sur la vraie image (réutilise les maquettes).
- **Vous répondez soit dans le chat, soit dans `edit/<clip>.review.yaml`** : garder, remplacer, supprimer ou
  retoucher.
  - `clipper edit apply-review` met les specs à jour et reconstruit le plan.
- **L'approbation finale reste à vous.**

### 3.9 La skill `smart-clipping-motion-design`

```
.claude/skills/smart-clipping-motion-design/
  SKILL.md                    quand l'utiliser ; modes analyse | plan | améliore | débogue ; procédure ; règles fermes
  references/
    editorial-rules.md        quand ajouter ou ne rien ajouter, densité, variété, hiérarchie, règles de lot
    motion-library.md         usage éditorial des 16 motions et replis (statut et paramètres : `clipper motion list`)
    image-selection.md        fiche visuelle, sources, licences, rejets, contrôle 9:16
    sound-design.md           rôles, choix, synchro, micro-pauses, niveaux, licences
    timeline-format.md        schéma et exemple commenté
    qc-and-tests.md           contrôles, `motion verify`, procédure avant/après
    pipeline-integration.md   commandes clipper, fichiers lus et écrits, lien avec /clip-edit
    debugging.md              symptôme → cause → commande
```

- **La skill ne contient aucun code.** Le rendu reste dans `src/clipper`.
- **L'état des motions a une seule source** : `config/motions.yaml`. La skill renvoie vers lui au lieu de le copier.
- **La section « 2 ter » de `/clip-edit` deviendra un simple renvoi** vers la skill.

### 3.10 Fichiers concernés

- **Nouveaux :**
  - dans `src/clipper/` : `motion_verify.py`, `text_fidelity.py`, `visual_briefs.py`, `image_search.py`,
    `edit_review.py` et `motion_mask.py` (lot 2) ;
  - `config/visuals.yaml` ;
  - les tests correspondants ;
  - la skill (9 fichiers).
- **Modifiés :**
  - le moteur des motions : `motion_plan.py`, `motion_templates.py`, `motions/*.html`, `compositor.py`,
    `motion_layers.py` ;
  - la chaîne : `resolve.py`, `edit_schema.py`, `edit_builder.py`, `edit_timeline.py` ;
  - les sons : `sfx_cues.py`, `motion_qc.py` ;
  - la détection : `beats.py`, `config/beats.yaml` ;
  - les catalogues : `config/motions.yaml`, `assets.py`, `assets/broll/library.yaml` ;
  - les commandes : `cli_motion.py`, `cli_edit.py` ;
  - la documentation : `.claude/skills/clip-edit/SKILL.md`, `README.md`.
- **Non touchés :**
  - `humor.py`, `clip_strategy.py`, `candidate_fusion.py`, `plan.py` et les agents ;
  - la protection de la voix.

### 3.11 Ordre de travail et critères mesurables

1. Garde-fous (3.1) et registre avec `motion verify` (3.2).
2. Zone barres, fonds variés et motions partielles (3.3).
3. Images (3.5) et page de revue (3.8).
4. Sound design (3.7).
5. Lot 2, si vous donnez votre accord.
6. Rédaction de la skill. Je la commence tôt et la complète à chaque étape.
7. **Avant/après** sur les 8 clips Juvon, Speed 007 et Trae 011 (cas contraint).
8. Test de la skill dans une nouvelle session.

Critères comparés avant et après :

| Mesure | Avant | Cible |
|---|---|---|
| Temps sous panneau sombre (moyenne Juvon) | 46 % | ≤ 25 % |
| Types de motion différents sur le lot Juvon | 7 | ≥ 12 |
| Type le plus fréquent (part des clips) | glass_type, 6 sur 8 | ≤ 40 % |
| Empilements au-delà de principale + accent | 3 | 0 |
| Erreurs de texte à l'écran | 2 | 0 |
| Images avec fiche, raison et durée ≥ 1,5 s | 0 sur 14 | toutes |
| Plus longue plage vide (FAST_PACED) | 10 s | ≤ 6 s, sauf calme voulu |
| Part de sons synthétisés | 56 % | ≤ 30 % |
| Effets sans raison | 22 | 0 |
| Motions vérifiées par un rendu réel | 9 sur 16 | 13, ou 16 avec le lot 2 |
| QC (échecs) | 0 | 0 |
| Votre note | 6/10 | votre verdict |

Hors de ce plan, et réservés à vous : l'approbation (`clipper edit approve`), le rendu final, la musique et les commits.
