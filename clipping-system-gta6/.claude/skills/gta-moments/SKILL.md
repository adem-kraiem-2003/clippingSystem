---
name: gta-moments
description: Regarde les dossiers d'images préparés par le module gta_moment_intelligence d'un live GTA 6 et écrit, pour chaque fenêtre présélectionnée, l'évaluation visuelle (catégorie, description, preuves image par image, notes). Détection seulement, jamais la sélection des clips. Utiliser après `clipper gta moments <projet>` quand des dossiers sont « à regarder ».
argument-hint: <projet>
---

# Évaluation visuelle des moments GTA (étage 2)

Projet : $ARGUMENTS. Dossier de travail : `D:\clippingsystem\clipping-system-gta6`. Tant que le venv pointe vers
l'ancien dossier, lancer les commandes avec `PYTHONPATH="D:/clippingsystem/clipping-system-gta6/src"` et
`D:\clippingsystem\clipping-system\.venv\Scripts\python.exe -c "from clipper.cli import app; app()" gta moments <projet>`.

## Étapes
1. `clipper gta moments <projet>` : signaux, présélection, et un dossier par fenêtre dans
   `projects/<projet>/gta/moments/dossiers/gtw_XXXX/` (`request.json`, `frame_01.jpg`… `frame_12.jpg`, `sheet.jpg`).
2. Pour chaque dossier listé « à regarder » (pas de `assessment.json`) :
   - lire `request.json` (fenêtre, signaux mesurés, liste des images avec leur instant exact, schéma de réponse) ;
   - regarder `sheet.jpg`, puis les images utiles une par une ;
   - écrire `assessment.json` dans le même dossier, au format `schemas/gta_visual_assessment.json`.
   - S'il existe un `errors.json` : la réponse précédente a été refusée (gardée dans `assessment.rejected.json`) ;
     corriger exactement les points listés. Une deuxième réponse refusée écarte la fenêtre.
3. Relancer `clipper gta moments <projet>` : Python vérifie chaque réponse, la met en cache, classe les moments et
   écrit `gta/moments/moments.json`.

## Règles de l'évaluation (vérifiées par Python)
- **Seulement ce qui se voit.** Jamais de son, de musique, de voix ni de paroles : l'évaluateur ne voit que des images
  (une réponse qui parle de son est refusée).
- **Preuves réelles** : chaque entrée de `visual_evidence` cite un nom d'image du dossier (`frame_07.jpg`) **et son
  instant exact** tel qu'il figure dans `request.json`, avec ce qui est visible sur cette image.
- **Horodatages** : `setup_start ≤ event_start ≤ peak_time ≤ resolution_end`, tous dans la plage du dossier, en
  secondes de la vidéo source.
- **Catégories** : `police_chase`, `crash_explosion`, `npc_behavior`, `funny_situation`, `mission_failure`,
  `rare_event`, `combat_action`, `discovery`, `vehicle_stunt`, `dangerous_situation`, `environment_interaction`,
  `cinematic_moment`, `unusual_decision` ; `unclassified` si rien d'intéressant n'est visible (menu, chargement,
  marche, plan fixe). L'indice de l'étage 1 (`hint`) n'est qu'une piste : le contredire si les images le contredisent.
- **Notes de 0 à 1**, honnêtes : `gameplay_interest_score`, `visual_potential_score` (lisible dans un cadre 9:16 ?
  action regroupée ? contraste ?), `confidence`, et les cinq facteurs (`unexpectedness`, `visual_clarity`,
  `intensity`, `narrative_completeness`, `standalone_value`). La rareté est calculée par Python.
- **Pas de décision de publication** : ni `clip_score`, ni « à publier ». Le GTA Strategist décide plus tard.
- `recommended_clip_format` : `CRAZY_GAMEPLAY`, `UNEXPECTED_EVENT`, `GTA_DISCOVERY`, `FUNNY_MOMENT`, `STORY_DRIVEN`
  ou `null` si aucun ne s'impose.
- Textes en anglais courts (`description`, `reason`, observations) ; n'inventer aucun fait absent des images.

## Ce que la skill ne fait pas
Elle ne choisit pas les clips, n'écrit pas de plan, ne valide pas la facecam (`clipper gta layout-approve` reste une
décision de l'utilisateur) et ne télécharge rien.
