# Rapport v3 : refonte créative v7, troisième passe (« enrichir »)

12 nov. 2026. Suite de `RAPPORT.md` et `RAPPORT_v2.md` (gardés tels quels). Même règle : **aucune modification du code, des pipelines, des vidéos ni des fichiers existants**. Rien n'a été rendu.

## 1. Fichiers analysés

| Fichier | Pour quoi |
|---|---|
| `fiches/01_users.md`, `03_documents_internes.md`, `04_trois_cadrans.md` | base des storyboards |
| toutes les fiches `fiches/01` à `10` | comptage des gestes par clip |
| `review/verif_s01`, `verif_s03`, `verif_s04` : `*_master_words.json` | temps des mots (lecture seule) |
| `finals/s01_master.mp4`, `s03`, `s04` | nombre d'images (métadonnées seulement) |
| Sources web : BFI, Post Magazine, MacRumors, PremiumBeat, emilkowal.ski, Apple Developer, humanetech.com | références faites par des humains |

## 2. Fichiers Markdown créés

Aucun fichier existant n'a été modifié, sauf les deux que j'ai créés plus tôt aujourd'hui dans ce dossier et que je complète : `bibliotheque/CATALOGUE_REFERENCES_v2.md` (R66 à R72 ajoutées) ; `04_REFERENCES_COMPLEMENT.md` n'a pas bougé depuis le rapport v2.

| Fichier | Contenu |
|---|---|
| `05_STORYBOARD_S01.md` | clip 1 image par image, 8 images de contrôle, 5 écarts réglés, 9 sons |
| `05_STORYBOARD_S03.md` | clip 3 image par image, 8 images de contrôle, 7 écarts réglés, 10 sons (un à retirer) |
| `05_STORYBOARD_S04.md` | clip 4 image par image, empilement réglé pour le plan serré, 4 écarts réglés, 7 sons |
| `07_BIBLE_DES_GESTES.md` | 8 règles communes ; pour chacun des 12 gestes : usage, valeurs, contrôle, **ce qui le rend générique**, son, budget ; matrice clips × gestes |
| `08_REFERENCES_HUMAINES.md` | R66 à R72, faites par des humains, dont deux sur notre sujet exact |
| `RAPPORT_v3.md` | ce rapport |

## 3. Améliorations apportées

**Les storyboards ont trouvé onze défauts dans les fiches des clips 1, 3 et 4**, tous réglés sur le papier :

| Clip | Défaut | Réglage |
|---|---|---|
| 1 | SOFTWARE lisible 0,45 s | tenu jusqu'à 4,0 s, à travers la coupe sur Danny |
| 1 | la règle se redressait sur « they realized », 0,8 s trop tôt | recalée pour finir sur « money » |
| 1 | retour de la fenêtre coupé par une coupe | la coupe rend le plein cadre |
| 1 | le point « sort du champ » puis « arrive entre les mots » | il monte directement entre les mots |
| 3 | **citation déformée** : « not on purpose » au lieu de « we're not doing this on purpose » | citation exacte, sur deux lignes |
| 3 | neuf mots à l'écran + les mêmes en sous-titres | sous-titres masqués pendant la voix rapportée |
| 3 | fenêtre ouverte en même temps que le texte | ouverte sur « saying that », texte sur « children » |
| 3 | point sans sortie avant le passage sensible | sortie à 18,93 s |
| 3 | dix sons | retirer un tic |
| 4 | MONEY derrière la tête lisible 0,23 s, coup sourd décalé | MONEY en gros dans les sous-titres, son sur le mot |
| 4 | quatre règles qui ne tiennent pas en plan serré | pas de 64 px, à contrôler sur image fixe |

Avec le clip 2 (trois défauts dans le rapport v2), cela fait **quatorze défauts trouvés avant tout rendu**. C'est la raison d'être de ces storyboards : en version 5, ce genre d'erreur ne se voyait qu'après le rendu.

**La bible des gestes** ajoute trois règles qui manquaient : lisibilité minimale (0,8 s par mot), retour de fenêtre par la coupe, citation exacte. Pour chaque geste, elle liste aussi ce qui le ferait paraître générique : c'est le contrôle direct de ton reproche « aspect IA ».

**La matrice** montre trois déséquilibres : M12 dans sept clips (la recette répétée que l'audit dénonçait), M10 presque inutilisé, point final absent de quatre fiches.

**Les références humaines** donnent à la direction un ancêtre fait à la main et lié au droit : le générique de Saul Bass pour un film de procès (R66). Elles ajoutent une piste concrète contre l'aspect synthétique, une cadence de 15 images/s pour les seuls graphismes (D7, à l'essai).

## 4. Références et animations étudiées

- **Nouvelles (texte seulement)** : R66 Saul Bass, R67 *The Social Dilemma* (Mass FX Media), R68 Apple « Data Auction », R69 Vox, R70 Emil Kowalski / Sonner, R71 Apple Dynamic Island, R72 Ledger of Harms.
- **Total cumulé** : R01 à R72, rien supprimé.
- **Limite** : je n'ai regardé aucune de ces sept œuvres en mouvement ; leurs principes viennent des articles. Les passer en `vue` demande des captures.

## 5. Recommandations pour la suite

**Ce qui demande du code (non fait).** En plus de `RAPPORT.md` §5 :
- masquer les sous-titres pendant un passage donné (voix rapportée, fenêtre) : petit ;
- laisser un élément du bandeau traverser une coupe : à vérifier dans le moteur, peut-être déjà possible ;
- cadence « en deux » des graphismes (D7) : petit, à l'essai sur une scène.

**Tes décisions** (s'ajoutent à la liste de `RAPPORT_v2.md`) :
1. Valider les **règles communes** de la bible (surtout 0,8 s de lisibilité et la citation exacte).
2. Valider **un M12 au plus par clip**, et le clip 9 qui n'ouvre plus sur un mot derrière la tête.
3. Dire si l'on essaie **D7** (graphismes à 15 images/s) sur le prototype.
4. Réécouter deux moments où les temps divergent : « joy » au clip 2, « to them in court » au clip 3.
5. **Lever la règle « aucun code » pour le prototype du clip 2 seulement.** C'est toujours le seul moyen de vérifier que tout ceci vaut plus de 8,5 à l'écran.

**Toujours en attente, hors refonte** : logos des micros, réponses des organisateurs, points d'écoute des clips 2 à 4.
