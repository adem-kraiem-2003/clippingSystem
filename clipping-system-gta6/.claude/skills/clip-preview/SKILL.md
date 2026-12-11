---
name: clip-preview
description: Génère les aperçus basse résolution (540x960) des plans d'édition d'un projet de clipping, avec planche d'images, comparaison brut/édité et contrôle qualité. Utiliser avant tout rendu final.
argument-hint: <projet> [clip_001 …]
---

# /clip-preview

Projet et clips : $ARGUMENTS

1. Depuis `D:\clipping-system` : `.venv\Scripts\clipper.exe preview <projet> [clips]`. Déjà à jour : `skipped`.
   Ajouter `--sync` pour vérifier à l'oreille (Whisper) que les sous-titres tombent sur la parole.
2. Pour chaque clip, regarder `previews/<clip>_preview_sheet.jpg` (moments clés : accroche, textes, zooms, cartes,
   fin) et `previews/<clip>_compare.jpg` (brut à gauche, édité à droite, mêmes instants).
3. Rapporter : chemin exact de `previews/<clip>_preview.mp4`, statut QC (`qc/<clip>_preview.qc.json`), ce qui
   fonctionne et ce qui gêne à l'image (cadrage, texte, rythme). Avec une campagne : la position du filigrane sur
   la planche, son contraste (`filigrane lisible`) et s'il est de substitution (aperçu seulement).
4. S'arrêter : l'utilisateur regarde les aperçus. Corrections : `/clip-edit-review` ou `/clip-edit-one`.
   Validation : `/clip-render`.
