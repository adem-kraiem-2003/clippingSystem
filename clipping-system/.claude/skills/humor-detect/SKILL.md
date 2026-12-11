---
name: humor-detect
description: Lance la détection des moments drôles (et, si demandé, business et histoire) d'un projet de clipping avec les agents Ollama locaux, puis lit la carte des candidats. Détection seulement, jamais la sélection des clips. Utiliser après `clipper signals`.
argument-hint: <projet>
---

# Détection de l'humour (agents locaux)

Projet : $ARGUMENTS. Commandes depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

1. `clipper agents poi <projet>` : points d'intérêt et candidats, sans appel au modèle. Les POI sans parole sont
   ignorés avec leur raison : ils relèvent des planches d'images (`clipper frames`).
2. `clipper agents analyze <projet> --only humor` : l'agent humour cherche punchline, ironie, sarcasme, absurde,
   réaction, anticlimax, contraste, révélation ou taquinerie. Il donne `humor_score`, `confidence`, `humor_type` et
   les bornes setup, payoff et réaction (`null` si inconnues). Sans `--only`, les agents business et histoire
   tournent aussi.
3. Lire `projects/<projet>/agents/report.md` (carte des candidats) ou `agents/candidate_map.json`.

La détection ne choisit pas les clips : un `humor_score` élevé n'est pas une sélection. La sélection passe par
`clipper agents select` (Clip Strategist, Clip Critic, validation) ou par le skill `clip-analyze`.

Les appels déjà faits sont en cache : relancer après une interruption reprend où l'analyse s'était arrêtée.
`clipper agents status <projet>` montre les appels, les échecs et le temps. Détails : `docs/agents.md`.
