# Module `gta_moment_intelligence` : conception

18 nov. 2026. **Conception à valider, rien n'est implémenté** (la phase 1 attend toujours le rapport de sécurité Git). Ce module s'insère dans la phase 2 du plan MVP (`PLAN_IMPLEMENTATION_MVP.md`), dont il devient le cœur.

## 1. Rôle et frontières
- **Ce qu'il fait** : repérer, classer, classer par ordre d'intérêt et expliquer les moments de gameplay d'un live GTA 6, **à partir de l'image et du son du jeu seulement**.
- **Ce qu'il ne fait pas** : il ne lit ni la transcription ni le chat, n'appelle ni l'agent humour, ni l'agent chat, ni l'agent réaction, et ne décide jamais de publier. Il fournit du renseignement de gameplay ; le **GTA Strategist** reste seul responsable de la sélection.
- **Isolement** : un sous-paquet `src/clipper/gta_moment_intelligence/` avec une seule entrée publique (`analyze_moments(project_dir, settings) -> MomentSet`), sa section de configuration (`moments` dans `config/gta.yaml`, fichier séparé créé en phase 1 pour que les réglages podcast ne bougent pas), son contrat (`schemas/gta_moment.json`), son cache (`projects/<p>/gta/moments/`) et sa commande (`clipper gta moments <projet>`). Il n'importe aucun module des autres agents ; il réutilise seulement l'outillage commun (FFmpeg, `proc`, `jsonio`, `source_layout` pour savoir où est le gameplay). La fusion le lit **par son fichier de sortie**, pas par import : on peut l'activer, le désactiver ou le remplacer sans toucher au reste.

## 2. Détection en deux étages (rappel bon marché, puis jugement ciblé)

### Étage 1 : signaux déterministes sur tout le VOD (aucun modèle)
Calculés **sur la seule région gameplay** de `layout/source_layout.json` (facecam, chat incrusté et bandeaux masqués), en basse définition (320 px, 4 images/s) :

