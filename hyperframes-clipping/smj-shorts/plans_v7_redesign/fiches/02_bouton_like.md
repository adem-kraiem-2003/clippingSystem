# Fiche 2 : Le bouton « like » (v7)

Remplace, si validée, `plans/02_bouton_like.md`. Découpage et sous-titres **inchangés** (clip construit, 26,7 s). Temps montés exacts. **C'est le clip que je propose en prototype.**

## A. Direction éditoriale
| | |
|---|---|
| Idée | Le like devait donner de la joie ; ce qui marque, c'est le like qui ne vient pas. |
| Public | 14 à 25 ans : tous ont attendu un like |
| Angle émotionnel | reconnaissance un peu douloureuse, sans reproche |
| Curiosité centrale | que lui a dit l'homme qui a inventé le bouton ? |
| Progression | l'intention (joie) → le retournement (manque) → pourquoi ça arrange la publicité → verdict |
| Réaction voulue | « c'est exactement ce que je ressens » |

## B. Accroche
- **Phrase :** « i was talking to the guy that invented the like button ».
- **Première image :** AJ serré, sous-titres, **rien d'autre**. Pas de graphisme à l'image 0 : le clip 1 ouvre sur un mot géant, celui-ci ouvre sur un visage.
- **Mouvement d'ouverture :** `punch` à 0,05 s. À « like » (1,37 s), **le point arrive** (M1) dans le bandeau, à droite au-dessus de la tête : une notification, avec son tic.
- **Mécanisme de curiosité :** on attend ce que l'inventeur a dit.
- **Raison de rester :** le point reste seul à l'écran pendant 0,9 s. Il va servir à quelque chose.

## C. Scènes
| # | Temps | Source | Mots | Visuel, cadre, caméra | Geste | Entrée → sortie | Son | Rôle |
|---|---|---|---|---|---|---|---|---|
| 1 | 0,05–1,77 | 34:22,69–34:24,53 | i was talking to the guy that invented the like button | AJ serré, `punch` | M1 à « like » (1,37 s), à (880, 290) | arrive → reste | tic 1,37 | l'accroche ; le point = le like |
| 2 | 1,89–4,67 | 34:24,85–34:27,7 | and he was like we meant for this to be joy like and happiness | AJ moyen, **plein cadre** (plus de feuille) | bandeau : à « joy » (3,41 s) **J · Y** s'écrit autour du point, qui devient **le O de JOY** | M2 du point vers le centre du bandeau (2,45 → 2,95 s, pendant « we meant ») ; J et Y entrent par M6 à 3,41 s | tic 3,41 | la joie : le like est au cœur du mot |
| 3 | 4,65–6,95 | 34:27,7–34:30,63 | he's like but we realized that the lack of likes | AJ moyen puis serré (coupe à 5,5 s) | à « lack » (6,35 s) : le point **se vide** (M3) et s'ouvre en **C** ; J et Y deviennent L, A et K : **LACK**, dont le C est l'anneau ouvert | voir D | tic grave 6,35 | le retournement, avec le **même objet** |
| 4 | 7,07–10,19 | 34:30,87–34:34,91 | actually made people feel stronger than having the likes | AJ serré, `poussee` ; cartouche de nom 7,6–9,8 s | LACK sort à 7,05 s ; l'anneau gris reste seul dans le bandeau | LACK : opacité 140 ms | — | **plan presque propre** ; « STRONGER » en gros dans les sous-titres |
| 5 | 10,31–14,19 | 34:35,13–34:40,13 | so it was actually a tool to do like thumbs down is really what it is for not having the thumbs up | AJ moyen, `humour` | l'anneau **descend** de 120 px à « thumbs down » (11,85 s) ; à « not having the thumbs up » (13,83 s) il remonte de 240 px et **reste vide** | M2 deux fois, 420 ms | tic 11,85 ; rien à 13,83 | le pouce sans pouce : bas, puis haut mais absent |
| 6 | 14,31–17,45 | 34:41,39–34:44,65 | and then they also realized that the advertising model wanted certainty on behavior | AJ serré, `poussee` | l'anneau sort à 14,3 s ; **plan propre** ; « CERTAINTY » en gros | opacité 140 ms | silence | repos ; changement de sujet |
| 7 | 17,57–22,11 | 34:45,09–34:51,61 | and negative certainty and negative click like headlines or whatever clickbait actually works better | AJ moyen ; serré à « clickbait » (20,8 s) | sous-titres seuls, « negative » en rouge deux fois | — | — | la coupe d'échelle à « clickbait » suffit |
| 8 | 22,23–23,59 | 34:53,17–34:54,65 | it optimizes for that psychology | AJ moyen | **plan propre** | — | silence | respiration avant la chute |
| 9 | 23,71–26,74 | 34:55,07–34:57,15 | so i think the advertising model is the broken part | AJ serré, `punch` | **BROKEN** derrière la tête (M12) à « broken » (25,07 s), blanc cassé ; **l'anneau vide revient** à (880, 290), là où le point est né, et reste | M12 ; anneau : M2 depuis le haut à 25,4 s ; image tenue 1 s | coup sourd 25,07 ; note de fin | la chute ; la boucle : le like du début est devenu un vide |

