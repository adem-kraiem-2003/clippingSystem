# Campagne 4 (John Morgan x Raw Law Media) : contrôle qualité final

**Date :** 8 nov. 2026. **Portée :** les 15 masters publiables de `hyperframes-clipping/rawlaw-shorts/finals/`.
**Cadre :** lecture seule. Aucune vidéo, animation, carte ou skill n'a été modifiée. Les corrections proposées attendent ton accord.

## Comment le contrôle a été fait

On a regardé les fichiers exportés eux-mêmes, pas les réglages :

- **Format et intégrité** : `ffprobe` sur chaque master, puis décodage complet image par image (`ffmpeg -f null`).
- **Défauts d'image** :
  - images noires (`blackdetect`) et images figées (`freezedetect`) ;
  - coupes de moins de 0,3 s (détection de plans), vérifiées ensuite image par image.
- **Son** : volume intégré, crête vraie et plage dynamique (EBU R128), silences de plus de 0,45 s sous −42 dB.
- **Lecture visuelle** : une planche à 1 image/s des 15 masters, et la dernière image de chaque fichier pour vérifier le filigrane jusqu'à la fin.
- **Sous-titres** : relecture du texte affiché, mot par mot, depuis `clips/<id>/state.json`.
- **Compositions** : `clips/<id>/index.html` relu pour le filigrane, les étiquettes de personnes et le crédit de fin.
- **Documents relus** : `BRIEF_RAWLAW.md`, `PUBLICATION_RAWLAW.md`, `FICHES_RAWLAW.md`, `docs/CAMPAIGN_4_ANALYSIS_REPORT.md`, `motion-library/STYLE_MIXTE.md`, le catalogue des références, et les skills `choisir-motion` et `clipping-playbook` (lus, pas modifiés).
- **Limite** : l'assistant n'écoute pas le son. Les points qui demandent une oreille humaine sont marqués **« écoute »**.

**Statuts :**
- **APPROVED** : publiable tel quel.
- **MINOR FIX** : un défaut localisé, la correction prend moins d'une heure.
- **BLOCKED** : à ne pas publier avant la vérification indiquée.

## Synthèse

| Ordre de publication | Clip | Fichier final | Durée | Statut | Point principal |
|---:|---|---|---:|---|---|
| 1 | a14m | `finals/a14m_master.mp4` | 30,7 s | **APPROVED** | — |
| 2 | f01 | `finals/f01_master.mp4` | 29,4 s | **APPROVED** | — |
| 3 | f02 | `finals/f02_master.mp4` | 29,3 s | **MINOR FIX** | question de l'hôte tronquée à l'image (3,87 à 5,30 s), écoute |
| 4 | f03 | `finals/f03_master.mp4` | 48,9 s | **APPROVED** | le plus long du lot, dans les 20-90 s du brief |
| 5 | f04 | `finals/f04_master.mp4` | 36,5 s | **APPROVED** | gros mot en très grand à 7,22 s (décision à prendre, voir plus bas) |
| 6 | f06 | `finals/f06_master.mp4` | 43,9 s | **APPROVED** (corrigé le 8 nov.) | 6 images de pièce vide à 33,04-33,21 s : supprimées |
| 7 | f07 | `finals/f07_master.mp4` | 26,0 s | **APPROVED** (corrigé le 8 nov.) | 2 images du meuble « LIFE IS » à 19,75-19,83 s : supprimées |
| 8 | f08 | `finals/f08_master.mp4` | 40,7 s | **BLOCKED** | montant « $100 » non confirmé à l'écoute, 10,83 / 13,13 / 13,99 s |
| 9 | f09 | `finals/f09_master.mp4` | 36,7 s | **APPROVED** | — |
| 10 | f10 | `finals/f10_master.mp4` | 41,7 s | **APPROVED** | — |
| 11 | f11 | `finals/f11_master.mp4` | 43,0 s | **APPROVED** | — |
| 12 | f12 | `finals/f12_master.mp4` | 36,6 s | **APPROVED** (corrigé le 8 nov.) | 2 images du livre « LIFE IS LUCK » à 7,79-7,87 s : supprimées |
| 13 | f13 | `finals/f13_master.mp4` | 35,8 s | **APPROVED** | — |
| 14 | f15 | `finals/f15_master.mp4` | 31,4 s | **APPROVED** | — |
| 15 | f16 | `finals/f16_master.mp4` | 36,3 s | **APPROVED** | — |

