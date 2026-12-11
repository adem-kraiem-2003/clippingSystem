---
name: clip-status
description: Montre l'état d'un projet de clipping (étapes faites, clips du plan, extraction). Nommé clip-status car /status est une commande intégrée de Claude Code.
argument-hint: <projet>
---

# /clip-status

Projet : $ARGUMENTS

Depuis `D:\clipping-system` : `.venv\Scripts\clipper.exe status <projet>`, ou `clipper projects` si aucun
projet n'est donné. Résumer : étapes faites, clips approuvés, clips extraits, et prochaine commande utile.
