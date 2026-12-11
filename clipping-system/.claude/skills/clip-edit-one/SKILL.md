---
name: clip-edit-one
description: Crée ou modifie le plan d'édition d'un seul clip (ex. « rends clip_003 plus dramatique », « enlève la musique de clip_005 », « ajoute un texte à 0:12 »). Utiliser pour retoucher un clip sans refaire les autres.
argument-hint: <projet> <clip_id> [consignes]
---

# /clip-edit-one : un clip

Projet, clip et consignes : $ARGUMENTS

1. Si `edit/<clip>.edit.json` n'existe pas : suivre le skill `clip-edit` pour ce seul clip.
2. Sinon : lire le plan actuel, `edit/analysis/<clip>.md`, et la planche d'aperçu si elle existe
   (`previews/<clip>_preview_sheet.jpg`). Appliquer seulement la consigne ; ne pas réécrire le reste.
3. `clipper edit validate <projet> <clip>` jusqu'à 0 erreur. Chaque version validée est gardée dans `edit/history/`.
4. `clipper preview <projet> <clip>` et montrer la planche `previews/<clip>_preview_sheet.jpg`.
5. Rappeler qu'un plan modifié doit être réapprouvé avant le rendu final.
