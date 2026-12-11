# Phase 0 : rapport de sécurité Git et base de régression

18 nov. 2026. **Audit en lecture seule** : aucune commande `stash`, `reset`, `checkout`, `commit`, `add` ou `clean` n'a été lancée, aucun fichier suivi n'a été modifié, et le venv n'a pas été touché. Les seules écritures sont ce rapport, les deux autres documents de `docs/gta6_livestream/`, et une copie de HEAD faite par `git archive` dans le dossier temporaire de session (hors du dépôt).

## 1. État du dépôt
- Branche et commit : HEAD `075650e` du 27 oct. 2026 (« docs: motion audit, skill and project guidance »), auteur `adem-kraiem-2003`.
- Modifications non commitées : **14 fichiers suivis** (+230 / −44 lignes).
- Fichiers non suivis : 18 entrées (58 fichiers une fois les dossiers dépliés), dont les 3 documents GTA de cette session.

## 2. À qui appartiennent les 14 fichiers modifiés
Tous viennent de **votre propre travail**, après le dernier commit (27 oct. 2026 à 01:21). Les dates de modification des fichiers les séparent en quatre lots :

| Lot | Date (heure de modification) | Fichiers suivis | Contenu |
|---|---|---|---|
| B. Fidélité du texte affiché | 27 oct., 01:41-01:42 | `src/clipper/resolve.py`, `tests/test_resolve.py`, `tests/test_motion_plan.py` | les B-roll et motions vérifient leur texte contre les **mots corrigés** des sous-titres (`_heard_words()`), pas contre la transcription brute |
| D. Durée d'une motion | 27 oct., 02:02 | `config/motions.yaml` | `chart_grow max_s` passe de 6 à 8 s |
| A. Mode « scène » HyperFrames | 27 oct., 13:53-14:11 | `config/pipeline.yaml`, `src/clipper/config.py`, `compositor.py`, `motion_assets.py`, `motion_qc.py`, `motion_templates.py`, `render.py`, `tests/test_motion_templates.py`, `tests/test_pipeline_config.py` | rendu de plusieurs motions dans une seule scène HyperFrames (`edit.render.motion_mode: motion_asset` par défaut, `hyperframes_scene` en option, `scene_max_gap_s: 2.0`) ; séparation des contrôles vidéo des assets ; empreinte du script pilote dans la clé de motion ; prise en charge des `@property` dans les modèles. Les deux modules non suivis `scene_manifest.py` et `scene_render.py` datent de la même heure (14:05-14:09) |
| C. Chemin HyperFrames | 5 nov., 21:20 | `config/hardware.yaml` | `hyperframes_bin` passe de l'ancien dossier `aurion-hyperframes` à `D:/tools/hyperframes-0.8.141/...` (la version épinglée de tout l'espace de travail) |

Le document `docs/audit_hyperframes_scene_2026-10-27.md` (non suivi) décrit ce lot A ; il a été écrit dans l'ancien emplacement `D:\clipping-system`.

## 3. Dépendances : pourquoi on ne peut pas trier ces fichiers un par un
1. **`render.py` (suivi, modifié) importe deux fichiers non suivis** : `from clipper.scene_render import ...` (lignes 65-66), et `scene_render.py` importe `scene_manifest.py` (ligne 21). Commiter les 14 fichiers seuls produirait un commit **qui ne s'importe pas** (`ModuleNotFoundError` dès le chargement de `render`).
2. **`config.py` et `pipeline.yaml` vont ensemble** : la configuration refuse les clés inconnues (`extra="forbid"`). Revenir sur l'un sans l'autre casse le chargement de la configuration, donc **toutes** les commandes.
3. **Sept tests non suivis** couvrent le lot A : `test_scene_manifest.py`, `test_scene_render.py`, `test_scene_compose.py`, `test_scene_pipeline.py`, `test_scene_qc.py`, `test_motion_assets.py`, `test_benchmark_scene_mode.py` ; plus `benchmark/scene_mode.py` et ses résultats `benchmark/results/` (5,2 Mo).
4. Les lots B, C et D ne dépendent pas du lot A (aucun import ni clé de configuration partagés).

Le lot A forme donc un ensemble cohérent : **9 fichiers suivis + 2 modules + 7 tests + le benchmark + l'audit**, à garder ou à commiter ensemble.

## 4. Autres fichiers non suivis (aucun lien avec le code)
- `remotion-shorts/` : **entièrement hors de Git** (22 fichiers, dont `public/clip_011_source.mp4`). Ce n'est pas un dépôt séparé (pas de `.git`).
- Deux vidéos à la racine : un clip 9:16 de 7,8 Mo et une vidéo source de **873 Mo** (`Trae Young Opens Up ...mp4`). Ni l'une ni l'autre ne doit entrer dans Git.
- `docs/hyperframes_scene_reference/`, `docs/typography_directions.png`.

## 5. Risques à connaître
| Action | Effet |
|---|---|
| `git stash -u` | range aussi les documents, `remotion-shorts/`, les deux vidéos (873 Mo) ; le moindre conflit au retour mélange tout. **À éviter.** |
| Commiter seulement les 14 fichiers | commit cassé (point 3.1) |
| `git checkout -- <fichier>` sur un seul fichier du lot A | configuration ou import cassés (points 3.1 et 3.2), et travail perdu |
| `git clean` | supprime définitivement le lot A non suivi et `remotion-shorts/` |
| Travailler sur GTA dans cette copie | les modifications GTA se mélangent au lot A, et plus personne ne sait ce qui appartient à quoi |

