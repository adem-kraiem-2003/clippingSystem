# Profil GTA6_LIVESTREAM : audit de l'existant et plan d'adaptation

18 nov. 2026. **Plan à valider, rien n'est implémenté.** Ce document répond aux points 2 (audit) et « plan technique » de la mission ; les points 3 à 15 y sont traités comme une conception, pas comme du code livré.

Principe : étendre `clipping-system` (pipeline Python, contrats pydantic, plans JSON validés, rendu FFmpeg) sans nouveau moteur. Tout ce qui est propre à GTA vit dans la configuration (`config/*.yaml`) et dans des contrats nouveaux ; le cœur garde ses responsabilités.

---

## 1. Audit de l'existant

### 1.1 Chaîne actuelle (ce qui existe et fonctionne)

```
new/acquire (yt-dlp ou fichier référencé) → probe → transcribe (faster-whisper GPU, mots, segments, silences mesurés)
→ signals (heatmap YouTube, commentaires horodatés, énergie audio, nombre de messages du chat) → hot zones
→ frames (planches d'images pour que Claude voie l'écran)
→ [optionnel] agents : POI → contexte → détection (humour, business, histoire) → fusion → Strategist → Critic → vérif. Python
→ clip_plan.json (validé, calé aux mots et aux silences, approuvé par l'humain)
→ extract (clips_raw) → edit (EditPlan, vocabulaire fermé, ancré sur des mots) → resolve (RenderPlan explicite)
→ compositor (numpy/OpenCV image par image) + ASS (sous-titres) + motions HyperFrames (vidéos alpha) + audio_mix (−14 LUFS)
→ preview (approuvée par l'humain) → render → QC → campagne → REPORT.md
```

### 1.2 Brique par brique

| Brique | Fichiers | Réutilisable pour GTA | Limite pour des lives GTA |
|---|---|---|---|
| Ingestion | `acquire.py`, `ingest.py`, `probe.py` | **oui, tel quel** (yt-dlp : YouTube, Twitch VOD ; fichiers locaux référencés, jamais copiés) | Kick non couvert par yt-dlp de façon fiable : prévoir l'import d'un fichier vidéo + chat exportés ailleurs |
| Transcription | `transcribe.py` | **oui** (cache, filtre anti-hallucination, silences mesurés) | voix mêlée au son du jeu et à la musique : plus de mots manqués, plus d'hallucinations possibles sur les cris |
| Signaux d'audience | `signals.py` | **en partie** : fenêtres, chaleur, zones chaudes | le chat n'est lu que pour ses **horodatages** (`chat_offsets`) : le texte, l'auteur, les badges sont jetés ; YouTube seulement ; « non testé en réel » (README) |
| Planches d'images | `frames.py`, `sheets.py` | **oui** : c'est le canal visuel de Claude | rien d'automatique : aucun signal visuel (mouvement, action) n'est calculé |
| Détection multi-agents | `poi.py`, `humor.py`, `value_agents.py`, `agent_runtime.py`, `llm.py` | **oui** : runtime, cache par empreinte, une seule relance, Ollama local, gating par catégorie | les agents ne lisent que la transcription (« un moment purement visuel est ignoré », docs/agents.md) ; mots-clés pensés pour le business |
| Fusion et sélection | `candidate_fusion.py`, `clip_strategy.py`, `clip_critic.py`, `clip_verifier.py`, `editorial.py` | **oui** : séparation détection / sélection déjà en place, `clip_score` jamais mélangé aux scores de détection | critères du Strategist figés (`hook, standalone, value, payoff, pacing`) ; catégories `ClipCategory` sans gameplay ni chat |
| Contrats JSON | `agent_contracts.py` → `schemas/*.json` | **oui** : objets fermés (`additionalProperties: false`), test de dérive des schémas | à étendre par **ajout** (nouveaux modèles), sans casser les fichiers existants |
| Plan de clips | `plan.py` (`ClipPlan`) | **oui** : bornes calées, statut, empreinte, historique, `requested` pour une borne loin de toute parole (action muette) | pas de champ « format éditorial » ni « objectif » ; `evidence` sans scores GTA |
| Plan d'édition | `edit_schema.py`, `vocab.py`, `edit_builder.py` | **oui** : vocabulaire fermé, ancres `w_000011`, `t=`, `@start` | cadrages `track_face`, `center`, `fit_blur` seulement ; aucun objet « chat » ; `Teaser` déplace un passage en tête (à interdire pour GTA : chronologie) |
| Cadrage | `tracking.py` (YuNet), `camera.py`, `shots.py` | **en partie** : détection de visages, lissage, zone morte, coupes de plan | suppose **un** sujet plein cadre ; ne sait pas découper deux régions d'une même image (gameplay + facecam) |
| Composition | `compositor.py`, `render_models.py`, `resolve.py` | **en partie** : moteur image par image, calques B-roll (`full`, `top_half`, `overlay`), calque de motions alpha | pas de mise en page « deux régions de la source » (empilement, incrustation) |
| Motions | `motion_templates.py`, `motion_assets.py`, `config/motions.yaml` (29 gabarits HyperFrames), `motion_verify.py` | **oui** : rendu HTML → vidéo alpha en cache, vérifié par le QC | aucun gabarit de chat |
| Sous-titres | `captions.py`, `ass.py`, `styles.yaml` (6 préréglages) | **oui** (`clean`, `minimal` conviennent au gameplay) | — |
| Audio | `audio_mix.py`, `sfx_*`, `tones.py` | **oui** (sonie −14 LUFS, effets avec masquage mesuré) | — |
| QC | `qc.py`, `motion_qc.py`, `campaign_check.py`, `text_fidelity.py` | **oui** : format, noir, figé, silence, sonie, texte, filigrane, visage centré, synchro sous-titres | rien sur la facecam, la part de gameplay visible, la synchro et la fidélité du chat, l'ordre chronologique |
| Campagnes, profils, styles | `campaigns.yaml`, `editorial.yaml`, `styles.yaml` | **oui** : c'est là que GTA6 doit vivre | — |
| Remotion | `remotion-shorts/` | **non branché** au pipeline : une composition faite à la main (`Clip001.tsx`, `BestClip.tsx`) sur un clip de test | le brancher ajouterait un deuxième moteur de rendu (Node) à côté de HyperFrames |
| Tests et banc d'essai | 75 fichiers de tests, `FakeClient`, projets synthétiques (lavfi), `agents bench` | **oui** | aucune référence de live de jeu |

