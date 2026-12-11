# Rapport : phase 3 (sélection éditoriale GTA)

19 nov. 2026. Branche `gta6-livestream`, dossier `D:\clippingsystem\clipping-system-gta6`. **Rien n'est commité**, rien n'a été téléchargé.

## 1. Choix d'intégration (pour que le podcast ne change pas)
- **Fusion GTA à part** (`gta_candidates.py`) : les contrats existants exigent au moins une ligne de transcription par candidat (`HumorCandidate.transcript`), ce qui excluait les moments de jeu muets. La fusion GTA lit les fichiers des étapes précédentes et a ses propres contrats.
- **Plan éditorial dans un fichier annexe** (`clip-plan/gta_plan.json`) plutôt que des champs ajoutés au plan de clips : l'empreinte d'un plan (`plan_hash`) est calculée sur son contenu complet ; un champ ajouté, même vide, aurait invalidé l'approbation de tous les plans podcast existants.
- **Deux retouches gardées dans `plan.py`**, actives seulement pour un projet marqué GTA (`clipper gta use`) : un clip sans parole est accepté (`min_words: 0` dans `config/gta.yaml`) ; les blocages GTA s'ajoutent à `plan validate` et `plan approve`. Pour un projet podcast, rien ne change (test : le même clip muet reste refusé).
- **Profil `gta6_livestream`** ajouté à `config/editorial.yaml` avec les champs existants ; les profils `generic` et `hoodrich` sont identiques. Le test d'empreintes accepte désormais un **ajout** (nouveau profil, nouveau schéma) mais toujours aucune modification d'une entrée de référence.

