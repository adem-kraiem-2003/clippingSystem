---
name: clipping-playbook
description: Savoir-faire de montage de Shorts de clipping (TikTok / Instagram / YouTube Shorts) avec HyperFrames, acquis sur la campagne Juvon (oct. 2026) : styles de montage (Pop maison, podcast avec recadrage sur celui qui parle, interview + gameplay, Kinetic Type, sobre, inserts explicatifs), types de caméra, B-roll, images explicatives, sons, mastering, contrôles, publication. À utiliser pour monter un Short, démarrer une nouvelle campagne de clipping ou choisir un style, une caméra, un B-roll.
---

# Playbook de clipping (HyperFrames)

Le guide complet est dans `D:\hyperframes-clipping\juvon-shorts\PLAYBOOK.md` (lire en premier ; images d'exemple dans
`D:\hyperframes-clipping\juvon-shorts\docs\styles\`). Dépôt git local du même dossier : code, guide et skills (les vidéos y sont ignorées).
**Version la plus récente** des outils et du guide : `D:\hyperframes-clipping\opb-shorts` (clone de juvon-shorts, campagne
MasterClass du 31 oct. 2026) : en plus, clips officiels déjà verticaux (`build_opb.py`), schémas explicatifs en carte
(`graphics.py`, PLAYBOOK §3.10), transcription sans projet clipper (`transcribe_local.py`), contrôle par campagne (`check_opb.py`).

## Ordre de lecture
1. `PLAYBOOK.md` : carte rapide, chaîne de production, styles (§3), caméras (§4), B-roll et images (§5), son (§7), contrôles (§8), leçons (§9).
2. Skills du projet, dans `D:\hyperframes-clipping\juvon-shorts\.claude\skills\` : `hf-short-edit` (déroulé d'un montage), `hf-style-library` (tous les appels), `hf-cc0-images` (images et sons libres), `shorts-hook-retention` (hook et rétention), `juvon-publish-sheet` (fiche de publication).
3. Mémoire : `clipping_playbook.md`, `juvon_house_style_checks.md`, `clipping_system.md`.

## Démarrer une nouvelle campagne
- Lire les règles de la campagne et les traduire en contrôles (`tools/check_rules.py` : durée, part de la personne à l'écran, gros mots, niveau sonore).
- Choisir **un style par série** (Pop maison par défaut ; podcast pour une interview à deux ; sobre pour le sentimental).
- Créer un `tools/build_<série>.py` en copiant le plus proche : `build_deserve.py` (talking head + B-roll), `build_podcast.py` (interview à deux), `build_free.py` (interview + gameplay), `build_pro_00X.py` (styles du catalogue).
- Indexer le B-roll de la personne (`assets/broll_index.json`, `tools/broll_index.py`).

## Règles permanentes de l'utilisateur
- Aucun téléchargement sans accord explicite (nom, source, taille) ; rien de payant, tout en local.
- Ne jamais approuver (`clipper edit approve`) ni commiter à sa place sans demande ; jamais `git add -A`.
- Texte affiché = mot dit ; gros mots bipés et censurés ; pas d'image négative ; la personne à l'écran 75 % si la campagne l'exige.
- HyperFrames **0.8.141** figé ; ne pas modifier `D:\clipping-system` ni la copie AURION.
- Licences d'images : l'utilisateur les ignore pour un partage Instagram / TikTok, mais la source est toujours notée ; ne pas affirmer qu'un montage est « libre de droits ».
- Musique libre de droits seulement ; sons de mèmes refusés.
- Écrire chaque prompt en entier ; scripts parlés, naturels.
