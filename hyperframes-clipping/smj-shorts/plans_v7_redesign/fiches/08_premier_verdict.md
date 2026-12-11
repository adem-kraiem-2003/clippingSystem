# Fiche 8 : Le premier verdict (v7)

Remplace, si validée, `plans/08_premier_verdict.md`. **Découpage repris du plan** (non construit, retrait de « where they settled for six million dollars » gardé), temps montés approchés à 0,5 s près. Faits vérifiés le 11 nov. (25 mars 2026, Los Angeles, 3 M$ de dommages réels + 3 M$ punitifs ; Snap et TikTok ont réglé avant le procès).

## A. Direction éditoriale
| | |
|---|---|
| Idée | YouTube et Meta sont allés au tribunal et ont perdu ; la moitié de la somme était là pour les punir. |
| Public | 18 à 40 ans qui suivent l'actualité ; parents concernés par les procès |
| Angle émotionnel | la satisfaction sobre d'un verdict ; aucune jubilation |
| Curiosité centrale | combien, et pourquoi « punir » ? |
| Progression | ils ont perdu (accroche) → les autres ont réglé → la somme se décompose → la punition |
| Réaction voulue | « ce n'était pas qu'une indemnité » |

## B. Accroche
- **Phrase :** « youtube and meta went to court and lost ».
- **Première image :** AJ serré, `punch` ; **LOST** en rouge derrière sa tête (M12), dès l'image 0. C'est le seul clip qui ouvre sur un mot rouge.
- **Mouvement d'ouverture :** aucun autre. Le mot et le punch suffisent.
- **Mécanisme de curiosité :** perdu quoi, combien ?
- **Raison de rester :** la somme n'est dite qu'à 14 s ; on attend le chiffre.

## C. Scènes
| # | Temps | Mots | Visuel, cadre, caméra | Geste | Son | Rôle |
|---|---|---|---|---|---|---|
| 1 | 0–2,3 | youtube and meta went to court and lost | AJ serré, `punch` | LOST rouge derrière la tête (M12) | coup sourd 0,1 | accroche |
| 2 | 2,5–6,8 | and they started doing some trials one just happened a few months ago in la | AJ moyen ; cartouche 2,7 s | « IN LA » en gros dans les sous-titres | — | où, quand |
| 3 | 6,8–10,6 | snapchat and tick tock actually settled before court so those aren't disclosed | AJ serré | bandeau : SNAPCHAT et TIKTOK en texte neutre sur un filet ; à « settled », un filet gris les **barre** tous les deux, à « aren't disclosed » ils passent en gris à 30 % | tic 8,9 | ceux qui n'ont pas été jugés : on n'en saura rien (la poignée de main du plan est retirée) |
| 4 | 10,9–13,7 | and then youtube and meta went to court and lost and | AJ moyen | **plan propre** ; « lost » rouge | — | retour de la phrase d'accroche |
| 5 | 13,8–19,2 | they had to pay six million / three million was for the actual damages / and then three million was because the evidence was so bad | **fenêtre M11** | **la barre qui se scinde** (M9, voir D) | glissement 13,6 ; tic 15,0 ; note grave 16,9 | le chiffre se décompose devant nous |
| 6 | 19,4–24,4 | they were like we want to punish facebook and actually added another $3 million just to deter them from doing it more | AJ serré, `punch` à « punish » | **PUNISH** derrière la tête (M12), blanc cassé | coup sourd 20,3 | la raison |
| 7 | 24,5–24,8 (+1 s) | wow (l'hôte, sur l'image d'AJ) | AJ, image tenue | la moitié rouge de la barre revient seule dans le bandeau, petite, posée comme un point final allongé | note de fin | la chute : ce qui reste, c'est la punition |

## D. Spécifications motion
**La barre qui se scinde (scène 5, fenêtre y 1060 à 1720).**
- À « six million » (14,4 s) : une barre blanc cassé de 840 × 64 px (x 120 à 960, y = 1380) se trace de gauche à droite en 420 ms `cubic-bezier(.23,1,.32,1)` ; au-dessus, **SIX MILLION** en Bahnschrift 110 px, M6. Étiquette grise au-dessus : THEY HAD TO PAY.
- À « three million » (15,0 s) : la barre se **coupe en deux** au milieu (un vide de 24 px s'ouvre en 240 ms) ; la moitié gauche reste blanc cassé ; sous elle, en gris 54 px : ACTUAL DAMAGES (à « actual », 15,9 s).
- À « three million » (16,9 s) : la moitié droite **devient rouge** en 200 ms et descend de 40 px (`cubic-bezier(.77,0,.175,1)`, 380 ms) ; sous elle, en blanc cassé 54 px : BECAUSE THE EVIDENCE WAS SO BAD (à « because », 17,6 s), sur deux lignes.
- SIX MILLION ne disparaît pas : il passe en gris à 15,0 s.
- Ordre des couches : barres, puis textes. Un seul rouge : la moitié droite. Retour M11 à 19,2 s ; la balance du plan v6 est retirée.

**Chute (scène 7).** Petite barre rouge 120 × 18 px, centrée dans le bandeau (y = 300), M1 adapté (échelle 0,6 → 1,05 → 1) à « wow ».

## E. Rétention et rythme
- **Creux possible :** 2,5 à 10,6 s (contexte). Le barré de la scène 3 est le seul graphisme ; il a du sens (non jugés, non divulgués).
- **Révélations :** LOST (0 s), la coupure de la barre (15,0 s), la moitié rouge qui tombe (16,9 s), PUNISH (20,3 s).
- **Plans propres :** scène 4 et le début de la 6.
- **Faits :** les sommes sont dites en mots et écrites en mots ; aucune date, aucun nom de juridiction ajouté à l'écran.

## Note
Plan v6 (estimée) : **6,9**. Visée : **8,6**.
