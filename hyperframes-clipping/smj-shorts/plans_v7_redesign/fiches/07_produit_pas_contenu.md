# Fiche 7 : Le produit, pas le contenu (v7)

Remplace, si validée, `plans/07_produit_pas_contenu.md`. **Découpage repris du plan** (non construit), temps montés approchés à 0,5 s près.

## A. Direction éditoriale
| | |
|---|---|
| Idée | Le procès ne vise pas ce qu'on poste : il vise un produit conçu pour accrocher les enfants, et ce mécanisme a un nom. |
| Public | 18 à 35 ans curieux de « comment ça marche » ; étudiants |
| Angle émotionnel | la lucidité : on comprend le piège en le voyant fonctionner |
| Curiosité centrale | qu'est-ce qu'une « récompense variable intermittente » ? |
| Progression | ce n'est pas le contenu, c'est le produit (accroche) → défectueux, intentionnel → le mécanisme montré → l'âge → la conclusion |
| Réaction voulue | « c'est pour ça que je rafraîchis sans arrêt » |

C'est **le clip qui explique**. Il porte le seul vrai schéma animé du lot (M9).

## B. Accroche
- **Phrase :** « this isn't about first amendment rights or you know the content itself, it's about the product ».
- **Première image :** AJ serré ; dans le bandeau, **THE CONTENT** déjà écrit en blanc cassé.
- **Mouvement d'ouverture :** à « itself » (3,0 s), un **filet rouge barre** THE CONTENT de gauche à droite (M5, 280 ms) et le mot passe en gris ; à « product » (3,4 s), **THE PRODUCT** entre dessous en blanc cassé avec le point rouge à sa gauche.
- **Mécanisme de curiosité :** une correction en direct ; on veut savoir pourquoi « produit ».
- **Raison de rester :** la promesse implicite : il va expliquer le produit.

## C. Scènes
| # | Temps | Mots | Visuel, cadre, caméra | Geste | Son | Rôle |
|---|---|---|---|---|---|---|
| 1 | 0–3,9 | this isn't about first amendment rights or you know the content itself it's about the product | AJ serré | THE CONTENT barré, THE PRODUCT dessous (voir B) | tic 3,4 | accroche |
| 2 | 4,0–6,8 | and they're saying that the product was designed in a way that's defective | AJ moyen ; cartouche 4,3 s | le bandeau sort à 4,0 s ; « defective » en rouge dans les sous-titres | — | ce que disent les plaignants |
| 3 | 6,9–12,1 | there are things that are in the design that make it very addictive for children and it's intentionally designed that way | AJ serré, `poussee` | **plan propre** ; « INTENTIONALLY » en gros | silence | l'accusation ; on reste sur lui |
| 4 | 12,1–17,9 | there's things called intermittent variable reward systems and very simply put it's likes and notifications | **fenêtre M11** : AJ en haut, scène noire en bas | **le mécanisme (M9)** : une rangée d'anneaux vides ; le point rouge tombe dans l'un, puis rien, puis deux de suite, puis rien… (voir D). Les trois mots s'écrivent sur leurs mots au-dessus. À « likes and notifications », la rangée se resserre et les anneaux deviennent des pastilles de notification | voir D | tic à chaque chute (3 au plus) | **le cœur du clip** : on voit l'irrégularité |
| 5 | 17,9–21,6 | and they know that the younger you are the more likely you're going to be on this platform forever | AJ serré, plein cadre (retour M11) | « FOREVER » en gros dans les sous-titres, qui **défile** horizontalement en bandeau à « forever » (M7) | — | la durée ; l'infini animé du plan est retiré |
| 6 | 21,8–27,2 | there's a lot of neuroscience that says that you get that addictive behavior before the age of 15 and so after 15 it's a lot harder | AJ moyen | bandeau : **règle d'âge** (M8) avec un seul repère **15** ; le point glisse vers 15 pendant « before the age of 15 » ; après 15 la règle passe en gris (« a lot harder ») | tic 24,8 | l'âge ; dit comme une affirmation d'AJ |
| 7 | 27,4–31,8 (+1 s) | and so they started actually optimizing to addict younger and younger users of the platform | AJ serré, `punch` à « optimizing » | la règle d'âge revient 0,4 s puis le point **recule** vers la gauche (plus jeune) à « younger and younger », deux pas ; « addict » rouge ; image tenue | coup sourd 28,6 ; note de fin | la chute : la cible rajeunit |

## D. Spécifications motion
**Barre de la scène 1.** THE CONTENT : Bahnschrift 120 px, blanc cassé, centré, y = 230. Filet rouge de 8 px à mi-hauteur des capitales, tracé de gauche à droite 280 ms `cubic-bezier(.23,1,.32,1)`. THE PRODUCT : 120 px, y = 380, M6 affirmation ; point rouge 28 px à 32 px à sa gauche. Le filet rouge devient gris quand le point arrive (un seul rouge).

**Le mécanisme (scène 4, fenêtre, y 1060 à 1720).**
- En haut de la scène, trois mots Bahnschrift 72 px, gris puis blanc cassé à leur tour, sur une ligne : INTERMITTENT · VARIABLE · REWARD (13,6 / 14,1 / 14,5 s).
- Au centre (y = 1450), **six anneaux** gris de 64 px, contour 5 px, pas de 140 px.
- Le point rouge (40 px) tombe d'en haut (y = 1300) dans un anneau en 320 ms `cubic-bezier(.3,0,.8,.15)` (accélération : il tombe) et l'anneau devient plein rouge pendant 300 ms puis revient gris. Séquence imposée, **irrégulière** : anneau 2 à 14,8 s ; rien pendant 0,9 s ; anneau 5 à 15,9 s ; anneau 1 à 16,2 s (deux de suite) ; rien jusqu'à « likes ».
- À « likes » (16,9 s), les six anneaux se rapprochent (pas de 140 → 110 px, 400 ms) et le point se pose **sur le coin haut droit** du dernier : c'est une notification. À « notifications » (17,2 s), le même point se pose sur un deuxième. Tout sort au retour M11 (17,9 s).
- Sous-titres sur la couture, inchangés.

**Règle d'âge (scènes 6 et 7).** Filet M5 x 96 à 984, y = 300 ; repère **15** au milieu (x = 540) ; point M2 de x = 160 vers x = 540 sur « before the age of 15 » (1,0 s, `cubic-bezier(.77,0,.175,1)`) ; la moitié droite du filet passe en gris à « after 15 ». Scène 7 : le point recule de 120 px deux fois (« younger », « younger »), 300 ms chacun.

## E. Rétention et rythme
- **Creux possible :** 4 à 12 s (phrases juridiques). La coupe d'échelle et le plan propre sont la bonne réponse ; ne pas illustrer « defective ».
- **Motifs supprimés :** page d'ouverture plein écran avec croix et coche, liste de cinq lignes sur feuille crème, émojis infini et cerveau.
- **Révélations :** la barre (3,0 s), les chutes irrégulières du point (14,8 à 16,2 s), le point qui recule (30 s).
- **Fait :** « before the age of 15 » reste l'affirmation d'AJ ; elle n'entre ni dans le titre ni dans un graphisme qui l'affirmerait (le repère 15 est un mot dit).

## Note
Plan v6 (estimée) : **6,7**. Visée : **8,8**.