## D. Spécifications motion
**JOY → LACK (bandeau, centre x = 540, base y = 400, hauteur de capitale 150 px).**
- Le point, pour devenir le O : il grossit de 28 px à 118 px de diamètre pendant son trajet (M2, 500 ms), reste **rouge plein**.
- J et Y : Bahnschrift gras condensé, 210 px, blanc cassé ; ils montent derrière un masque (M6, 260 ms), J à 3,41 s, Y 50 ms plus tard. Espacement réglé pour que le disque tienne la place d'un O.
- Tenue de JOY : 3,41 → 6,35 s, **immobile**. Le point ne bat pas, ne pulse pas.
- À 6,31 s (40 ms avant « lack ») :
  1. le remplissage rouge s'efface en 200 ms, il reste un anneau de 14 px d'épaisseur, **gris** ;
  2. en même temps l'anneau s'ouvre : un secteur de 70° disparaît côté droit (de −35° à +35°), en 240 ms, `cubic-bezier(.77,0,.175,1)` : c'est un C ;
  3. J et Y s'effacent (140 ms) ; L, A et K entrent par M6 autour du C, 60 ms plus tard, en **rouge** : c'est le seul rouge de l'écran.
- Sortie de LACK à 7,05 s : les lettres s'effacent (140 ms), le C se referme en anneau et rétrécit à 28 px en 300 ms. Il reste dans le bandeau à (880, 290).
- Ordre des couches : lettres, puis disque / anneau au-dessus. Rien ne passe devant le visage.

**Les deux « pouces » (scène 5).** Trajet vertical seulement, depuis (880, 290) : vers (880, 410) à 11,85 s, puis vers (880, 170) à 13,83 s. L'anneau garde son diamètre. Aucun texte ajouté.

**Chute (scène 9).** BROKEN : 285 px au plus, calé sur la ligne des cheveux comme USERS. L'anneau arrive après le mot, jamais en même temps.

## E. Rétention et rythme
- **Creux possible :** 14,3 à 20,8 s (la partie « publicité », plus abstraite). On n'ajoute rien : deux coupes d'échelle et un mot rouge. Si le prototype s'y affaisse, la seule aide permise est un `punch` à « works better ».
- **Motif évité :** le clip construit avait 8 émojis ; ici **un seul objet** fait tout (arrive, devient O, se vide, descend, monte, revient).
- **Révélations :** JOY (3,41 s), LACK (6,35 s), l'anneau qui remonte vide (13,83 s), le retour final (25,4 s).
- **Plans propres :** scènes 6 et 8, et presque toute la scène 7.
- **À l'écoute :** « stronger » ou « stranger » ; « is » ou « it's » à 12,5 s (inchangé).

## Note
Actuelle : **6,3**. Visée : **8,8**.
