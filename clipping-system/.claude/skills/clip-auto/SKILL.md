---
name: clip-auto
description: Enchaîne toute la chaîne de clipping depuis une URL ou un fichier (acquisition, transcription, sélection, extraction, plans d'édition, aperçus, contrôle), en s'arrêtant avant le rendu final sauf demande explicite.
argument-hint: <URL | fichier> [--render]
disable-model-invocation: true
---

# /clip-auto

Source et options : $ARGUMENTS

L'utilisateur a lancé /clip-auto : il accepte d'enchaîner les étapes sans validation intermédiaire jusqu'aux
aperçus. Le rendu final reste un point de contrôle : seulement si `--render` est donné.

1. Suivre le skill `clip` jusqu'au plan de clips validé (acquisition, transcription, signaux, sélection).
2. `clipper plan approve <projet> --all`, puis `clipper extract <projet>`.
3. Suivre le skill `clip-edit` pour tous les clips extraits (sans s'arrêter après le tableau).
4. `clipper preview <projet>`, puis suivre `clip-edit-review` et appliquer les corrections évidentes (une passe).
5. Sans `--render` : s'arrêter et présenter les aperçus (chemins, QC, planches) et le résumé des droits.
   Avec `--render` : `clipper edit approve <projet> --all`, `clipper render <projet>`, puis présenter les QC.
6. Toujours rappeler que les droits de la source sont à vérifier avant toute publication (`REPORT.md`).
