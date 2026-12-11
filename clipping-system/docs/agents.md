# Sélection multi-agents locale

Couche optionnelle entre les signaux (`clipper signals`) et le plan de clips (`clip-plan/clip_plan.json`). Elle
propose un plan au format existant sans jamais écraser le plan en place. Tout tourne en local avec Ollama et Python,
sans service cloud.

## Flux

```
transcription Whisper + signaux (signals.json)
  → POI Generator         poi.py             points d'intérêt par catégorie, fusion des POI voisins
  → Context Expander      poi.py             fenêtre 60 s avant / 20 s après, phrases entières, budget de jetons
  → agents d'analyse      humor.py           humour : setup, payoff, réaction, humor_score, confidence
                          value_agents.py    business : valeur, sujets, citation exacte ; histoire : arc, conclusion
  → Candidate Fusion      candidate_fusion   carte des candidats, scores bruts, références vérifiées, présélection
  → Clip Strategist       clip_strategy.py   bornes, citation d'ouverture, critères notés, clip_score, choix
  → Clip Critic           clip_critic.py     APPROVE / REVISE / REJECT, une révision automatique au plus
  → validation Python     clip_verifier.py   contraintes bloquantes, calage au mot et aux silences
  → agents/clip_plan.json                    format de clip_plan.json, à reprendre avec `clipper agents adopt`
  → extraction, montage, QC (inchangés)
```

### Détection et sélection séparées

| | Détection (humour, business, histoire) | Sélection (Strategist, Critic, validation) |
|---|---|---|
| Question | Où se trouve un moment drôle, utile, une histoire ? | Lequel fait un bon clip autonome ? |
| Produit | `humor_score`, `business_value_score`, `story_score`, `confidence`, bornes | critères, `clip_score`, décision |
| N'a pas le droit de | calculer un `clip_score`, juger la viralité, choisir le nombre de clips | modifier un score de détection |

Un `clip_score` dans une sortie de détection est refusé par le schéma. Le Strategist reçoit les scores de détection
comme indices, et le choix final repose sur `clip_score`. Un moment très drôle mais dépendant du live est donc
écarté, alors qu'un conseil business clair avec un `humor_score` faible peut être retenu (tests
`test_agents_selection.py`).

## Scores (jamais fusionnés en un score unique)

| Score | Produit par | Rôle |
|---|---|---|
| `hot_zone_score` | `clipper signals` | région chaude (chaleur maximale de la fenêtre) |
| `audience_score` | signaux | revisionnage, commentaires horodatés, chat |
| `audio_score` | signaux | rang de l'énergie audio |
| `laughter_score` | (aucun détecteur) | toujours `null` aujourd'hui, voir les limites |
| `humor_score`, `confidence` | agent humour | potentiel humoristique estimé |
| `business_value_score`, `story_score` | agents business et histoire | valeur pour l'audience, arc narratif |
| `clip_score` | Python, d'après les critères du Strategist | qualité du clip autonome |

`clip_score` est la moyenne pondérée des critères notés par le Strategist (accroche, autonomie, valeur, chute,
rythme). Les poids sont égaux tant qu'aucun benchmark ne justifie autre chose (`agents.strategy.criteria_weights`).

## Contrats JSON

Les modèles pydantic de `agent_contracts.py` font foi. `clipper agents schema` en génère les schémas Draft 2020-12
dans `schemas/` (objets fermés : `additionalProperties: false`). Le test `test_agent_contracts.py` vérifie que les
fichiers versionnés correspondent au code.

| Fichier | Contenu |
|---|---|
| `humor_candidate.json` | candidat soumis aux agents : POI, fenêtre, focus, signaux, transcription, troncature signalée |
| `humor_event.json` | sortie de l'agent humour ; frontière inconnue = `null`, ordre setup ≤ payoff ≤ réaction |
| `business_assessment.json`, `story_assessment.json` | sorties des deux autres agents |
| `candidate_map.json` | carte fusionnée : scores bruts, références vers les évaluations, présélection |
| `clip_selection.json`, `clip_review.json` | choix du Strategist, décisions du Critic |
| `clip_plan.json` | plan du pipeline existant (format inchangé) |

Chaque sortie de modèle passe par cinq contrôles avant d'entrer dans le pipeline. D'abord la lecture du JSON, puis
le schéma, déjà imposé à Ollama par `format`. Viennent ensuite les règles métier : horodatages dans l'extrait et dans
l'ordre, citation présente mot pour mot, promesses interdites, durée. Puis les références (identifiants uniques,
renvois existants), enfin la compatibilité avec l'étape suivante (validateur de plan). Une sortie rejetée
déclenche une seule nouvelle tentative, avec la liste des erreurs. Si elle échoue encore, l'échec est consigné et
la sortie est écartée.

