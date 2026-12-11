# Fiche 10 : Pub contre Meta, sur Meta (v7)

Remplace, si validée, `plans/10_pub_contre_meta.md`. **Découpage repris du plan** (non construit), temps montés approchés à 0,5 s près. Toujours **le clip le plus faible sur le message** : à construire en dernier, ou à écarter.

## A. Direction éditoriale
| | |
|---|---|
| Idée | Pour faire connaître un procès contre Meta, ils achètent des pubs Meta : ce sont les plateformes les plus addictives. |
| Public | 18 à 35 ans, curieux du marketing |
| Angle émotionnel | l'ironie ; le seul clip au ton léger |
| Curiosité centrale | comment attaquer Meta sans passer par Meta ? |
| Progression | la question de Michael → la réponse en une blague → la règle du jeu → « the most addictive » |
| Réaction voulue | un sourire, puis « les plus addictives : c'est lui qui le dit » |

## B. Accroche
- **Phrase :** « I asked you, how are you marketing this lawsuit against Meta? »
- **Première image :** Michael plein cadre, **rien d'autre** (le clip 9 ouvre sur un mot derrière la tête).
- **Mouvement d'ouverture :** `poussee` lente sur Michael ; à « against meta » (2,8 s), **AGAINST META** s'écrit dans son bandeau, sur un filet.
- **Mécanisme de curiosité :** une question posée face caméra.
- **Raison de rester :** on attend la réponse ; elle est drôle.

## C. Scènes
| # | Temps | Mots | Visuel, cadre, caméra | Geste | Son | Rôle |
|---|---|---|---|---|---|---|
| 1 | 0–3,3 | i asked you how are you marketing this lawsuit against meta | Michael plein cadre, `poussee` | AGAINST META sur un filet (M5 + M6) | — | la question |
| 2 | 3,3–4,9 | you're like oh meta meta ads | Michael, `humour` | à « ads », le mot **AGAINST** glisse hors du filet vers la gauche et **ADS** entre à sa place, après META : META ADS (M7) | coup sourd 4,6 | la blague, faite par un mot qui change de place |
| 3 | 4,9–6,6 | of course we're throwing money as fast as we can | Michael | META ADS sort ; **plan propre** (les billets du plan sont retirés) | — | il rit ; on le regarde |
| 4 | 6,7–8,6 | systems being used against itself | Michael serré | bandeau : **ITSELF** en blanc cassé, et le mot se **retourne** (miroir horizontal en 400 ms) à « against itself » | tic 8,0 | l'idée, en un geste |
| 5 | 8,7–14,3 | if you're going to change the game you have to know it… you know how to beat it and then you can change it | AJ moyen, **plein cadre** (la feuille-liste est supprimée) | bandeau : **IT** reste fixe à droite ; à gauche, un verbe **tourne** à chaque mot dit : KNOW → PLAY → BEAT → CHANGE (M7, roulement vertical) ; le point rouge se pose entre le verbe et IT à CHANGE | un tic sur CHANGE seulement | quatre temps, un seul emplacement |
| 6 | 14,3–16,0 | right now the game is digital marketing | AJ serré, `punch` ; cartouche 14,5 s | « DIGITAL MARKETING » en gros dans les sous-titres | coup sourd 15,4 | la règle du jeu |
| 7 | 16,1–23,0 | of course we're going to use meta… they're the best platforms they're the most addictive they're the most shareable | AJ moyen | bandeau : **THE MOST** fixe ; le mot suivant tourne comme en scène 5 : BEST → ADDICTIVE → SHAREABLE. Sur ADDICTIVE, le point rouge se pose et **le mot reste rouge** ; quand SHAREABLE arrive, ADDICTIVE ne part pas : il descend d'une ligne et reste | tic 21,7 | l'aveu, isolé |
| 8 | 23,2–24,8 (+1 s) | of course we're going to use them | AJ serré, image tenue | SHAREABLE sort ; **THE MOST ADDICTIVE** reste seul, point rouge final (M4) | note de fin | la chute : le seul message de la campagne dans ce clip |

## D. Spécifications motion
**Roulement de verbes (scènes 5 et 7).** Mot fixe (IT, THE MOST) : Bahnschrift 140 px, blanc cassé, y = 300. Mot qui tourne : même taille, dans une fenêtre masquée d'une hauteur de capitale ; le mot sortant monte de 100 % de sa hauteur et le nouveau monte depuis le bas, 280 ms `cubic-bezier(.77,0,.175,1)`, entrée 40 ms avant le mot dit. Aligné à droite sur le mot fixe (scène 5) ou à gauche après lui (scène 7). Sortie 140 ms.

**ITSELF (scène 4).** 140 px, centré, y = 300, M6 ; retournement : `scaleX` 1 → −1 en 400 ms `cubic-bezier(.77,0,.175,1)`, en passant par 0 (le mot s'amincit puis revient à l'envers).

**AGAINST → ADS (scène 2).** AGAINST META sur une ligne, 110 px ; à « ads », AGAINST sort vers la gauche (−120 px, opacité, 240 ms) ; META glisse à gauche pour prendre sa place (320 ms) ; ADS entre à droite (M6).

## E. Rétention et rythme
- **Creux possible :** 16,1 à 20,4 s (« of course we're going to use meta… their own platforms ») : longue phrase d'avant le tic ; la coupe d'échelle existante doit tomber au milieu.
- **Motifs supprimés :** mot d'affiche derrière Michael, billets, liste à quatre émojis, trois pastilles.
- **Risques :** les mots « meta ads… throwing money » sont dits par Michael qui rapporte AJ ; rien à l'écran ne les attribue à AJ. Clip qui parle de la publicité du cabinet : la question de la promotion payante y est plus visible.

## Note
Plan v6 (estimée) : **6,4**. Visée : **8,3** (plafond bas : le message de la campagne n'y est que dans une phrase).