| Signal | Mesure | Ce qu'il apporte |
|---|---|---|
| Mouvement de caméra | translation globale entre deux images (corrélation de phase OpenCV) | **séparer la caméra de l'action** : un panoramique seul n'est pas un événement |
| Mouvement local | différence moyenne **après** compensation du mouvement global | une action dans l'image (véhicule, explosion, foule) |
| Transitions | coupe, fondu, flash (saut de luminance), écran noir ou figé | cinématiques, chocs, écrans de chargement et menus (exclus) |
| Analyse d'image | flashs (saut de lumière qui retombe dans la seconde, chaud et saturé pour une explosion), alternance rouge-bleu (gyrophares : à 4 i/s, un gyrophare de 2 à 4 Hz se voit par repliement comme des changements de dominance ; on exige que le rouge monte pendant que le bleu baisse, par rapport à la moyenne des secondes voisines, pour ignorer les couleurs fixes du décor), part de l'image en mouvement | indices de catégorie (crash, poursuite) |
| Transitoires sonores | flux spectral et sauts de sonie par rapport à la ligne de base locale ; énergie soutenue ; atténuation quand la voix parle (d'après les silences mesurés déjà en cache, sans lire le texte) | crash, explosion, tirs, sirènes |
| Contexte temporel | écart à la ligne de base des 60 s précédentes, persistance (pic bref ou action soutenue), montée avant / retombée après | séparer le pic isolé du vrai moment, borner le moment |

**Ce qui ouvre une fenêtre candidate** : l'accord d'au moins deux familles de signaux (par exemple mouvement local + transitoire sonore, ou gyrophares + mouvement soutenu), avec hystérésis. Un mouvement de caméra seul, un menu, un chargement ou une coupe isolée n'ouvrent jamais de fenêtre (règle « pas chaque mouvement de caméra »). Les fenêtres proches de la même famille sont fusionnées (§ 5).

**Présélection** : au plus N fenêtres par heure (réglable, 12 par défaut), avec un quota par type de signal pour ne pas tout laisser aux explosions bruyantes.

### Étage 2 : jugement visuel par IA, seulement sur la présélection
Pour chaque fenêtre présélectionnée, le module prépare un dossier : une bande de 12 images horodatées (de 8 s avant à 6 s après), une planche, et le résumé des signaux. Un **évaluateur visuel** renvoie un `VisualAssessment` (catégorie, description de ce qui se voit, preuve image par image, notes, confiance).

Interface unique `VisualAssessor` avec trois implémentations :
- `ClaudeSkillAssessor` (MVP) : Claude, dans une skill `/gta-moments`, lit les planches et écrit le JSON ; aucun appel d'API ajouté ;
- `FakeAssessor` : réponses scriptées, pour les tests (comme `FakeClient`) ;
- `OllamaVisionAssessor` (plus tard) : un petit modèle vision-langage local, **seulement avec votre accord** pour le télécharger, et après mesure sur 4 Go de VRAM.

Python vérifie chaque réponse : catégorie connue, horodatages dans la fenêtre, chaque preuve citée renvoie à une image réellement extraite (fichier présent, instant exact), aucune affirmation sur le son ou les paroles (le module n'en a pas). Une réponse invalide est relancée une fois, puis écartée et consignée.

## 3. Catégories
`police_chase`, `crash_explosion`, `npc_behavior`, `funny_situation`, `mission_failure`, `rare_event`, `combat_action`, `discovery`, `vehicle_stunt`, `dangerous_situation`, `environment_interaction`, `cinematic_moment`, `unusual_decision`.

L'étage 1 ne propose qu'un **indice** de catégorie (gyrophares → poursuite probable) ; la catégorie retenue vient de l'étage 2. Sans évaluation visuelle, la catégorie reste `unclassified` et la confiance est plafonnée.

## 4. Contrat de sortie (`GtaMoment`, objet fermé, `additionalProperties: false`)

| Champ | Contenu |
|---|---|
| `moment_id` | `gtam_0001` |
| `start_time`, `end_time` | secondes dans la vidéo source, bornes du moment (pas du clip) |
| `category` | une des 13 catégories, ou `unclassified` |
| `description` | ce qui se voit, une à deux phrases (évaluateur) |
| `visual_evidence` | liste de `{t, frame, observation}` : chaque entrée renvoie à une image extraite réelle |
| `signal_evidence` | valeurs mesurées à l'origine de la fenêtre (mouvement local, caméra, transitoire, flash, gyrophares) avec leurs instants |
| `gameplay_interest_score` | 0 à 1 |
| `visual_potential_score` | 0 à 1 : lisibilité en 9:16, action regroupée, contraste |
| `confidence` | 0 à 1 |
| `ranking_factors` | `unexpectedness`, `visual_clarity`, `intensity`, `narrative_completeness`, `rarity`, `standalone_value`, chacun 0 à 1, **gardés séparés** |
| `narrative_context` | `setup_start`, `event_start`, `peak_time`, `resolution_end` (horodatages réels), `before`, `after` (ce qui se voit avant et après) |
| `recommended_clip_format` | `CRAZY_GAMEPLAY`, `UNEXPECTED_EVENT`, `GTA_DISCOVERY`, `FUNNY_MOMENT`, `STORY_DRIVEN` ou `null` |
| `reason` | pourquoi ce moment intéresse, en une phrase |
| `assessor` | `claude_skill`, `ollama_vision`, `fake` ou `none` |

Invariants vérifiés : `setup_start ≤ event_start ≤ peak_time ≤ resolution_end`, tout dans la fenêtre analysée, tout dans la durée du VOD ; aucun score de sélection (`clip_score`) dans ce contrat, refusé par le schéma.

## 5. Classement et doublons
- **Ordre** : pour ranger la présélection et la sortie, le module calcule un ordre à partir des six facteurs (poids réglables, égaux par défaut). Cet ordre sert à **trier**, il n'est pas un score éditorial : il n'entre jamais dans `clip_score`, et les six facteurs restent visibles.
- **Rareté** : fréquence de la même catégorie dans le VOD (une dixième poursuite est moins rare que la première) et écart aux pics habituels de ce live.
- **Doublons** : deux moments qui se chevauchent à plus de 50 %, ou dont les pics sont à moins de 8 s dans la même catégorie, n'en font qu'un (on garde le mieux noté et on élargit ses bornes) ; une poursuite qui finit en crash reste **un** moment de catégorie principale `police_chase` avec le crash comme pic.

## 6. Intégration éditoriale (dans la fusion, pas dans le module)
- Chaque `GtaMoment` devient un POI de catégorie `gameplay_moment` avec ses scores.
- **Candidate Fusion** rapproche, par recouvrement temporel et décalages mesurés :
  - réactions du streamer (de 1 s avant le pic à 8 s après) ;
  - réactions du chat (du début du moment jusqu'au retard du chat mesuré, + 10 s) et prédictions vérifiées (avant le début) ;
  - lignes de transcription qui recouvrent le moment ;
  - pics de la heatmap.
  Chaque rapprochement est écrit avec sa preuve dans `correlations` (champ facultatif de `MapEntry`).
- **Un moment sans chat ni réaction verbale reste qualifié** si `gameplay_interest_score` et `confidence` dépassent les seuils du profil : la règle de présélection de la fusion le garantit, et un test le vérifie.
- Le GTA Strategist reçoit les moments comme indices, avec leurs facteurs et leurs preuves ; il décide.

## 7. Cache et coûts
- **Empreinte de la source** : taille, durée, et hachage de trois blocs de 1 Mo (début, milieu, fin) ; pas de hachage du fichier entier.
- Signaux de l'étage 1 : `gta/moments/signals_<empreinte>_<réglages>.npz`, recalculés seulement si la source ou les réglages changent.
- Évaluations : `gta/moments/cache/<clé>.json`, clé = empreinte + fenêtre arrondie à 0,1 s + version des règles + évaluateur + version du prompt ; seules les réponses valides y entrent. Relancer le classement ne relance aucune évaluation.
- Estimation pour 3 h de VOD : décodage basse définition environ 6 à 10 min (le poste principal), calculs d'image et de son environ 2 min, 30 à 40 fenêtres évaluées. Les temps réels seront mesurés en phase 2.

## 8. Tests (vidéos synthétiques FFmpeg, évaluateur `FakeAssessor`)
1. Panoramique seul sur une image texturée : **aucun** moment.
2. Flash chaud + clic sonore : fenêtre ouverte, indice `crash_explosion`.
3. Objet qui traverse l'image sans mouvement de caméra : mouvement local détecté.
4. Carré alternant rouge et bleu à 3 Hz + mouvement : indice `police_chase`.
5. Écran noir puis menu figé : exclus.
6. Deux pics à 4 s d'écart, même catégorie : un seul moment.
7. Réponse de l'évaluateur citant une image inexistante : refusée.
8. Moment sans chat ni parole avec intérêt élevé : présent dans la présélection de la fusion.
9. Cache : seconde exécution sans aucune évaluation ni décodage.
10. Facecam masquée : un visage qui bouge dans la facecam n'ouvre pas de fenêtre.

## 9. Limites
- Sans évaluation visuelle, le module ne sait que dire « quelque chose de fort se passe ici » : la catégorie et la description viennent de l'étage 2.
- Les indices de catégorie (gyrophares, flashs) sont des heuristiques ; leur précision sera mesurée sur le premier VOD réel.
- Rien de l'interface de GTA 6 (minicarte, indicateurs) n'est codé en dur : si une zone d'interface s'avère utile, elle sera ajoutée en configuration après observation d'un vrai VOD.