## Règles éditoriales (`config/editorial.yaml`, profil `hoodrich`)

| Nature | Où | Exemples |
|---|---|---|
| Critères de sélection | prompts du Strategist et du Critic | accroche dans les 1 à 2 s, clip autonome, priorités crédit, financement, business, opinions, questions, histoires |
| Contraintes bloquantes | Python (`clip_verifier.py`), aucun score ne les contourne | promesses de financement, d'approbation, de revenus (expressions régulières) ; contexte nécessaire au-delà de `low` ; citation d'ouverture introuvable ou commençant plus de `hook_max_s` après le début |
| Contraintes de montage | rapport seulement | cadre Kick, pas de filigrane d'IA, sous-titres lisibles, temps morts retirés, effets sobres |

Ce que le système ne peut pas vérifier est écrit tel quel dans le rapport : l'originalité (pas le montage d'un
autre clipper), les droits, et la fidélité du sens au-delà des citations exactes, que le Critic juge sans la
prouver.

## Orchestration et coûts

- Un seul modèle Ollama pour tous les agents (prompts et schémas distincts), un appel à la fois
  (`max_concurrent: 1`) : un seul modèle chargé, pas de saturation des 4 Go de VRAM.
- Les agents d'un même candidat partagent le début du message (consigne commune puis transcription) ; la tâche vient
  en dernier, ce qui permet à Ollama de réutiliser le préfixe déjà évalué.
- Filtrage : un agent ne tourne que si le candidat porte une catégorie qui le concerne (`agents.gating`).
- Cache : `agents/cache/<agent>/<empreinte>.json`. L'empreinte couvre le modèle, l'agent, le prompt, le schéma de
  sortie, la limite de jetons et les données d'entrée. Seules les sorties valides y entrent. Une analyse
  interrompue reprend là où elle s'était arrêtée, et changer un seuil de sélection ne relance aucun appel.
- `agents/run.json` : statut, durée, appels, réponses du cache, nouvelles tentatives, échecs, jetons par étape,
  mémoire du modèle chargé, coût cloud (0).
- Adresse non locale refusée sauf `allow_remote: true` explicite.

## Commandes

```powershell
.\.venv\Scripts\clipper.exe agents poi <projet>       # POI et candidats, aucun appel au modèle
.\.venv\Scripts\clipper.exe agents analyze <projet> [--only humor] [--model …]
.\.venv\Scripts\clipper.exe agents select <projet> [--profile hoodrich]
.\.venv\Scripts\clipper.exe agents run <projet>       # tout, reprise depuis le cache
.\.venv\Scripts\clipper.exe agents status <projet>    # diagnostic sans rien relancer
.\.venv\Scripts\clipper.exe agents adopt <projet> [--force]   # agents/clip_plan.json → clip-plan/clip_plan.json
.\.venv\Scripts\clipper.exe agents bench <projet>     # mesures face à benchmark/references/<projet>.json
.\.venv\Scripts\clipper.exe agents models             # modèles installés et chargés
.\.venv\Scripts\clipper.exe agents schema             # régénère schemas/
```

`adopt` refuse de remplacer un plan qui contient des clips approuvés sans `--force`, et l'ancien plan reste dans
`clip-plan/history/`. Le plan adopté passe ensuite par `clipper plan validate`, puis par l'approbation humaine
habituelle.

## Fichiers produits (`projects/<projet>/agents/`)

`candidates.json`, `candidate_map.json`, `selections.json`, `reviews.json`, `clip_plan.json`, `report.md`,
`run.json`, `benchmark.json`, `cache/`.

## Benchmark

`benchmark/references/` contient les moments retenus de deux projets de types différents : un live IRL et jeu, et un
podcast à deux voix. Ce sont des sélections approuvées par l'utilisateur, pas des annotations exhaustives : la
précision mesurée est une borne basse. `clipper agents bench` mesure :

- le rappel et la précision des zones chaudes actuelles, des POI, des fenêtres analysées et de la présélection ;
- la précision et le rappel de la sélection finale, et l'écart des bornes ;
- l'approbation et la révision par le Critic ;
- le temps, les appels, les jetons et le coût.

## Limites connues

- Pas de détecteur de rires : `laughter_score` reste `null`. YAMNet demanderait TensorFlow ou un modèle ONNX à
  télécharger ; onnxruntime est installé, le modèle non.
- Les agents ne voient que la transcription : un moment purement visuel (chute, geste) est ignoré, avec la raison
  écrite dans `candidates.json`.
- Le cadre Kick n'est pas géré par le moteur de rendu.