### 1.3 État du dépôt à noter avant tout code
`git status` montre **14 fichiers modifiés non commités** (`compositor.py`, `render.py`, `resolve.py`, `config.py`, `motion_*`, `config/*.yaml`, tests ; +230 −44 lignes). Ce n'est pas mon travail. Je ne commence l'implémentation qu'après votre décision : les commiter, les mettre de côté, ou partir d'une branche qui les inclut.

---

## 2. Ce qui manque pour GTA 6

1. **Le chat comme source éditoriale** : texte, auteur anonymisé, catégorie, lien avec l'événement et la transcription. Aujourd'hui seul le nombre de messages par fenêtre existe.
2. **Des signaux visuels et sonores de gameplay** : rien ne repère une course-poursuite, un crash ou une chute muette ; les agents ne lisent que le texte.
3. **La réaction du streamer** : pas de détecteur de rire (`laughter_score` toujours `null`), aucun indice de surprise ou de peur hors des mots.
4. **La disposition de la source** : où sont la facecam et le chat incrusté dans l'image du live.
5. **Les mises en page A à E** : le compositeur ne sait pas montrer deux régions d'une même source.
6. **Un affichage du chat** synchronisé, fidèle, lisible.
7. **Des critères de sélection propres au jeu** : complétude narrative, clarté sans contexte, chute, part du public.
8. **Des contrôles GTA** : facecam, gameplay visible, synchro et fidélité du chat, chronologie.

---

## 3. Architecture d'adaptation