## 2. Ce qui est fait
| Fichier | Rôle |
|---|---|
| `gta_predictions.py` (nouveau) | vérification sémantique R4 : antériorité, même chose prédite (lexique d'actions → catégories de moment), spécificité (`prior_similar` ≤ 3), confirmation indépendante (moment regardé par Claude ou mot du streamer, jamais le chat seul), horizon de 60 s ; verdicts `confirmed`, `unconfirmed`, `contradicted`, `ambiguous` avec le détail de chaque contrôle |
| `gta_candidates.py` (nouveau) | fusion : chaque moment de jeu est rapproché des réactions du streamer (1 s avant à 8 s après le pic), des pics de chat (jusqu'au retard du chat + 10 s), des prédictions, des questions auxquelles le streamer répond, de la transcription et de la heatmap ; chaque rapprochement porte sa preuve ; scores de détection séparés ; qualification par l'une de quatre voies (jeu fort, réaction, chat collectif, prédiction confirmée, ou question avec réponse) ; candidats sans chevauchement (le plus fort garde sa place) ; **retard naturel du chat mesuré** (R3.3) par corrélation entre réactions et afflux d'auteurs, rapporté, jamais utilisé pour avancer un message |
| `gta_plan.py` (nouveau) | contrat `GtaPlan` (format, objectif, structure narrative, critères, citations, prédiction, facecam, chat affiché, raison) ; `clip_score` GTA calculé ici seulement, à partir des critères du Strategist ; tous les blocages |
| `plan_profiles.py` (nouveau), `plan.py` (2 retouches gardées) | profil du projet pour la validation du plan |
| `config/gta.yaml` (section `selection`), `config/editorial.yaml` (profil `gta6_livestream`) | seuils, rapprochements, lexique actions → catégories, poids des critères, formats |
| `cli_gta.py` | `clipper gta use`, `gta predictions`, `gta candidates`, `gta plan-check` |
| `.claude/skills/clip-analyze/gta.md` (+ renvoi dans `SKILL.md`) | le GTA Strategist : lire `gta/candidates.md`, regarder les images utiles, écrire `clip_plan.json` + `gta_plan.json`, valider |
| `schemas/` (3 nouveaux) | `gta_candidates`, `prediction_checks`, `gta_plan` |

**Blocages Python** (erreur = plan refusé, quel que soit le score) : entrée éditoriale et raison pour chaque clip ; structure narrative dans l'ordre et dans le clip (chute incluse) ; chat cité exactement (identifiant et texte de `chat.jsonl`), message dans le clip ; prédiction seulement `confirmed`, pour ce moment, message et événement dans le clip ; formats qui exigent du chat ou une réaction mesurée ; chat affiché seulement s'il apporte quelque chose ; facecam seulement trouvée **et validée** ; pas de chevauchement ; pas de teaser dans un plan d'édition ; durée maximale ; allégations interdites du profil (« leaked », « confirmed by Rockstar »…).

## 3. Tests
| Contrôle | Résultat |
|---|---|
| Les 8 scénarios (`test_gta_selection.py`) | **19 tests réussis** : 1. jeu drôle muet sans chat qualifié et validé (et refusé sur un projet podcast) ; 2. forte réaction ; 3. prédiction confirmée acceptée, et quatre cas refusés (idée en boucle, rien dans l'horizon, moment pas encore regardé, événement trop tard) ; 4. réaction collective qualifiée, le même volume en spam jamais ; 5. question du chat à laquelle le streamer répond, citation exacte acceptée, réécrite refusée ; 6. sans facecam (ou non validée) : mise en page avec facecam refusée ; 7. chat inutile jamais affiché même avec facecam ; 8. longue séquence : candidats sans chevauchement, meilleur moment retenu, clips qui se chevauchent refusés ; plus raison obligatoire, teaser et allégation refusés, chute hors du clip refusée, retard du chat mesuré (6 s) |
| Une prédiction non confirmée ne donne jamais un `CHAT_PREDICTION` | vérifié (5 tests) |
| Chaque clip retenu a une raison écrite | vérifié |
| Suite complète | **746 réussis, 0 échec**, 2 désélectionnés, 3 min 17 s ; puis, après la dernière correction (bornes étendues jusqu'au message prédit), les 40 tests de sélection, contrats et empreintes : tous réussis |
| Podcast inchangé | empreintes de référence identiques ; tests existants du plan réussis |
| Bout en bout | `gta use` → `gta candidates` (un candidat qualifié par trois voies) → `gta plan-check` (`clip_score` 0,79, conforme) → `plan validate` (valide) |

## 4. Écarts par rapport au plan
- **`clip_format` et `editorial_objective`** sont dans `gta_plan.json`, pas dans `clip_plan.json` (raison au § 1).
- **Motif du Critic `chat_without_value`** : remplacé par un blocage Python (plus strict : le chat sans valeur ne peut pas être affiché du tout). Le Critic des podcasts n'est pas modifié.
- **Scores de détection dans les contrats existants** : non ajoutés ; ils vivent dans `gta/candidates.json`, lu par le Strategist GTA.
- **Agent pour la prédiction (R4.2)** : pas d'agent Ollama supplémentaire ; la « même chose prédite » repose sur le lexique et la catégorie du moment regardé par Claude, et le Strategist doit citer le message et le moment, que Python recoupe avec le verdict.
- **Strategist GTA automatique (Ollama)** : non fait ; le Strategist est Claude, via la skill. Python calcule le `clip_score` à partir de ses critères.

## 5. Limites
- Tout est vérifié sur des projets synthétiques ; le premier vrai live dira si les seuils de qualification sont bons.
- Le lexique actions → catégories est simple (par exemple, « die » ↔ échec de mission, situation dangereuse, combat).
- `clipper.exe` reste cassé tant que le venv pointe vers l'ancien dossier.

## 6. Suite
Phase 4 : mises en page adaptatives (`gameplay_pip`, `gameplay_facecam_stack`, `reaction_stack`, `gameplay_full`), fil de chat HyperFrames, stratégies `GTA_RAW` / `GTA_STANDARD` / `GTA_ADVANCED`, et le blocage du teaser branché sur le rendu.
