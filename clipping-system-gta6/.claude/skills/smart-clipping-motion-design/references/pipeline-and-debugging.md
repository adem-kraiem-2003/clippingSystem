# Pipeline, commandes et débogage

## Commandes utiles

| Action | Commande |
|---|---|
| Catalogue des motions et statuts | `clipper motion list` |
| Passages candidats d'un clip | `clipper edit beats <projet> [clips]` |
| Écrire les plans depuis `specs.yaml` | `clipper edit build <projet> edit/specs.yaml [clips] --force` |
| Valider et résoudre | `clipper edit validate <projet> [clips]` |
| Aperçu avec QC | `clipper preview <projet> [clips]` |
| Vérifier les motions par un rendu réel | `clipper motion verify <projet> [--motion <id>] [--catalog-update]` |
| Maquettes des motions | `clipper motion mockups <projet>` |
| Rendre une liste animée | `clipper assets motion-list <fichier>` |
| Rendre une image à halo | `clipper assets motion-image <fichier>` |
| Rendre un effet argent | `clipper assets motion-money <fichier>` |
| Couper un plan de la source | `clipper assets broll-cut <projet> --at … --to … --id …` |
| Importer des sons tiers | `clipper assets sfx-import` |
| Approuver (utilisateur seul) | `clipper edit approve` |

## Fichiers

- Lus : `edit/analysis/<clip>.beats.md`, `edit/analysis/<clip>.md`, `edit/specs.yaml`, `config/motions.yaml`,
  `config/styles.yaml`, `config/campaigns.yaml`, `assets/broll/library.yaml`, `assets/sfx/library.yaml`.
- Écrits : `edit/<clip>.edit.json`, `edit/<clip>.render.json`, `edit/<clip>.timeline.json/.md`,
  `previews/<clip>_preview.mp4` et sa planche, `previews/<clip>_preview.qc.json`, `assets/motion_cache/`.
- Un plan approuvé n'est jamais réécrit : `edit build --force` archive l'ancien.

## Débogage : symptôme → cause probable → action

- **« motion refusée : statut »** : la technique n'est ni `available` ni `verified`. Lire `clipper motion list`.
  Une technique `planned` n'est pas utilisable.
- **« chevauche un B-roll ou une carte »** : une motion de bande et une image se recouvrent. Décaler l'une ou l'autre.
- **« mouvement de caméra pendant un zoom »** : un zoom du plan et une motion caméra se chevauchent. En garder un.
- **« texte non fidèle » (fidélité du texte)** : une carte ou une motion affiche un mot absent du passage. Corriger le
  texte, ou déclarer `paraphrase: true` si la reformulation est voulue (avertissement seulement).
- **« voix et effets » en échec** : un effet dépasse la voix plus de 80 ms pendant la parole. Retirer ou alléger l'effet,
  ou décaler le son sur une pause.
- **« sons répétés »** : un même fichier revient à moins de 10 secondes. Varier le son ou retirer un des deux.
- **« synchro des sons » en échec** : un son motion n'est pas calé sur son événement. Vérifier `impact_s` du fichier.
- **« vidéos des motions » en échec** : la vidéo de la motion est absente ou n'a pas le canal transparent attendu.
  Relancer le rendu de la motion ; le cache est indexé par le contenu, donc une motion inchangée n'est pas refaite.
- **`motion verify` échoue sur le lot 2** : le modèle `paths.mask_model` est absent ou mal configuré dans
  `config/hardware.yaml`. Ne pas le télécharger sans accord explicite.
- **Le catalogue a changé sans raison** : `motion verify` a été lancé avec `--catalog-update`. Relire `config/motions.yaml`
  et remettre `planned` ou `available` les statuts écrits pendant une expérimentation.
- **Une motion `verified` sans preuve dans `verification.json`** : la preuve a été écrasée. Relancer `verify` sur cette
  motion, sans `--catalog-update`, puis regarder le composite dans `verify/`.
- **Le QC dit « aucun effet » alors que le plan en a** : le mixage n'a pas été refait. Relancer `clipper preview`.
- **Une image ne correspond pas au passage** : revoir la fiche (`references/image-selection.md`), puis remplacer l'image.

## Ne jamais faire

- Télécharger un fichier sans accord explicite (nom, source, taille).
- Approuver un plan ou committer à la place de l'utilisateur. Jamais `git add -A` : des fichiers volumineux et sensibles
  sont présents à la racine du dépôt.
- Corriger un symptôme en retirant un contrôle QC.