```
acquire/transcribe (inchangés, réutilisés tels quels)
→ signals (étendu) ──────────────┬─ chat_ingest (nouveau) : chat brut → signals/chat.jsonl normalisé, anonymisé
                                 ├─ gameplay_signals (nouveau) : mouvement, coupes, transitoires audio par fenêtre (déterministe, sans modèle)
                                 └─ source_layout (nouveau) : régions gameplay / facecam / chat incrusté (YuNet + stabilité)
→ POI (étendu par configuration) : catégories gameplay_spike, chat_burst, reaction_marker en plus des existantes
→ détection (rappel)             : agents existants (humour, histoire) + 2 nouveaux, même runtime et même cache :
                                   reaction (streamer) et chat (moments du public), seulement sur les fenêtres retenues
→ fusion (étendue)               : scores bruts GTA ajoutés à CandidateScores, jamais fusionnés
→ sélection (précision)          : Strategist et Critic avec le profil GTA6_LIVESTREAM (critères et règles du profil)
→ vérification Python            : contraintes bloquantes du profil (chat cité mot pour mot, pas de teaser, contexte)
→ revue visuelle (Claude)        : planches d'images des seuls candidats retenus, avant approbation humaine
→ clip_plan.json (format inchangé + champs optionnels) → approbation humaine (inchangée)
→ edit : EditPlan étendu (mises en page, chat) → resolve → compositor étendu → QC GTA → preview → approbation → render
```

Règles tenues : la détection ne produit jamais de `clip_score` ; la sélection ne modifie jamais un score de détection ; Claude décide quoi couper, Python exécute ; aucune donnée de chat n'est inventée ; sans chat, la chaîne continue sur le gameplay et la transcription.

---

## 4. Le moteur d'analyse du chat