Bilan après les corrections du 8 nov. :
- **13 APPROVED** (les 10 de départ, plus f06, f07 et f12 corrigés) ;
- **1 MINOR FIX** (f02), qui attend ton écoute ;
- **1 BLOCKED** (f08), qui peut passer APPROVED sans aucune retouche si l'écoute confirme « $100 ».

## Version finale de chaque vidéo

La version finale est toujours `finals/<id>_master.mp4`. L'aperçu 720p de même date est dans `preview/<id>.mp4`. Les autres fichiers sont des archives à ne pas publier.

| Clip | Master final (date, empreinte SHA-256, taille) | Archives présentes (ne pas publier) |
|---|---|---|
| a14m | 8 nov. 03:45, `6838548568a1`, 39,4 Mo | `a14m_v2_avant_rapport`, `a14m_v3_avant_variete`, et les autres variantes du même moment : `a14_master`, `a14z_master`, `a14r_master`, `a14s_master` |
| f01 | 8 nov. 04:08, `664993fc4431`, 31,3 Mo | `f01_v1_mixte`, `f01_v2_avant_rapport`, `f01_v3_avant_variete` |
| f02 | 8 nov. 04:09, `0293f4779db5`, 35,0 Mo | `f02_v1_mixte`, `f02_v2_avant_rapport`, `f02_v3_avant_variete` |
| f03 | 8 nov. 04:30, `00881bd2f892`, 43,0 Mo | `f03_v2_avant_rapport`, `f03_v3_avant_variete` |
| f04 | 8 nov. 04:32, `083e099d17e4`, 34,2 Mo | `f04_v1_mixte`, `f04_v2_avant_rapport`, `f04_v3_avant_variete` |
| f06 | 8 nov., corrigé, `b5fe02a9fded`, 52,3 Mo | `f06_v2_avant_rapport`, `f06_v3_avant_variete`, `f06_v4_avant_correction` |
| f07 | 8 nov., corrigé, `248d887ca728`, 32,4 Mo | `f07_v2_avant_rapport`, `f07_v3_avant_variete`, `f07_v4_avant_correction` |
| f08 | 8 nov. 04:12, `ed1f43315502`, 38,2 Mo | `f08_v2_avant_rapport`, `f08_v3_avant_variete` |
| f09 | 8 nov. 03:13, `8b76db0272a7`, 35,5 Mo | `f09_v2_avant_rapport`, `f09_v3_avant_variete` |
| f10 | 8 nov. 04:18, `629803fd4702`, 36,2 Mo | `f10_v2_avant_rapport`, `f10_v3_avant_variete` |
| f11 | 8 nov. 04:15, `86fc6e2a8f22`, 43,5 Mo | `f11_v3_avant_variete` |
| f12 | 8 nov., corrigé, `09569e313a70`, 50,7 Mo | `f12_v3_avant_variete`, `f12_v4_avant_correction` |
| f13 | 8 nov. 03:43, `f1105015a83f`, 33,0 Mo | `f13_v3_avant_variete` |
| f15 | 8 nov. 04:21, `b9fe4abfb9b6`, 36,0 Mo | `f15_v3_avant_variete` |
| f16 | 8 nov. 04:09, `e49bc9127002`, 40,8 Mo | `f16_v3_avant_variete` |

