# Fiche 4 : Les trois cadrans (v7)

Remplace, si validée, `plans/04_trois_cadrans.md`. Découpage, sous-titres et niveau de voix de Michael **inchangés** (clip construit, 26,8 s). Temps montés exacts.

## A. Direction éditoriale
| | |
|---|---|
| Idée | Trois réglages font tourner la machine : argent, utilisateurs, temps. Il n'existe aucun réglage « santé de tes enfants ». |
| Public | parents de 30 à 50 ans ; jeunes adultes qui travaillent dans la tech |
| Angle émotionnel | le malaise d'un manque qu'on voit enfin |
| Curiosité centrale | quel est le cadran qu'on ne remarque pas ? |
| Progression | le cadran absent (accroche) → les trois qui existent → ce qu'on en fait (« cranking ») → la raison (l'argent) → l'ironie des dirigeants |
| Réaction voulue | « personne ne règle ça pour mes enfants » |

## B. Accroche
- **Phrase :** « what you don't notice is a dial that says be healthy for your kids ».
- **Première image :** AJ serré ; dans le bandeau, **une règle graduée vide** (M8) : un filet avec ses graduations et **aucun curseur**. Un instrument sans aiguille attire l'œil parce qu'il manque quelque chose.
- **Mouvement d'ouverture :** la règle est tracée à l'image 0 ; à « healthy » (1,79 s), **HEALTHY FOR YOUR KIDS** s'écrit sous la règle en gris, et à la place du curseur apparaît **un anneau gris vide** (M3) : il n'y a rien à régler.
- **Mécanisme de curiosité :** une règle sans curseur ; on attend les autres.
- **Raison de rester :** à la coupe (2,9 s) la règle vide **reste** dans le bandeau. Elle ne sortira qu'à la fin.

## C. Scènes
| # | Temps | Mots | Visuel, cadre, caméra | Geste | Entrée → sortie | Son | Rôle |
|---|---|---|---|---|---|---|---|
| 1 | 0,00–2,83 | what you don't notice is a dial that says be healthy for your kids | AJ serré, fixe | règle vide (M8) en haut du bandeau ; à « healthy », légende grise + anneau vide (M3) | présente à l'image 0 → **reste** | tic doux 1,79 | l'accroche : un cadran vide |
| 2 | 2,95–6,13 | i remember there's a point in the movie where he talks about zuck wanting three dials | AJ moyen ; cartouche 3,05–5,25 s | la règle vide reste ; « THREE DIALS » en gros dans les sous-titres | — | — | l'annonce de trois |
| 3 | 6,27–9,13 | and it was make more money get more users and more time on site | AJ serré, **plein cadre** (la feuille-liste est supprimée) | **trois règles** s'empilent au-dessus de la règle vide, une par « more » : MONEY (6,91 s), USERS (7,61 s), TIME ON SITE (8,41 s). Chaque règle reçoit un **point rouge** qui glisse jusqu'au bout droit (M2) | règles M5 + mots M6, point M2 ; la règle du moment est rouge, les précédentes repassent en blanc cassé | un tic par règle | les réglages qui existent, poussés au maximum |
| 4 | 9,25–12,33 | and what you don't notice is a dial that says be healthy for your kids | AJ moyen | les quatre règles restent. À « healthy » (11,29 s), le **zoom de caméra** existant passe sur la quatrième, vide : son anneau gris **pulse une fois** (1 → 1,15 → 1, 400 ms) | — | aucun son | le retour de l'accroche, comparé aux trois autres |
| 5 | 12,45–17,11 | so you're sitting there and you're cranking their revenue number… keep them on the site | AJ moyen puis serré, `punch` à « cranking » (13,29 s) | les quatre règles sortent à 12,4 s. **Plan propre** : AJ mime le geste de tourner, on le laisse | — | silence | le geste vient de lui, pas de nous |
| 6 | 17,23–19,61 | they don't do it because it doesn't make you more money to do that | AJ moyen, `poussee` | **plan propre** | — | silence | repos |
| 7 | 19,73–20,71 | and so in the end it's about money | AJ serré, `punch` | **MONEY** derrière la tête (M12), blanc cassé | M12 à 20,51 s → sort à la coupe | coup sourd 20,23 | la raison |
| 8 | 20,83–25,69 | ironically a lot of these executives don't let their kids on social media… on the back end | Michael (voix remontée), moyen → serré → `punch` final | dans son bandeau, **la règle vide revient seule** à « their kids » (23,35 s), anneau gris au milieu ; à « back end » (25,13 s) l'anneau **se remplit en rouge** (M3 inversé) et reste | M5 + M3 ; image tenue 1 s | tic 23,35 ; note de fin | la chute : eux, ils ont réglé ce cadran pour leurs propres enfants |

## D. Spécifications motion
**Règles du bandeau (scènes 1, 3, 4).**
- Zone : x 96 à 984, y 150 à 470. Règle vide en bas (y = 440) ; les trois autres au-dessus, pas de 88 px (y = 176, 264, 352).
- Chaque règle : filet de 3 px tracé en 320 ms (M5), 9 graduations de 14 px tous les 111 px ; libellé Bahnschrift gras condensé 54 px, capitales, posé **au-dessus** du filet, à gauche (MONEY, USERS, TIME ON SITE ; HEALTHY FOR YOUR KIDS en gris sous la règle vide).
- Le point de chaque règle : M1 à gauche à son « more » − 40 ms, puis M2 jusqu'à x = 984 en 520 ms, `cubic-bezier(.77,0,.175,1)`, **sans rebond** (c'est un réglage poussé à fond). Quand la règle suivante arrive, le point précédent devient blanc cassé (un seul rouge).
- Règle vide : anneau gris de 28 px, contour 5 px, au milieu (x = 540) : ni à gauche ni à droite, il n'a jamais été réglé.
- Sortie des quatre règles à 12,40 s : opacité 140 ms, toutes ensemble.

**Chute (scène 8).** La règle vide seule, même dessin, à y = 300 dans le bandeau de Michael (au-dessus du chapeau, vérifier sur l'image : le chapeau monte haut ; si besoin, y = 230). Remplissage rouge de l'anneau en 200 ms à 25,13 s.

**Attention cadrage :** le bandeau d'AJ a 130 à 160 px de mur au-dessus des cheveux en plan serré ; quatre règles demandent 320 px. En plan serré, réduire l'empilement à un pas de 64 px ou passer en plan moyen pour la scène 3. À vérifier sur image fixe avant tout rendu.

## E. Rétention et rythme
- **Creux possible :** 12,4 à 19,7 s (deux plans propres). Le `punch` sur « cranking » et le geste d'AJ portent la première moitié ; la seconde dure 2,4 s, c'est la limite.
- **Motif supprimé :** la feuille crème de 6,5 s (24 % du clip sans visage) et ses quatre émojis.
- **Révélations :** la règle vide (0 s), les trois points qui filent au bout (6,9 à 8,9 s), l'anneau rempli par Michael (25,1 s).
- **Boucle :** le clip commence et finit sur la même règle vide ; seul l'état de l'anneau change.

## Note
Actuelle : **6,6**. Visée : **8,7**.
