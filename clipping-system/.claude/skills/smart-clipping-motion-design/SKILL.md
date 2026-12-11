---
name: smart-clipping-motion-design
description: Analyse, planifie, améliore ou débogue le montage motion design, les images d'illustration et les effets sonores des clips Shorts du pipeline clipper (D:\clipping-system). Utiliser pour choisir une motion, décider si une image ou un graphisme sert le propos, caler un son sur une animation, relire un plan motion, ou diagnostiquer un échec de QC (voix et effets, fidélité du texte, vérification des motions).
argument-hint: <projet> [clip_XXX ...] [analyse|plan|améliore|débogue]
---

# smart-clipping-motion-design

Projet, clips et mode : $ARGUMENTS

Cette skill contient des **connaissances et des règles**. Elle ne contient aucun code : le rendu vit dans `src/clipper`.
Commandes depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

## Sources de vérité (ne rien recopier d'ici)

- `config/motions.yaml` : techniques, statuts, paramètres, zones, sons. Lire avec `clipper motion list`.
- `config/styles.yaml` : densités et budgets de sons par stratégie.
- `config/campaigns.yaml` : règles de campagne (Juvon, Curious Mike).
- `assets/sfx/library.yaml` : sons et licences ; `assets/broll/library.yaml` : images et vidéos et licences.
- `.claude/skills/clip-edit/SKILL.md` : syntaxe des plans (`specs.yaml`), paramètres de chaque motion. Ne pas la dupliquer.

## Modes

- **analyse** : lire un rendu (`edit/<clip>.timeline.md`, planche, QC) et dire ce qui marche et ce qui ne marche pas. Ne rien modifier.
- **plan** : proposer, passage par passage, les motions, images et sons d'un clip, avec une raison et une confiance pour chaque choix.
- **améliore** : modifier `specs.yaml`, reconstruire, valider, prévisualiser. Un changement à la fois, et relire après chacun.
- **débogue** : partir du symptôme, puis suivre `references/pipeline-and-debugging.md`.

## Procédure minimale

1. `clipper edit beats <projet> [clips]` : lire `edit/analysis/<clip>.beats.md`. Ce sont des pistes, pas des décisions.
2. Décider selon `references/editorial-rules.md`. Une grande part des passages reste sans motion.
3. Écrire les motions, images et sons dans `edit/specs.yaml`, en phrases de la transcription (pas d'identifiants de mots).
4. `clipper edit build <projet> edit/specs.yaml [clips] --force` (l'ancien plan est archivé), puis `clipper edit validate <projet> [clips]`. Corriger chaque ERREUR.
5. `clipper preview <projet> [clips]` : lire la planche, le QC et `edit/<clip>.timeline.md`.
6. Présenter le résultat et **s'arrêter**. L'utilisateur relit, puis approuve.

## Règles fermes

- Aucun téléchargement sans accord explicite, fichier par fichier (nom, source, taille, licence).
- Musique libre de droits uniquement. Ne jamais écrire qu'un montage est « libre de droits ».
- Images : domaine public ou CC0. Pas de CC BY sans attribution vérifiée.
- Ne pas utiliser le projet Sky Bri.
- Les modules d'édition ne lisent jamais `humor_score` ni `clip_score`.
- Ne jamais lancer `clipper edit approve` ni committer à la place de l'utilisateur. Jamais `git add -A`.
- Ne jamais affirmer qu'une fonction marche sans test ou sans rendu vérifié.

## État réel du moteur (vérifier avant d'affirmer)

**Implémenté et utilisé** :
- motions : 16 techniques de référence et 11 replis, dans le moteur. Les techniques vérifiées sont listées par `clipper motion list` (statut `verified`) ;
- ordonnanceur, prolongation des motions, règle une principale plus un accent, règles de campagne ;
- sons de motion, rotation, alignement sur l'image, budgets par stratégie ;
- protection de la voix (effets sous la voix −6 dB pendant la parole) et QC de masquage ;
- fidélité du texte des cartes et motions (`text_fidelity.py`, branché dans `resolve.py`) ;
- `clipper motion verify` : rendu et mesure réels sur un clip, statut mis à jour seulement avec `--catalog-update` ;
- lot 2 (Frame Break, Green Screen, Couch Wall) : détourage u2net, modèle dans `config/hardware.yaml` (`paths.mask_model`).

**Pas encore implémenté** (ne jamais présenter comme disponible) :
- recherche d'images en ligne (Wikimedia Commons, Openverse) ;
- fiche visuelle par passage (`visuals.yaml`) et sa validation ;
- page de revue locale avant aperçu (`clipper edit review`) ;
- micro-pauses pour caler les impacts sonores ;
- contrôle de variété sur tout le lot ;
- zone « barres » pour poser les graphismes dans les bandes noires ;
- fond de verre réel (Glass Type utilise une copie floue de la bande) ;
- figer l'image sous Cover Story ;
- repli automatique à la lecture d'une ressource manquante.

## Références

- `references/editorial-rules.md` : quand ajouter une motion, quand s'abstenir, densité, variété, règles de campagne.
- `references/motion-library.md` : usage éditorial des 16 techniques et de leurs replis.
- `references/image-selection.md` : choix des images, sources, licences, contrôle en 9:16.
- `references/sound-design.md` : rôles sonores, choix, budgets, voix protégée, licences.
- `references/timeline-and-qc.md` : format de la timeline, contrôles QC, vérification des motions, tests.
- `references/pipeline-and-debugging.md` : commandes, fichiers lus et écrits, symptôme → cause → commande.
