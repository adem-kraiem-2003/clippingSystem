---
name: clip-extract
description: Extrait avec FFmpeg les clips approuvés d'un projet de clipping dans clips_raw/, sans jamais modifier la source.
argument-hint: <projet> [clip_001 …] [--force]
disable-model-invocation: true
---

# /clip-extract : clips bruts

Arguments : $ARGUMENTS

1. Depuis `D:\clipping-system` : `.venv\Scripts\clipper.exe extract <projet> [clips] [--force]`.
2. Si la commande refuse :
   - « plan modifié depuis la dernière validation » : lancer `clipper plan validate <projet>`, montrer le
     résultat, puis relancer l'extraction ;
   - « aucun clip approuvé » : demander à l'utilisateur quels clips approuver (skill `clip-plan`).
3. Rapporter chaque clip (`ok`, `skipped` si déjà à jour, `failed` avec la raison) et le dossier
   `projects/<projet>/clips_raw/`. Chaque clip a son `_words.json` (timestamps recalés à 0) pour le montage.
4. Rappeler ce que `REPORT.md` dit des droits si leur statut est « unknown ».
