---
name: clip
description: Démarre un projet de clipping depuis une URL ou un fichier vidéo local et va jusqu'au Clip Plan proposé (acquisition, transcription, sélection). S'arrête avant l'extraction pour que l'utilisateur valide.
argument-hint: <URL | chemin du fichier vidéo>
disable-model-invocation: true
---

# /clip : de la source au Clip Plan

Source : $ARGUMENTS

Toutes les commandes se lancent depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

1. **Acquisition** : `clipper new "<source>"`. Noter le nom du projet affiché.
   - URL : le téléchargement peut durer plusieurs minutes. Le lancer en arrière-plan et suivre sa progression.
   - Fichier local : il est référencé, jamais copié.
   - Si l'utilisateur précise les droits (sa propre chaîne, autorisation écrite, licence), les reporter dans
     `projects/<projet>/project.json` → `rights` (`status` : own, licensed, permission, creative_commons ; `notes`).
2. **Transcription** : `clipper transcribe <projet>`. Environ 20 à 30 fois plus rapide que le temps réel sur le GPU.
3. **Signaux** : `clipper signals <projet>` (revisionnage YouTube, commentaires horodatés, énergie audio ;
   `--chat` pour le chat d'un live, plus long). Fichier local : seule l'énergie audio est disponible.
4. **Sélection** : suivre le skill `clip-analyze` (transcription annotée, zones chaudes, planches d'images)
   pour écrire `projects/<projet>/clip-plan/clip_plan.json` et le faire valider par `clipper plan validate <projet>`.
5. **Point de contrôle** : présenter le plan, signaler si les droits sont « unknown », puis s'arrêter.
   L'utilisateur approuve, modifie ou rejette (skill `clip-plan`). Ne pas lancer l'extraction.