### 4.1 Acquisition et normalisation (`chat_ingest.py`, nouveau)
- Sources : replay YouTube (`live_chat`, déjà téléchargé par `fetch_chat`), replay Twitch (`rechat` via yt-dlp, **à vérifier sur un vrai VOD** : je ne l'ai pas testé), ou **fichier importé** (export JSON ou CSV d'un autre outil) par `clipper chat import <projet> <fichier>` pour Kick ou tout autre cas.
- Sortie unique `signals/chat.jsonl`, un message par ligne, contrat `ChatMessage` : `message_id`, `t` (secondes dans la vidéo source), `author` (pseudonyme stable `viewer_0042`, jamais le vrai nom dans les fichiers d'analyse), `text` (exact), `badges` (abonné, modérateur, si fournis), `paid` (don, si fourni), `source`.
- Le vrai pseudo n'est gardé que dans `signals/chat_authors.json` (table locale), pour l'afficher si et seulement si le plan d'édition le demande et que la campagne l'autorise.
- `signals.py` garde son calcul de chaleur, mais lit désormais `chat.jsonl` au lieu de seulement les horodatages.

### 4.2 Analyse déterministe, sans modèle (`chat_features.py`, nouveau)
Par fenêtre glissante et autour de chaque événement :
- **réaction collective** : nombre d'**auteurs uniques** (pas de messages), convergence lexicale (part des messages qui partagent un même jeton : « LMAO », « OMEGALUL », « no way »), comparés à la ligne de base des 5 minutes précédentes (écart normalisé) ;
- **anti-spam** : un même auteur compte une fois par fenêtre ; les messages répétés à l'identique par un même auteur, les commandes de bot (`!`), les liens et les messages d'un seul émoji sont exclus des signaux de qualité ;
- **prédiction** : motifs « he's gonna », « watch him », « bet he », « calling it », « 100% he » ; on vérifie ensuite si l'événement prédit arrive dans les 60 s ;
- **question** : point d'interrogation ou formes interrogatives, puis recherche d'une réponse du streamer dans la transcription (mots communs dans les 45 s) ;
- **mention du streamer** et **réponse** : le streamer lit le message à voix haute (recouvrement de mots avec la transcription).

### 4.3 Analyse par modèle local, seulement aux bons endroits (agent `chat`, nouveau)
L'agent reçoit une fenêtre (contexte de transcription + messages filtrés + événements détectés) et renvoie une `ChatAssessment` : messages retenus (par `message_id` : **jamais de texte réécrit**), catégorie de chacun (`funny`, `prediction`, `collective_reaction`, `challenge`, `question_answered`, `debate`, `observation`, `anticipation`, `retroactive_funny`), et les six réponses demandées : avant (`before`), pourquoi (`why`), après (`after`), réponse du streamer (`streamer_responded`, `response_t`), apport narratif (`improves_story`), compréhensible seul (`standalone`). Il produit `chat_relevance_score` et `confidence`. La vérification Python refuse tout identifiant inconnu, tout message hors de la fenêtre, toute citation qui ne correspond pas au texte source.

Le volume de messages ne fait jamais la note : `collective_reaction_score` vient des auteurs uniques et de la convergence, et `chat_relevance_score` de l'agent, qui doit justifier l'apport éditorial.

---

## 5. Détection gameplay et réaction (rappel avant tout)

| Signal | Comment | Coût |
|---|---|---|
| Mouvement de l'image | différence moyenne entre images sur la **région gameplay**, 2 i/s, 320 px de large, écart à la ligne de base locale | décodage FFmpeg seul, environ 3 à 5 min pour 3 h de live |
| Coupes et chocs visuels | `shots.scene_cuts` (déjà là) sur la région gameplay ; flashs (saut de luminance) | déjà disponible |
| Transitoires sonores | énergie et montées brusques (crash, sirène, explosion) : `energy_per_window` existe, on ajoute la dérivée | négligeable |
| Réaction vocale | énergie et hauteur de la voix sur les mots Whisper, marqueurs (« no way », « bro », « oh my god », « run ») | négligeable |
| Rire | aucun aujourd'hui ; option : modèle YAMNet ONNX (onnxruntime est installé, le modèle non : téléchargement à votre accord) | faible |
| Vérification visuelle | planches d'images (`frames.py`) des **seuls** candidats présélectionnés, lues par Claude | quelques planches par live |

Nouvel agent local `reaction` : à partir des indices et de la transcription, il qualifie la réaction (rire, surprise, frustration, peur, excitation, changement d'émotion), donne `streamer_reaction_score`, `reaction_start` et `reaction_end`. Il ne voit pas l'image : il le dit dans `reason` quand l'indice est seulement sonore.

`gameplay_interest_score` et `visual_potential_score` viennent des signaux déterministes (rangs normalisés), puis sont **confirmés ou corrigés** par la revue visuelle de Claude sur les planches, avec la raison écrite. Aucun modèle de vision local n'est requis ; un petit modèle vision-langage via Ollama est une option ultérieure (VRAM de 4 Go : à mesurer).

---

## 6. Scores (jamais fusionnés en un score opaque)

| Score | Couche | Produit par | Sens |
|---|---|---|---|
| `hot_zone_score` | détection | signals (existant) | chaleur de la fenêtre |
| `humor_score` | détection | agent humour (existant) | potentiel drôle |
| `gameplay_interest_score` | détection | gameplay_signals, confirmé par la revue visuelle | intensité et étrangeté de l'action |
| `streamer_reaction_score` | détection | agent reaction + signaux vocaux | force et sincérité de la réaction |
| `chat_relevance_score` | détection | agent chat | apport éditorial du chat (pas son volume) |
| `collective_reaction_score` | détection | chat_features (déterministe) | réaction partagée par beaucoup d'auteurs différents |
| `visual_potential_score` | détection | gameplay_signals + revue visuelle | lisibilité en 9:16, action au centre |
| `narrative_completeness_score` | sélection | Strategist (profil GTA) | mise en place, conflit, imprévu, chute, réaction présents |
| `standalone_clarity_score` | sélection | Strategist | compréhensible sans le reste du live |
| `payoff_score` | sélection | Strategist | la chute est dans le clip et elle tient |
| `clip_score` | sélection | Python | moyenne pondérée des critères du profil (poids dans `editorial.yaml`, égaux par défaut) |

Mise en œuvre : `CandidateScores` reçoit les nouveaux champs **optionnels** (`null` pour les profils existants, donc rien ne change pour les podcasts) ; le profil choisit son jeu de critères (`criteria: [hook, narrative_completeness, standalone_clarity, payoff, pacing]`) via un nouveau modèle `GtaStrategyCriteria`, l'ancien `StrategyCriteria` restant celui des autres profils. Chaque sélection garde `reason` : le Strategist doit dire pourquoi le clip mérite d'être publié, et le Critic peut le refuser pour `chat_without_value` (nouveau motif) quand le chat n'apporte rien.

---

## 7. Composition adaptative

### 7.1 Disposition de la source (`source_layout.py`, nouveau)
YuNet (déjà installé) sur ~60 images réparties dans le live : une facecam est un visage petit et **stable** dans un même rectangle (coin en général). On en déduit `regions.facecam` (rectangle), `regions.gameplay` (le reste ou l'image entière), `regions.chat_burned` (bande de texte stable, si le chat est incrusté, détectée par densité de contours) et un indice de confiance. Sortie `layout/source_layout.json` (contrat validé), **modifiable à la main** comme un plan.

### 7.2 Les cinq mises en page
Ajouts au vocabulaire `LayoutName` (les trois cadrages existants restent) :

| Mise en page | Valeur | Rendu |
|---|---|---|
| A, gameplay dominant | `gameplay_pip` | gameplay recadré en 9:16 sur 80 % de la hauteur, facecam en petite incrustation (≈ 28 % de la largeur), dans un coin sans action |
| B, gameplay + facecam | `gameplay_facecam_stack` | facecam en haut (≈ 35 %), gameplay en bas (≈ 65 %), recadrage indépendant de chaque région |
| C, chat intégré | n'importe quelle mise en page **+** calque de chat | le chat est un calque, pas une mise en page : il s'ajoute à A, B, D ou E quand il sert |
| D, réaction dominante | `reaction_stack` | facecam en haut (≈ 60 %), gameplay en bas (≈ 40 %) |
| E, gameplay plein | `gameplay_full` | recadrage 9:16 du gameplay seul (centre de l'action suivi par le mouvement, lissé, zone morte), ou `fit_blur` existant pour une action trop large |

Le choix est écrit dans le plan d'édition par `reframe.shots` (déjà prévu pour changer de cadrage dans un clip), avec sa raison. Règles du profil (vérifiées par Python) : pas de facecam détectée → A, B, D interdits ; B et D seulement si la réaction porte une part du clip (`streamer_reaction_score` au-dessus du seuil du profil) ; jamais de B « parce qu'une facecam existe ».

Code : `compositor.py` reçoit une fonction de composition à **deux régions** (deux recadrages de la même image source, collés selon la mise en page) ; `camera.py` reçoit une trajectoire « centre d'action » calculée sur la région gameplay (centroïde du mouvement, lissé avec les réglages existants). Les trois cadrages actuels ne changent pas.

### 7.3 Affichage du chat : HyperFrames plutôt que Remotion (à valider)
Le pipeline sait déjà rendre des gabarits HTML en vidéos alpha mises en cache (`motion_assets.py`), les superposer (`compositor._motion_layer`) et les vérifier au QC (`motion_qc.py`, `motion_verify.py`). Je propose un gabarit `chat_feed` dans `config/motions.yaml` plutôt que de brancher `remotion-shorts/`, qui n'est pas relié au pipeline et ajouterait un second moteur de rendu. Remotion reste disponible pour des maquettes si vous le souhaitez (point de décision n° 2).

### 7.4 Langage visuel du chat
- 3 messages visibles au plus, chacun 2,5 à 4 s (0,35 s par mot, plus 1 s), entrée glissée de 180 ms, sortie en fondu de 150 ms ;
- cartouche sombre semi-opaque (noir à 78 %), coins de 18 px, texte blanc 44 à 52 px (Inter ou la police de sous-titres), pseudonyme en gris 32 px, **affiché seulement si le plan le demande** ;
- mise en valeur d'un message clé : liseré de couleur d'accent de 4 px, sans pulsation ni particules ;
- placement dans une bande sûre (au-dessus des sous-titres, hors du rectangle d'action central et hors des boutons des plateformes) ;
- chaque message apparaît à **son heure d'origine** reportée dans le temps du clip (au plus 0,2 s d'écart), jamais avant l'événement qui le provoque ; un message dont l'heure tombe dans une coupe est retiré, pas déplacé.

Contrat d'édition : nouvelle section facultative `chat` dans `EditPlan` : `messages: [{message_id, show_author, highlight, reason}]` ; le texte affiché n'est pas écrit dans le plan, il est relu dans `chat.jsonl` au moment du `resolve` (impossible de l'altérer).

---

## 8. Style de montage et formats

Trois stratégies nouvelles dans `styles.yaml` (et `StrategyName`) :
- `GTA_RAW` : coupes et cadrage seulement, sous-titres `minimal`, ni zoom, ni effet, ni musique ;
- `GTA_STANDARD` (**par défaut du profil**) : sous-titres `clean`, au plus 2 zooms motivés par minute, effets sonores rares, aucune transition décorative, chat quand il sert ;
- `GTA_ADVANCED` : autorise quelques motions existantes (`punch_in`, `headline_text`, `stat_text`) **seulement** si le plan donne une raison narrative ; le QC refuse une motion sans raison.

Formats éditoriaux (`clip_format`, champ nouveau et facultatif du plan de clips) : `FUNNY_MOMENT`, `CRAZY_GAMEPLAY`, `STREAMER_REACTION`, `CHAT_PREDICTION`, `CHAT_VS_STREAMER`, `UNEXPECTED_EVENT`, `GTA_DISCOVERY`, `COMMUNITY_MOMENT`, `STORY_DRIVEN`, avec un `editorial_objective` d'une phrase. La campagne liste les formats voulus et leur part ; le Strategist ne propose un format que si le contenu le porte.

Bornes : la structure narrative (`setup_start`, `anticipation_start`, `event_start`, `payoff_end`, `reaction_end`, `audience_reaction_end`) remplace la structure d'humour pour ce profil ; le début se cale sur la première phrase de contexte nécessaire (ou `requested` si l'action est muette), la fin après la réaction complète ; les calages aux silences existants s'appliquent tels quels. Durée adaptative : bornes larges dans la campagne (par exemple 10 à 90 s), aucune cible forcée.

Interdits du profil (contraintes Python, pas des préférences) : `structure.teaser` (pas de passage déplacé en tête), coupe à l'intérieur d'une phrase prononcée, message de chat absent de `chat.jsonl`, texte d'accroche qui nomme un événement absent de la transcription, du chat et de la revue visuelle.

---

## 8 bis. Couche musicale sous licence

### Ce qui existe déjà (réutilisé)
- `EditPlan.music` : piste de la bibliothèque, volume (`low` −22, `medium` −17, `high` −12 dB), atténuation sous la voix, fondus, décalage.
- `assets/music/library.yaml` + `MusicAsset` : chaque piste déclare `license` (`original`, `cc0`, `cc-by`, `public-domain`, `licensed`, `user-owned`), `source`, `attribution` ; `asset_problems` refuse une `cc-by` sans attribution.
- `audio_mix.music_bed` : atténuation lissée sous la parole ; `sfx_cues.music_dips` : creux pour laisser passer un effet.
- Stratégies (`music: optional | recommended | never`) et campagnes (`audio.allow_music`).
- Aujourd'hui la bibliothèque ne contient que **trois fonds synthétiques** (« bouche-trous ») : aucune vraie musique sous licence.

### Ce que j'ajoute
1. **Licence vérifiable par piste** (champs facultatifs de `MusicAsset`, la bibliothèque actuelle reste valide) : `clearance.platforms` (youtube, tiktok, instagram), `commercial_use`, `content_id` (la piste est-elle enregistrée chez un système de détection, ce qui provoque une réclamation même avec licence), `valid_until` (licence d'abonnement), `proof` (chemin du justificatif : facture, certificat, page de licence enregistrée), `bpm` et `moods`.
2. **Choix de la musique selon le format** (dans le profil, pas dans le code) : course-poursuite → `tense`, `drive` ; moment drôle → `funny`, `light` ; découverte → `curious` ; réaction forte → **pas de musique** (la voix porte le clip). Le plan d'édition donne la raison ; le `resolve` refuse une piste dont l'humeur ne correspond pas au format.
3. **Placement musical sobre** : départ sur le début de l'action, montée possible jusqu'à la chute (point de repère `cue_s` de la piste aligné sur `event_start` ou `payoff`), coupure ou fondu après la réaction ; atténuation sous la voix du streamer **et** sous les sons forts du jeu (crash, sirène) pour ne pas les noyer ; `beats.py` (déjà là) sert seulement à vérifier qu'une coupe ne tombe pas à contretemps, pas à imposer un montage au rythme.
4. **La musique du jeu et du stream** : c'est le plus gros risque de réclamation sur un live GTA (radios du jeu, musique de fond du streamer). Le moteur mesure la présence de musique dans le son source (YAMNet si vous l'acceptez, sinon une heuristique plus faible) et :
   - n'ajoute **jamais** de musique par-dessus une musique déjà présente (deux musiques mêlées) ;
   - donne un avertissement de droits au candidat dont le son contient une musique probable, et le Strategist le sait au moment de choisir ;
   - ne cherche pas à enlever la musique d'origine (séparer la voix de la radio demanderait un modèle lourd et dégraderait la voix).
5. **Contrôles** ajoutés au QC GTA : piste présente dans la bibliothèque ; licence couvrant les trois plateformes et l'usage commercial ; licence encore valide le jour du rendu ; justificatif présent ; attribution reportée dans la légende si `cc-by` ; avertissement si `content_id: true` (prévoir la mise en liste blanche de la chaîne chez le fournisseur) ; voix toujours au-dessus de la musique (contrôle de masquage existant) ; fin en fondu. Le rapport (`REPORT.md`) liste la piste, sa licence et son justificatif.
6. **Campagne** : `audio.allow_music`, `music.allowed_licenses`, `music.required_platforms`, `music.content_id_safe_only` dans `campaigns.yaml`, pour qu'une campagne qui interdit la musique coupe la couche entière sans toucher au code.

### Ce qu'il faut de vous
Les pistes elles-mêmes : aucune musique n'est téléchargée sans votre accord, fichier par fichier. Soit une bibliothèque sous abonnement que vous possédez (justificatif et règle de liste blanche à fournir), soit des pistes libres dont la licence couvre l'usage commercial sur les trois plateformes (licence lue sur la page, pas supposée).

---

## 9. Contrôle qualité GTA (rapport par clip, à côté du QC existant)

| Contrôle | Méthode |
|---|---|
| gameplay visible et bien cadré | part de la surface occupée par la région gameplay selon la mise en page ; recadrage dans les limites de la source |
| facecam non coupée | YuNet sur la sortie : le visage reste dans le cadre facecam (réutilise `face_check`) |
| chat synchronisé | écart entre l'heure source reportée et l'apparition : ≤ 0,2 s, jamais avant |
| chat fidèle | texte affiché = texte source, au caractère près (réutilise `text_fidelity`) |
| lisibilité mobile | taille minimale et contraste du texte (réutilise `text_checks`) |
| éléments importants non masqués | calques hors du rectangle d'action central ; avertissement sinon |
| contexte narratif | la structure retenue est entièrement dans le clip (setup avant event, réaction avant la fin) |
| accroche fidèle | les mots de l'accroche existent dans la transcription, le chat ou la description visuelle validée |
| rien d'inventé | aucun texte affiché sans source (sous-titres, chat, accroche) |
| chronologie | horodatages source strictement croissants dans le montage |
| effets superflus | chaque motion ou zoom a une raison ; quotas de la stratégie |
| synchro audio | contrôle existant (`sync_check`) |

---

## 10. Tests

Projets synthétiques (comme `conftest.py`) : vidéo lavfi avec un rectangle « facecam », suivi YuNet injecté (pas de vrai visage nécessaire), transcription et `chat.jsonl` écrits à la main, réponses d'agents scriptées (`FakeClient`, jamais Ollama).

1. gameplay drôle sans chat ; 2. forte réaction du streamer ; 3. prédiction du chat suivie de l'événement ; 4. réaction collective (et le même volume en spam, qui doit perdre) ; 5. message drôle auquel le streamer répond ; 6. gameplay sans facecam (A, B, D refusés) ; 7. facecam sans chat utile (aucun chat affiché) ; 8. longue séquence à plusieurs moments (pas de chevauchement, meilleur retenu).

Plus : schémas régénérés et test de dérive, contrats GTA, synchro et fidélité du chat, composition à deux régions (pixels de contrôle aux bonnes places), interdits du profil.

**RAW, STANDARD, ADVANCED** : sur un vrai live (source à fournir), même clip rendu trois fois, planche côte à côte et rapport (durée, nombre de coupes, zooms, chat, mesures du QC). La note reste la vôtre.

---

## 11. Performances et coûts (estimations, machine actuelle : RTX 3050 Ti 4 Go)

| Étape | Estimation pour 3 h de live | Remarque |
|---|---|---|
| Transcription | ≈ 8 min (23× le temps réel mesuré) | une seule fois, en cache |
| Signaux + chat (déterministe) | 4 à 6 min | décodage basse résolution, aucune IA |
| Disposition de la source | < 1 min | 60 images |
| Agents locaux | 25 candidats × 2 à 3 agents : **≈ 60 à 75 min avec le modèle actuel** (7B, ≈ 60 s par appel car il déborde de la VRAM) | un modèle instruct de 3-4B tiendrait en VRAM (≈ 5 à 10 s par appel) : téléchargement à votre accord |
| Revue visuelle et sélection (Claude) | quelques planches et le résumé des candidats retenus | seulement la présélection |
| Rendu | inchangé par clip ; deux régions coûtent un recadrage de plus par image | |

Économies : transcription réutilisée, agents seulement sur les fenêtres retenues (gating), cache par empreinte (relancer la sélection ne rappelle aucun modèle), un seul modèle chargé, coût cloud nul hors Claude.

---

## 12. Livraison par phases (chaque phase testée, rien de cassé pour les podcasts)

| Phase | Contenu | Fichiers |
|---|---|---|
| 0 | décision sur les 14 fichiers non commités ; branche `gta6-livestream` | — |
| 1 | profil et configuration ; contrats du chat ; import et normalisation du chat ; anonymisation ; tests | `config/editorial.yaml`, `config/pipeline.yaml`, `config/campaigns.yaml` (gabarit de campagne), `src/clipper/chat_ingest.py`, `chat_features.py`, `agent_contracts.py` (ajouts), `signals.py`, `cli.py` (`chat import`), `schemas/` régénérés, tests |
| 2 | signaux gameplay et réaction ; POI GTA ; agents `reaction` et `chat` ; scores dans la fusion | `gameplay_signals.py`, `reaction_agent.py`, `chat_agent.py`, `poi.py`, `candidate_fusion.py`, `agent_orchestrator.py`, tests |
| 3 | sélection : critères GTA, Strategist et Critic du profil, vérifications bloquantes, formats, structure narrative ; plan de clips étendu | `clip_strategy.py`, `clip_critic.py`, `clip_verifier.py`, `plan.py` (champs facultatifs), skill `clip-analyze` (section GTA), tests |
| 4 | disposition de la source ; mises en page A à E ; trajectoire « centre d'action » | `source_layout.py`, `vocab.py`, `edit_schema.py`, `render_models.py`, `resolve.py`, `camera.py`, `compositor.py`, tests |
| 5 | gabarit `chat_feed`, section `chat` du plan d'édition, stratégies RAW/STANDARD/ADVANCED, **couche musicale sous licence** (licence vérifiable, choix par format, présence de musique dans la source, contrôles), QC GTA | `config/motions.yaml`, `motion_templates.py`, `config/styles.yaml`, `assets.py` (champs de licence facultatifs), `assets/music/library.yaml`, `resolve.py`, `audio_mix.py` (creux sous les sons du jeu), `qc.py` (fonctions GTA), `campaign_check.py`, `report.py`, tests |
| 6 | essai réel sur un live GTA 6 (source et chat à fournir), comparaison RAW/STANDARD/ADVANCED, exemples de plans, rapport de coûts | `docs/gta6_livestream/` |

---

## 13. Décisions à prendre avant de coder

1. **Les 14 fichiers modifiés non commités** : les commiter, les mettre de côté, ou les inclure dans la branche GTA.
2. **Rendu du chat** : gabarit HyperFrames dans le pipeline (recommandé) ou composant Remotion (second moteur).
3. **Modèles à télécharger** (accord fichier par fichier) : un LLM local de 3-4B pour réduire le temps des agents ; YAMNet ONNX pour le rire. Sans eux, tout fonctionne, plus lentement et sans détecteur de rire.
4. **Pseudonymes** : anonymisés partout par défaut, affichés seulement quand le plan le demande ; à confirmer selon les règles de la campagne (et le consentement implicite des viewers).
5. **Sources visées** : YouTube et Twitch d'abord (yt-dlp) ; Kick par import de fichiers.
6. **Une vraie source de test** : un VOD GTA 6 avec chat, pour la phase 6 (rien ne sera téléchargé sans votre accord).
7. **Musique** : quelle source de pistes sous licence (abonnement que vous avez, ou pistes libres à choisir ensemble), et la campagne autorise-t-elle la musique ajoutée.

## 14. Risques et limites
- Les agents locaux ne voient pas l'image : la compréhension visuelle repose sur des signaux simples et sur la revue de Claude des planches présélectionnées.
- Le son du jeu masque parfois la voix : transcription moins fiable, à surveiller sur la première source réelle.
- Une facecam animée, déplacée ou absente par moments rend la détection de disposition moins sûre : la sortie reste modifiable à la main.
- Le chat incrusté dans l'image source sera recadré ou laissé visible selon la mise en page ; le QC le signale s'il se double avec le chat affiché.
- Droits : les règles de la campagne (et celles de l'éditeur du jeu et de la plateforme du streamer) restent à lire dans le brief ; rien n'est publié par le système.
