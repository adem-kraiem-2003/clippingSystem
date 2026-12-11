---
name: clip-edit-review
description: Relit les aperçus d'un projet de clipping (planches, comparaison brut/édité, contrôle qualité) et propose des corrections précises des plans d'édition. Utiliser après /clip-preview.
argument-hint: <projet> [clip_001 …]
---

# /clip-edit-review : relecture des aperçus

Projet et clips : $ARGUMENTS

Pour chaque clip prévisualisé :

1. Lire `qc/<clip>_preview.qc.json`, `edit/<clip>.edit.json`, puis regarder `previews/<clip>_preview_sheet.jpg`
   et `previews/<clip>_compare.jpg`. Au besoin, planche d'un intervalle précis de l'aperçu :
   `D:\tools\ffmpeg\bin\ffmpeg.exe -ss 12 -t 4 -i previews/<clip>_preview.mp4 -vf fps=2,scale=270:-2,tile=4x2
   -frames:v 1 <fichier>.jpg`.
2. Chercher : visage coupé ou décentré, sujet absent du cadre, texte illisible ou trop court (moins de 1,5 s
   pour une ligne), texte qui répète les sous-titres, accroche faible, coupe qui casse une phrase, fin qui traîne,
   musique ou effets hors propos, avertissements QC.
3. Proposer une liste par clip : problème constaté → changement exact dans le JSON (champ, valeur, ancre).
4. Si l'utilisateur accepte (ou l'a demandé) : modifier les JSON, `clipper edit validate`, `clipper preview`,
   puis montrer les nouvelles planches.