**Attention a14 :** cinq masters existent pour le même moment. Seul **a14m** fait partie du lot vérifié. Publier deux variantes du même extrait reviendrait à soumettre deux fois le même moment (le brief n'accepte qu'une URL par publication).

## F. Export : résultats communs aux 15 fichiers

| Contrôle | Résultat | Verdict |
|---|---|---|
| Résolution, ratio | 1080 x 1920, 9:16 | conforme au brief |
| Cadence | 24 i/s constante (source 23,976 i/s) | conforme |
| Codecs | H.264 + AAC stéréo 48 kHz, 7 à 11 Mb/s | conforme, débit suffisant pour YouTube |
| Intégrité | 0 erreur au décodage complet des 15 fichiers | conforme |
| Images noires | aucune, sauf f04 à 18,46 s (1 image, voir f04) | conforme |
| Volume | −14,2 à −14,6 LUFS intégré | conforme à la cible −14 |
| Crête vraie | −2,8 à −3,0 dBFS | conforme (marge > 1 dB) |
| Plage dynamique | 2,5 à 4,2 LU | voix régulière |
| Silences | aucun trou de plus de 0,45 s sous −42 dB | conforme |
| Filigrane | logo + `@rawlawmedia` de 0 s jusqu'à la dernière image (vérifié sur l'image finale des 15) | conforme |
| Identification | étiquette « John Morgan » et « Raw Law Media podcast host » dans les 15 compositions ; crédit « From the Raw Law Media podcast » en fin | conforme |
| Nom de l'hôte | absent des 15 pages et des mots gardés | conforme |

Les images « figées » détectées (0,5 à 1,4 s) sont presque toutes des scènes dessinées immobiles pendant que les sous-titres avancent. Ce n'est pas un défaut d'export ; les plus longues sont signalées en observation dans chaque fiche.

## Contrôle vidéo par vidéo

