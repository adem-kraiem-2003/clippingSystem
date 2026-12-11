---
name: clip-render
description: Rend en 1080x1920 les clips dont l'utilisateur a approuvé l'aperçu, puis lance le contrôle qualité complet. Utiliser quand l'utilisateur valide ses aperçus.
argument-hint: <projet> [clip_001 …]
disable-model-invocation: true
---

# /clip-render : rendu final

Projet et clips : $ARGUMENTS

1. Approbation : seul l'utilisateur décide. Approuver exactement les clips qu'il cite (ou tous s'il dit « tous »)
   avec `.venv\Scripts\clipper.exe edit approve <projet> clip_001 …` ou `--all`. La commande refuse un clip dont
   l'aperçu n'est pas à jour : relancer `/clip-preview` d'abord.
2. `clipper render <projet> [clips]` : rendu 1080x1920 (H.264, AAC, −14 LUFS) dans `clips_final/<clip>_final.mp4`,
   puis contrôle qualité avec réécoute Whisper des sous-titres (`--no-sync` pour la sauter). Refusé pour un clip
   non approuvé ou modifié depuis son approbation.
3. Rapporter chaque clip : statut, chemin, QC (`qc/<clip>_final.qc.json` : format, durée, volume, silences, images
   noires ou figées, textes dans la zone sûre, visage cadré, synchro ; avec une campagne : filigrane présent sur
   toute la durée, lisible et non recouvert). Un `fail` bloque ; un `warn` se juge. Avec une campagne, le rendu
   final est refusé tant que le filigrane n'est pas le fichier officiel ; l'installer change l'empreinte du plan,
   donc les aperçus sont à refaire et à réapprouver.
4. Rappeler ce que `REPORT.md` dit des droits et de la transformation de chaque clip.