## 6. Deux problèmes d'environnement trouvés (anciens chemins)
1. **Le venv pointe vers l'ancien dossier.** `.venv/Lib/site-packages/__editable__.clipper-0.0.1.pth` contient `D:\clipping-system\src`, qui n'existe plus. Conséquence : `python -m pytest` échoue dès le chargement (`ModuleNotFoundError: No module named 'clipper'`, code 4) et la commande `clipper.exe` est très probablement cassée aussi. Les tests de ce rapport ont été lancés avec `PYTHONPATH` réglé à la main, sans toucher au venv.
2. **`config/hardware.yaml` garde l'ancien dossier pour les données** : `projects_dir: D:/clipping-system/projects` et `assets_dir: D:/clipping-system/assets`, alors que les projets et les assets sont maintenant dans `D:/clippingsystem/clipping-system/`. Une commande lancée telle quelle chercherait les projets au mauvais endroit (ou créerait l'ancien dossier).

Corrections proposées, **à faire seulement avec votre accord** :
- venv : `.venv\Scripts\python.exe -m pip install -e . --no-deps` (réécrit le seul fichier `.pth`, ne télécharge rien) ; ou garder le contournement `PYTHONPATH` ;
- `hardware.yaml` : remplacer ces deux chemins (le fichier fait déjà partie des modifications non commitées du lot C ; une copie `hardware.yaml.avant_chemins` serait gardée). Avec l'option B, la correction se ferait aussi dans la nouvelle branche.

## 7. Base de régression
Suite par défaut (`-m 'not slow'`), lancée avec `PYTHONPATH` sur le dossier `src` correspondant, sans cache pytest ni `.pyc` :

| État | Résultat | Durée |
|---|---|---|
| Copie de travail (HEAD + lots A à D) | **696 réussis**, 0 échec, 2 désélectionnés (tests `slow` GPU) | 10 min 24 s |
| HEAD seul (`075650e`, copie `git archive`) | 647 réussis, **2 échecs, 4 erreurs**, 1 ignoré, 2 désélectionnés | 3 min 56 s |

Les 6 problèmes de HEAD viennent de l'environnement de la copie, pas du code commité :
- **5 tests lisent les assets du dépôt** (`assets/`, ignoré par Git, règle `.gitignore:11 assets/*/*`), absents d'une copie `git archive` : les 4 erreurs de `test_motion_mask.py` (`assets/broll/web_nba_game.jpg` introuvable) et l'échec de `test_motion_plan.py::test_plan_sounds_are_never_thinned_and_motion_sounds_have_their_own_budget` (aucun son trouvé, donc `0 == 1`).
- **1 test a besoin de HyperFrames** : `test_motion_verify.py::test_verify_composes_real_windows_and_verifies_the_motions` échoue sur « HyperFrames introuvable », parce que le `hardware.yaml` de HEAD pointe encore vers l'ancien dossier `aurion-hyperframes` (le lot C corrige justement ce chemin).

La différence de nombre (696 contre 654 tests) correspond aux 7 fichiers de tests non suivis du lot A et aux tests ajoutés dans les fichiers modifiés.

**Référence retenue** : 696 réussis sur la copie de travail. À chaque phase, les profils podcast doivent garder exactement ces résultats.

## 8. Options pour isoler le travail GTA

| Option | Ce qui se passe | Avantages | Inconvénients |
|---|---|---|---|
| **A** | commiter d'abord le lot A complet (9 + 2 modules + 7 tests + benchmark + audit), puis les lots B, C et D séparément, puis brancher GTA dessus | historique propre, tout est sauvegardé dans Git | vous devez relire et valider ce commit ; le lot A n'a pas été validé en usage réel |
| **B (recommandée)** | créer une branche `gta6-livestream` depuis HEAD dans un **dossier séparé** (`git worktree add`), sans toucher à cette copie | aucun fichier actuel touché, le travail GTA est isolé, comparaison facile avec la base HEAD | le travail GTA part de HEAD sans les lots A à D (le mode scène n'est pas nécessaire pour GTA) ; il faudra réconcilier plus tard |
| **C** | travailler directement dans cette copie | aucun réglage | mélange GTA et lot A (voir § 5) ; déconseillé |

Avec l'option B, trois réglages sont nécessaires dans le nouveau dossier, sinon il reproduit les 6 problèmes de HEAD (§ 7) :
- **assets** : `assets/` n'étant pas dans Git, le nouveau dossier en serait vide ; proposition : une jonction Windows `assets` → `D:\clippingsystem\clipping-system\assets` (un lien, aucune copie ni déplacement) ;
- **chemin HyperFrames** : reprendre dans la branche la ligne du lot C (`hyperframes_bin` vers `D:/tools/hyperframes-0.8.141/...`) et les deux chemins de données du § 6 ;
- **venv** : partagé avec les deux dossiers via `PYTHONPATH` sur le `src` du dossier GTA (ou un second venv, à décider).

La base de référence serait alors relancée dans le nouveau dossier : elle doit passer les 654 tests de HEAD sans échec ni erreur. Rien ne sera créé avant votre accord.

## 9. Décisions attendues
1. Option Git : A, B ou C.
2. Venv : correction du `.pth` (sans téléchargement) ou contournement `PYTHONPATH`.
3. `hardware.yaml` : corriger les deux anciens chemins, oui ou non.