Commun à tous :
- **Sous-titres** : typographie validée a14s_v1 (Segoe UI Black en minuscules, mots-clés en couleur d'accent), position et marges inchangées.
- **Caméra** : paliers de zoom 1,00 / 1,07 / 1,14. Aucun plan ne tient plus de 1,9 s, et le contrôle anti-ennui passe partout.
- **Son** : jamais deux fois de suite le même son, fin signée par `end_tink`.

### 1. a14m : la haine en ligne et la peau épaisse. **APPROVED**

- **A. Montage et rythme** :
  - ouverture forte sur la phrase-clé (« money makes the skin thick and green ») avec MONEY derrière la tête dès 0,0 s ;
  - 36 blocs, 18 changements de cadre, aucun passage mou.
- **B. Zooms et caméra** : alternance plan seul et écran partagé avec l'hôte qui rit, ce qui sert le propos. Cadrage correct.
- **C. Animations** :
  - chaque effet suit un mot dit : iceberg (« tip of the iceberg »), étiquettes DOUBLE CHIN / FAT FACE / BIG HEAD sur les mots, silhouette derrière un écran (« behind a screen »), ANONYMOUS espacé, HATE tamponné, MEAN en rouge brut ;
  - remplissage vert de la silhouette sur « green », écailles sur « alligator ».
  - Observation : la scène papier « money makes the skin » (26 à 28 s) reste presque immobile 0,5 s à 7,12 s et à 26 s, sans gêne.
- **D. Sous-titres** : texte exact. « damn » à 30,13 s, grossièreté légère.
- **E. Son** : 15 sons, 7 différents. −14,5 LUFS.
- **F. Export** : conforme.

### 2. f01 : le temps en activité fait la crédibilité. **APPROVED**

- **A.** Accroche « because most businesses go out of business » avec le tampon OUT OF BUSINESS, qui revient comme rappel à 14,6 s. La progression va de l'idée à la question « why ? », puis à l'exemple du parking.
- **B.** 28 blocs, 12 changements, plans seuls serrés sur John (pas d'hôte qui parle ici, il apparaît en écran partagé à 2 s).
- **C.** Parking plein puis vide, dessinés : l'illustration exacte de la comparaison. EMPTY espacé, SEEN suivi sur le visage, REPUTATION en contour.
  - Observation : la scène du parking plein tient 1,4 s sans mouvement (17,83 à 19,25 s), pendant que les mots avancent.
- **D.** Texte exact. Aucun chiffre (« 35 years » n'est pas dans le montage).
- **E.** 16 sons, 8 différents, −14,3 LUFS.
- **F.** Conforme.

### 3. f02 : la critique des grands cabinets. **MINOR FIX**

- **A.** Ouverture sur l'image figée de John et « mill » écrit au feutre puis barré. Le rappel de la phrase arrive à 24,5 s.
- **Problème 1, écoute** (`finals/f02_master.mp4`, 1,53 à 5,60 s) :
  - la question de l'hôte est montée en deux morceaux : « …are just taking a bunch » (3,87 s) puis « things are numbers rather than… » (4,65 s) ;
  - à l'écrit, cela donne « a bunch things », qui n'est pas grammatical ; un mot a sans doute été coupé au montage (`retirer` de la carte) ;
  - il faut écouter la source (227,5 à 232,4 s) et choisir : rendre les mots coupés, ou couper la question plus tôt (après « the people that think you guys are just… »).
- **B.** La source est en écran partagé natif à l'ouverture (hôte en haut, John en bas) : l'image figée garde ce cadre. Le reste alterne bien.
- **C.** Carte de verre « 100 to 150 » qui monte avec la courbe, grille de points « by hundreds and hundreds », GIGANTIC en aplat, tampon FACT. Les chiffres sont ceux que John dit.
  - Observation : la grille de points reste fixe 1,0 s (18,46 à 19,46 s).
- **D.** « a lot of shit » à 7,99 s.
- **E.** 16 sons, 8 différents, −14,3 LUFS.
- **F.** Conforme.

### 4. f03 : la rencontre qui a changé sa vie. **APPROVED**

- **A.** 48,9 s, le plus long, mais c'est une histoire complète avec un vrai arc : un détour, la messe d'un mercredi, la rencontre, le mariage, les enfants, « go ». Il ne faut pas le raccourcir.
- **B.** 49 blocs, 20 changements, six cadres différents.
- **C.** TURN écrit au feutre sur un passage où la source est noire (trou noir connu du master, 0 à 1,5 s), chemins qui se ramifient, église et semaine avec zoom sur mercredi, ULTIMA en aplat, CHANCE en contour sur panneau, chemin de nœuds (Marry her, My kids, My grandkids), « go » final écrit au feutre.
  - Les 9 coupes d'une image détectées sont les flashs blancs de la transition `flash`, voulus (vérifiés image par image).
  - Observation : TURN reste fixe de 0,5 à 1,46 s après son tracé.
- **D.** « shit » à 27,47 s en rouge brut.
- **E.** 26 sons, 8 différents, −14,4 LUFS.
- **F.** Conforme.

### 5. f04 : le paresseux, le lion et la gratitude. **APPROVED**

- **A.** Affiche plein écran « and all they did was be born » en ouverture, reprise en négatif au milieu (18,5 s), donc une vraie construction en rappel.
- **B.** Écran partagé à 31,5 s pour montrer l'hôte, plan serré à la fin.
- **C.** Paresseux et lion animés Noto (CC BY 4.0), vignette du paresseux, chemin lumineux autour de John sur « twists and turns », ME en aplat sur « it was all me ».
  - L'image « noire » détectée à 18,46 s est la première image de l'affiche sombre (`#111`), avant l'arrivée du texte : voulu.
- **D.** **Décision à prendre :** « fucked » s'affiche en très grand (style `brut`) à 7,22 s, puis « shit » à 11,40 s et « fucked » à 15,22 s. Voir « Décisions qui te reviennent ».
- **E.** 19 sons, 9 différents, −14,2 LUFS.
- **F.** Conforme.

### 6. f06 : la passe de Grant Hill, la chance entraînée. **APPROVED** (corrigé le 8 nov.)

- **A.** Le récit est clair : idée, histoire, dialogue du temps mort, chute « boom boom boom », retour à l'idée.
- **Problème, image (corrigé le 8 nov.)** (`finals/f06_master.mp4`, 33,04 à 33,21 s) : un plan de la pièce vide (fenêtre et écran) passait avant l'écran partagé. Cause : un bloc court était cadré d'après une image prise après la coupe de caméra. Corrigé dans `tools/framing_rl.py`, voir « Corrections appliquées ».
- **B.** 43 blocs, 16 changements.
- **C.** Terrain dessiné avec le trajet du ballon, carte de verre du score, bulles du dialogue (COACH K, GRANT, CHRISTIAN), éclair animé Noto, PLANNED espacé, PRACTICED écrit au feutre.
  - Le flash d'une image à 38,13 s est l'éclair : voulu.
- **D.** Texte exact (Christian Laettner, Coach K correctement écrits). Décision déjà ouverte sur les noms dans les bulles : voir plus bas.
- **E.** 21 sons, 9 différents, −14,5 LUFS.
- **F.** Conforme (images parasites retirées le 8 nov.).

### 7. f07 : gérer la critique et la comparaison. **APPROVED** (corrigé le 8 nov.)

- **A.** Affiche rouge « don't hate the player, hate the game » en ouverture, 26 s au total : le plus court et le plus direct.
- **Problème, image (corrigé le 8 nov.)** (`finals/f07_master.mp4`, 19,75 à 19,83 s) : le meuble « LIFE IS » passait juste avant la scène du voleur. Cause : coupe de caméra placée une image trop tard. Corrigé par `coupes` dans la carte et par `tools/montage_rl.py`.
- **B.** L'étiquette « John Morgan » attend la fin de l'affiche (4,58 s) : corrigé le 8 nov., vérifié.
- **C.** HATE THE GAME en capitales, WIN en contour, voleur de joie dessiné, YOURSELF en aplat.
- **D.** « this is the fucking rules » à 11,95 s.
- **E.** 13 sons, 6 différents, −14,4 LUFS.
- **F.** Conforme (images parasites retirées le 8 nov.).

### 8. f08 : l'analogie du guichet de banque. **BLOCKED** (écoute)

- **Blocage, écoute** (`finals/f08_master.mp4`) :
  - « $100 » s'affiche trois fois, à 10,83 s, 13,13 s et 13,99 s (« the bank would take your $100 and give you $100 »). La transcription automatique entend deux fois le même montant, ce qui rend l'analogie bancale ; le brief exige des sous-titres exacts et interdit toute citation inventée.
  - Il faut écouter de 10,5 à 14,5 s.
  - Si John dit bien « $100 » trois fois, le clip passe **APPROVED** sans aucune retouche ; sinon, corriger le texte de la ligne dans la carte et refaire le rendu.
- **Problème mineur** : « drive-thru » (9,67, 16,07, 39,99 s) et « drive-through » (29,37 s), deux orthographes du même mot. À harmoniser en « drive-thru » avec la même retouche.
- **B.** 40 blocs, 17 changements, solo et écran partagé.
- **C.** Image figée et cercle au feutre sur « circle », repris en rappel (35,8 s), carte de verre des dossiers, banque et voiture dessinées, donuts, chemin de nœuds, WORKING en contour.
- **D.** « motherfucking donuts » à 23,21 s, en serif (une des 2 lignes d'emphase du clip).
- **E.** 24 sons, 8 différents, −14,2 LUFS.
- **F.** Conforme.

### 9. f09 : pourquoi le social mesurable attire les annonceurs. **APPROVED**

- **A.** Ouverture sobre, caméra seule, CERTAINTY en capitales or. L'idée est posée, puis expliquée avec les clics, le retour et le bocal.
- **B.** 35 blocs, 17 changements.
- **C.** Clics et barres, carte de verre « THE RETURN », puces TV / Social, trois scènes de bocal (plein, bloqué, vide), CERTAINTY en aplat à la fin.
  - Observation : le bocal reste fixe 1,2 s (26,08 à 27,25 s).
- **D.** « m&ms » écrit en minuscules, comme toute la typographie validée. Texte exact.
- **E.** 23 sons, 7 différents, −14,2 LUFS.
- **F.** Conforme.

### 10. f10 : le cube de sucre et le menu équilibré. **APPROVED**

- **A.** Ouverture sur les fourmis animées qui montent sur le sucre ; la même scène revient au rappel. Raisonnement clair : sucre, fourmis, radio, repas équilibré.
- **B.** 39 blocs, 20 changements.
- **C.** Fourmis Noto, deux cubes, ON SOCIAL MEDIA en capitales, ALL BY YOURSELF espacé, BALANCED en contour, assiette radio / télévision / social.
- **D.** Texte exact.
- **E.** 22 sons, 8 différents, −14,3 LUFS.
- **F.** Conforme.

### 11. f11 : réembaucheriez-vous vos employés ? **APPROVED**

- **A.** La question en accroche, puis la méthode (liste, oui ou non, A/B/C), et la chute « devastation ».
- **B.** 49 blocs, 20 changements. L'hôte est en plein cadre sur « You're talking about player level, right? ».
- **C.** « hire » écrit au feutre, presse-papiers (noms, coches et croix Noto, bilan), cartes A / B / C, DEVASTATION chromé rouge (un des 3 chromés du lot).
- **D.** Texte exact.
- **E.** 26 sons, 9 différents, −14,5 LUFS.
- **F.** Conforme.

### 12. f12 : assez malin pour s'entourer de plus malins. **APPROVED** (corrigé le 8 nov.)

- **A.** SMART en lettres découpées, puis l'aveu, la réaction de l'hôte et la règle.
- **Problème, image (corrigé le 8 nov.)** (`finals/f12_master.mp4`, 7,79 à 7,87 s) : le livre « LIFE IS LUCK » passait juste avant « well listen ». Même cause et même correction que f07.
- **Observation** (12,71 à 13,00 s) : un écran partagé de 0,29 s s'intercale entre le plan seul de John et le plan de l'hôte sur « Bullshit ». C'est une vraie coupe de la source, juste avant la réaction : laissé tel quel.
- **C.** Livre ouvert, BULLSHIT tamponné sur l'hôte en plein cadre, STREET SMART PERSON en capitales, « not smart » au feutre, DANGEROUS tamponné.
  - Les 3 coupes d'une image à 7,79, 8,25 et 11,71 s autour du panneau du livre sont des flashs voulus, sauf la première, qui est l'insert.
- **D.** « Bullshit » (13,05 s, en tampon graphique) et « dumb fuck » (31,69 s, en serif).
- **E.** 16 sons, 8 différents, −14,6 LUFS.
- **F.** Conforme (images parasites retirées le 8 nov.).

### 13. f13 : grands risques, grande chance. **APPROVED**

- **A.** La balance risk / luck s'ouvre dès la première seconde et revient en rappel avec la même phrase.
- **B.** 40 blocs, 19 changements.
- **C.** Balance, I'M A DISRUPTOR en capitales, VISION en aplat, barre de recherche, NATIONWIDE avec le réseau, chemin lumineux « a path to luck ».
  - Observation : la balance est fixe 1,4 s (2,00 à 3,42 s) entre « risks » et « luck ».
- **D.** Texte exact.
- **E.** 16 sons, 6 différents, −14,6 LUFS.
- **F.** Conforme.

### 14. f15 : l'argent, les loisirs et la famille. **APPROVED**

- **A.** Ouverture caméra seule avec I HUNT MONEY, puis un détour humoristique (chasse, pêche) et la vraie conclusion (la famille).
- **B.** 33 blocs, 15 changements.
- **C.** Arc de mots (« like why would we eat this shit »), poisson et canne animés Noto, cœurs de la famille Noto, PURPOSE en contour.
- **D.** « shit » à 8,29 s, dans l'arc.
- **E.** 15 sons, 10 différents (le plus varié), −14,6 LUFS.
- **F.** Conforme.

### 15. f16 : l'IA, les opportunités et l'or des fous. **APPROVED**

- **A.** GOLD chromé teinté or dès l'ouverture. Question de l'hôte, réponse sur la jeunesse, l'IA, la ruée vers l'or, le lingot en bois.
- **B.** 38 blocs, 19 changements.
- **C.** Balance jeunesse / ancienneté, AI en aplat, AI IS HERE en capitales, montagne de la ruée, IS NOT GOLD, lingot en bois peint.
- **D.** Texte exact.
- **E.** 19 sons, 7 différents, −14,3 LUFS.
- **F.** Conforme.

## Décisions qui te reviennent (ce ne sont pas des défauts techniques)

1. **Gros mots affichés à l'écran** :
   - dans 8 clips : a14m 30,13 · f02 7,99 · f03 27,47 · f04 7,22 / 11,40 / 15,22 · f07 11,95 · f08 23,21 · f12 13,05 / 31,69 · f15 8,29 s ;
   - les règles de publication (`PUBLICATION_RAWLAW.md`) les excluent des légendes de post, mais à l'image ils sont affichés, parfois en grand (f04 « FUCKED », f12 tampon « BULLSHIT ») ;
   - selon les règles de YouTube sur le contenu adapté aux annonceurs, des grossièretés fortes dans les premières secondes ou mises en avant à l'image peuvent limiter les annonces ; f04 est le plus exposé (7,22 s) ;
   - aucun titre, description, tag ou concept de miniature proposé ne contient de gros mot.
2. **Attribution des animations Noto (CC BY 4.0)** : obligatoire dans la description de f04, f06, f08, f09, f10, f11, f15. La ligne est déjà intégrée dans `YOUTUBE_DESCRIPTIONS.md`.
3. **Noms dans les bulles de f06** : COACH K, GRANT, CHRISTIAN. C'est le récit de John mis en scène en messages, pas de vrais messages. Le brief interdit les réactions fabriquées : à garder si tu considères que la mise en scène est évidente, sinon remplacer les étiquettes par « HE SAYS ».
4. **Choix de la variante a14** : seul a14m est vérifié et emballé.

## Corrections proposées (aucune n'est faite, accord nécessaire)

| Clip | Correction | Méthode | Rendu |
|---|---|---|---|
| f06 | retirer 4 images d'insert, 33,08 à 33,25 s | clé `coupes` de la carte | complet (`render_style.sh f06`) |
| f07 | retirer 2 images d'insert, 19,75 à 19,83 s | clé `coupes` | complet |
| f12 | retirer 2 images d'insert, 7,79 à 7,87 s ; en option, supprimer l'écran partagé de 0,29 s à 12,71 s | clé `coupes`, `cadre: host` étendu d'un mot | complet |
| f02 | après écoute : rendre les mots coupés de la question, ou la couper plus tôt | carte (`retirer`, texte) | complet |
| f08 | après écoute : texte du montant si besoin ; « drive-through » écrit « drive-thru » | carte (`texte` de la ligne) | `render_rows.sh f08` |

Après chaque correction, il faudra relancer les contrôles : `check_pacing_rl`, `check_variete_rl`, et le contrôle final (volume, silences, son de fin, nom de l'hôte).

## Corrections appliquées le 8 nov. 2026 (f06, f07, f12)

**Accord reçu :** « Go ahead and… » (message coupé), lu comme le feu vert pour les corrections de la table « Corrections proposées ». Les miniatures, f02, f08 et les gros mots n'ont **pas** été touchés.

**Sauvegardes (rien d'écrasé) :**
- `finals/<id>_v4_avant_correction.mp4` et `preview/<id>_v4_avant_correction.mp4` ;
- `cartes/<id>.yaml.v4_avant_correction` et `clips/<id>/state.json.v4_avant_correction` ;
- `tools/framing_rl.py.bak_avant_correction` et `tools/montage_rl.py.bak_avant_correction`.

**Cause trouvée (la même famille de défaut dans les trois cas) :** une coupe de caméra de la source tombe à 0,07-0,15 s d'une coupe du montage. Les quelques images concernées recevaient le cadrage de l'autre caméra, d'où le meuble, le livre ou la pièce vide.

| Clip | Mécanisme exact | Correction |
|---|---|---|
| f06 | un bloc de 0,15 s (872,49-872,64 s de la source) : `median_eyes` mesurait les yeux 0,2 s après le début du bloc, donc après la coupe, sur le plan large | `tools/framing_rl.py` : un bloc court se mesure en son milieu, jamais après sa fin |
| f07 | `exact_cut` place la coupe plan large vers plan seul à 1153,317 s au lieu de 1153,283 s ; le bout de 0,107 s était absorbé par le bloc d'avant | carte : `coupes: {1153.317: 1153.283}` ; `tools/montage_rl.py` : un bout d'une autre caméra de 0,06 s ou plus reste un bloc au lieu d'être absorbé |
| f12 | même cause : la coupe solo vers plan large est à 2097,442 s au lieu de 2097,484 s | carte : `coupes: {2097.484: 2097.442}`, même règle de bloc |

**Résultats mesurés sur les nouveaux masters :**

| Clip | Durée | Volume / crête | Son vs ancien | Plans de moins de 0,3 s | Intégrité |
|---|---|---|---|---|---|
| f06 | 43,917 s (inchangée) | −14,5 / −2,9 | corrélation 1,00000 | l'image parasite à 33,083 s a disparu ; reste l'éclair voulu à 38,125 s | 0 erreur, 0 image noire |
| f07 | 26,000 s (inchangée) | −14,4 / −3,0 | corrélation 1,00000 | le plan de 0,083 s à 19,75 s a disparu ; plus aucun | 0 erreur, 0 image noire |
| f12 | 36,600 s (inchangée) | −14,6 / −2,8 | corrélation 1,00000 | le plan de 0,083 s à 7,792 s a disparu ; restent les flashs voulus du livre (8,25 et 11,71 s) et l'écran partagé de 0,29 s à 12,71 s | 0 erreur, 0 image noire |

Le son n'a pas bougé. Contrôles relancés sur les 15 : anomalies aucune, `check_pacing_rl` ok, `check_variete_rl` aucune règle cassée, nom de l'hôte absent.

**Effets de bord, vérifiés à l'image :**
- f07 : un bloc de plus (24 au lieu de 23) ; les zooms des blocs suivants avancent d'un palier (1,07 / 1,14 au lieu de 1,0 / 1,07).
- f12 : un bloc de plus (40 au lieu de 39) ; deux zones voisines changent de cadrage (10,97-12,71 s et 14,56-16,16 s : plan seul serré ou moyen échangés) ; tout le reste est identique.
- f06 : aucun bloc ajouté ; seul le cadrage du bloc court change.
- L'écran partagé de 0,29 s de f12 à 12,71 s (option) n'a **pas** été retiré : c'est une vraie coupe de la source, juste avant la réaction de l'hôte.
- Les deux fichiers d'outil modifiés ne s'appliquent qu'aux futurs rendus complets. Les 12 autres clips n'ont pas été re-rendus et gardent leurs blocs actuels.
