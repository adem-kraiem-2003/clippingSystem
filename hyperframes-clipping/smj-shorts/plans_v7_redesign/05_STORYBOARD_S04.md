# Storyboard image par image : clip 4, « Les trois cadrans »

Traduit `fiches/04_trois_cadrans.md` en images. Rien n'est construit.

**Base :** `finals/s04_master.mp4`, 26,79 s, 30 images/s, 804 images ; montage, caméra, voix (Michael remonté) inchangés. **Image n = temps × 30.**
**Temps des mots :** fiche, recoupée avec `review/verif_s04/s04_master_words.json`.

## 1. Empilement des règles (réglé pour le plan serré)

La fiche le signale elle-même : en plan serré, il reste 130 à 160 px de mur au-dessus des cheveux, et quatre règles au pas de 88 px demandent 320 px. Réglage retenu :

| Règle | y du filet | Libellé (54 px au-dessus, à gauche) |
|---|---|---|
| MONEY | 248 | MONEY |
| USERS | 312 | USERS |
| TIME ON SITE | 376 | TIME ON SITE |
| vide | 440 | HEALTHY FOR YOUR KIDS (gris, **sous** le filet) |

Pas de 64 px, zone y 200 à 470. Avec des libellés de 54 px, deux règles voisines sont séparées de 10 px : c'est serré mais lisible. **À vérifier sur une image fixe du plan serré avant tout rendu** ; si le haut de la tête passe sous y = 470, réduire les libellés à 44 px.

## 2. Images clés

| Images | Temps | Mot dit | Objet | Ce qui se passe |
|---|---|---|---|---|
| 0 | 0,00 | what | règle vide | présente à l'image 0, à y = 440 : filet de 3 px, 9 graduations de 14 px, **aucun curseur** |
| 1–51 | 0,03–1,70 | what you don't notice is a dial that says be | — | immobile : un instrument sans aiguille |
| 52–60 | 1,73–2,00 | **healthy** for your kids | légende + anneau | HEALTHY FOR YOUR KIDS en gris sous la règle (M6) ; anneau gris de 28 px, épaisseur 4 px, au milieu (x = 540) : jamais réglé ; tic doux |
| 61–187 | 2,03–6,23 | kids / i remember… three dials | règle vide | **reste**, à travers la coupe de 2,95 s ; cartouche 3,05–5,25 s ; THREE DIALS en gros dans les sous-titres |
| 188 | 6,27 | and | coupe | plan serré |
| 205–213 | 6,83–7,10 | make **more** money | règle MONEY | filet tracé (M5) + MONEY (M6) + point M1 à gauche ; tic |
| 211–226 | 7,03–7,53 | **money** | point MONEY | M2 jusqu'à x = 984, 520 ms, sans rebond (un réglage poussé à fond) |
| 227–234 | 7,57–7,80 | get **more** users | règle USERS | filet + USERS + point M1 ; le point MONEY passe en blanc cassé ; tic |
| 232–247 | 7,73–8,23 | **users** | point USERS | M2 jusqu'au bout |
| 251–258 | 8,37–8,60 | and **more** time | règle TIME | filet + TIME ON SITE + point M1 ; le point USERS passe en blanc cassé ; tic |
| 256–271 | 8,53–9,03 | **time** on site | point TIME | M2 jusqu'au bout |
| 272–336 | 9,07–11,20 | and what you don't notice is a dial that says be | les quatre règles | tenue ; coupe moyen à 9,25 s |
| 337–349 | 11,23–11,63 | **healthy** | anneau vide | zoom de caméra existant ; l'anneau pulse **une fois** (1 → 1,15 → 1, 400 ms) ; aucun son |
| 372–376 | 12,40–12,53 | so | tout | sortie des quatre règles, 140 ms |
| 377–591 | 12,57–19,70 | you're cranking… doesn't make you more money to do that | — | deux plans propres ; `punch` existant à « cranking » (13,26) |
| 592–624 | 19,73–20,80 | and so in the end it's about **money** | sous-titres | **MONEY en gros dans les sous-titres** à 20,48 s, coup sourd à 20,48 s (voir §3, point 1) |
| 625 | 20,83 | ironically | coupe | Michael |
| 696–704 | 23,20–23,47 | **their** kids | règle vide | revient seule dans le bandeau de Michael (M5), y = 300, ou y = 230 si le chapeau monte trop ; anneau gris au milieu ; tic |
| 705–757 | 23,50–25,23 | on social media because they know what's happening on the | règle vide | tenue |
| 758–764 | 25,27–25,47 | **back** end | anneau | se remplit en **rouge** en 200 ms (M3 inversé). **Correction** : sur « back » (25,28), pas à 25,13 s (« the ») |
| 765–803 | 25,50–26,77 | end | tout | image tenue ; note de fin à l'image 768 |

## 3. Écarts avec la fiche, réglés ici (à valider)

1. **MONEY derrière la tête durait 0,23 s.** « money » est dit à 20,48 s et la coupe tombe à 20,83 s (fin du plan à 20,71 s). Un mot de 285 px derrière une tête ne se lit pas en 7 images, et le montage ne doit pas bouger. Remplacé par MONEY en gros dans les sous-titres. Le coup sourd, que la fiche plaçait à 20,23 s, est recalé sur le mot (20,48 s).
2. **Empilement réglé pour le plan serré** (§1), avec un contrôle sur image fixe.
3. **Les trois points se suivent sans se chevaucher** : chacun part sur son nom (« money », « users », « time ») et non sur « more » ; le libellé et l'apparition du point restent sur « more ». Ainsi un seul objet bouge à la fois.
4. **Le remplissage final** est recalé sur « back ».

## 4. Huit images de contrôle

| # | Image | Temps | On doit voir |
|---|---|---|---|
| 1 | 0 | 0,00 | AJ serré, une règle vide au-dessus de la tête |
| 2 | 70 | 2,33 | légende grise et anneau vide au milieu |
| 3 | 220 | 7,33 | règle MONEY, son point rouge en route |
| 4 | 280 | 9,33 | quatre règles : trois points blanc cassé à droite, un anneau gris au milieu de la dernière |
| 5 | 343 | 11,43 | zoom sur l'anneau en pleine pulsation |
| 6 | 450 | 15,00 | plan propre, AJ en mouvement |
| 7 | 720 | 24,00 | Michael, la règle vide au-dessus du chapeau, sans le toucher |
| 8 | 803 | 26,77 | l'anneau plein, rouge : l'image répond à l'image 2 |

## 5. Sons

Tic doux 52 ; tic 205 ; tic 227 ; tic 251 ; coup sourd 614 ; tic 696 ; note de fin 768. **Sept sons.** Rien au moment de la pulsation (11,3 s) : le silence fait remarquer l'anneau vide.
