---
name: clip-plan
description: Affiche, modifie, approuve ou rejette les clips du Clip Plan d'un projet de clipping (supprimer un clip, décaler un début ou une fin, changer un titre ou un hook, ajouter un clip). Utiliser dès que l'utilisateur veut retoucher le plan avant l'extraction.
argument-hint: <projet> [modifications]
---

# /clip-plan : retoucher le Clip Plan

Projet et demande : $ARGUMENTS

Commandes depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

- **Afficher** : `clipper plan show <projet>`, ou `clipper status <projet>` pour voir aussi l'extraction.
- **Approuver** : `clipper plan approve <projet> clip_001 clip_003`, ou `--all` pour tous les clips non rejetés.
- **Rejeter** : `clipper plan reject <projet> clip_002`. Le clip reste dans le plan mais n'est pas extrait.
- **Supprimer, décaler, renommer, ajouter** : éditer `projects/<projet>/clip-plan/clip_plan.json`.
  - Modifier `start` et `end` en secondes. Ne pas toucher `snapped` ni `duration` : ils sont recalculés.
  - Pour trouver un moment précis, chercher le texte dans `transcript/transcript.txt`.
  - Nouveau clip : prochain identifiant libre, `status` à `proposed`, tous les champs remplis.
  - Un clip modifié repasse en `proposed`, sauf si l'utilisateur demande de l'approuver.
- **Toujours finir** par `clipper plan validate <projet>` et montrer le résultat. Chaque version validée est
  gardée dans `clip-plan/history/` (nom : date + empreinte du plan).
- **Refaire l'extraction d'un seul clip** après modification : `clipper extract <projet> clip_002 --force`.
