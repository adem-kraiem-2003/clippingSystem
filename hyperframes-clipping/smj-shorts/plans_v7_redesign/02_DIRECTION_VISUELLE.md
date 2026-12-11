# Direction visuelle v7 : « Le point rouge »

12 nov. 2026. Proposition, **rien n'est construit**. Elle remplace la direction v6 seulement si tu la valides ; `plans/DIRECTION_ARTISTIQUE.md` reste intact.

## 1. L'idée

**Le point rouge est la pastille de notification.** C'est l'objet le plus simple et le plus connu de l'addiction aux réseaux, et ce n'est le logo de personne. Il est déjà la signature de la chaîne ; il devient son personnage.

Dans chaque clip, un seul point rouge vit du début à la fin. Il apparaît comme une notification, se déplace, se pose sur un mot, glisse sur une règle, se vide quand quelque chose manque, et finit en point final. Le spectateur le suit sans y penser : c'est ce qui relie les scènes et ce qui donne envie d'attendre où il va se poser.

Trois règles en découlent.

1. **On n'illustre plus.** Ni émoji, ni pictogramme, ni dessin. Trois matériaux seulement : **la lettre, le filet, le point**.
2. **Le sens décide de la forme.** Un mot bouge comme ce qu'il dit, ou il ne bouge pas.
3. **Le visage reste.** Le graphisme vit sur le mur noir du studio, autour de la personne ; l'écran plein sans visage devient l'exception.

## 2. Le système

### Couleurs (inchangées, émojis retirés)
Noir studio `#0B0D0E`, blanc cassé `#F4F1EA`, rouge signal `#FF3B30`, gris `#8A9099`. **Un seul objet rouge à l'écran** : le point, ou le mot qu'il vient de toucher.

### Trois voix typographiques
| Voix | Police (déjà sur la machine) | Sert à |
|---|---|---|
| **Affirmation** | Bahnschrift gras condensé, capitales | ce qu'AJ affirme ; mots porteurs ; chiffres |
| **Parole rapportée, douceur** | Georgia gras italique, minuscules | ce que disent les autres (« *we didn't know* »), l'aveu, le mot tendre (« *it's not your fault* ») |
| **Sous-titres** | Segoe UI Black, minuscules (validés) | tout le clip, inchangés |

Jamais plus de deux voix dans une même composition, hors sous-titres. Georgia italique est déjà copiée dans chaque clip par le moteur, mais l'utiliser demande du code (voir `RAPPORT.md` §6).

### Trois niveaux de scène
| Niveau | Où | Quand | Part du clip |
|---|---|---|---|
| **1. Bandeau** | sur le mur noir, au-dessus de la tête (y 130 à 470), visage plein cadre | par défaut : un mot, un filet, le point | libre |
| **2. Fenêtre** | l'image d'AJ occupe le haut (1080 × 1040), une scène noire occupe le bas (y 1060 à 1720), séparées par un filet ; sous-titres sur la couture | quand le schéma a besoin de place (3 lignes ou plus, une règle longue) | 25 % au plus |
| **3. Planche claire** | plein écran blanc cassé, sans visage | **une fois par clip au plus**, pour le moment à lire lentement | 15 % au plus |

Le visage est donc visible **85 % du temps au moins** (55 % en v6).

## 3. Le vocabulaire de mouvement

Chaque fiche cite ces gestes par leur code. Les valeurs sont des cibles de production.

| Code | Geste | Comportement exact | Réf. |
|---|---|---|---|
| **M1** | **Notification** (le point arrive) | Disque de 28 px. Échelle 0,6 → 1,08 en 150 ms `cubic-bezier(.23,1,.32,1)`, retombe à 1 en 110 ms. Opacité 0 → 1 sur les 90 premières ms. C'est le seul objet qui a droit à un dépassement : c'est un objet, pas du texte. Arrive 40 ms avant le mot | R38 |
| **M2** | **Point voyageur** | Va d'une ancre à une autre en ligne droite ou en arc bas (flèche de 12 % de la distance). 420 ms pour moins de 400 px, 520 ms au-delà, `cubic-bezier(.77,0,.175,1)`. Trois fantômes le suivent à 40, 25 et 12 % d'opacité, décalés de 2 images. Il s'arrête net, sans rebond | R38, R42 |
| **M3** | **Plein / vide** | Le point plein (présence) devient un **anneau** (manque) : le remplissage s'efface en 200 ms, il reste un contour de 5 px, même diamètre. L'inverse pour « c'est là ». Un anneau n'est jamais rouge vif : gris `#8A9099` | R39 |
| **M4** | **Point final** | Le point se pose sur la ligne de base, après le dernier mot, 240 ms `cubic-bezier(.23,1,.32,1)`, montée de 8 px, sans dépassement. Il reste jusqu'à la dernière image. **Il finit là où il a commencé** quand c'est possible : le clip boucle | R38, R40 |
| **M5** | **Filet** | Trait de 3 px blanc cassé (2 px en gris pour un repère). Se trace de gauche à droite en 320 ms `cubic-bezier(.23,1,.32,1)` ; s'efface en 140 ms. Sert de sol aux mots, de règle au point, de barre de liste. Jamais de boîte, jamais d'arrondi | R40, R41 |
| **M6** | **Deux voix** | La voix « affirmation » entre par un masque qui se lève (le mot monte de sa propre hauteur derrière le filet, 260 ms) ; la voix « rapportée » entre en fondu avec un flou de 3 px qui se dissipe (300 ms). Deux entrées, deux sens | R39, R40 |
| **M7** | **Mot-objet** | Le mot se déforme selon son sens, une seule propriété à la fois : interlettrage (DELAY), hauteur (KIDS → ADULTS), taille (YOUNGER AND YOUNGER), défilement (FOREVER), une lettre remplacée par le point ou l'anneau (JOY, LACK). Durée et courbe données dans chaque fiche | R39, R51 |
| **M8** | **Règle graduée** | Un filet M5 avec de petites graduations de 14 px ; le point y glisse (M2) et s'arrête sur une graduation. Les seuls textes posés dessus sont des mots dits (« 12 », « 15 », « FREE », « PAY ») | R41, R47 |
| **M9** | **Mécanisme** | Un petit schéma qui fonctionne sous les yeux (rangée d'anneaux où le point tombe à intervalles irréguliers ; barre qui se scinde). Rien n'y est écrit qui ne soit dit | R43 |
| **M10** | **Bascule claire** | Le point grossit depuis sa place jusqu'à couvrir l'écran (28 px → plein cadre en 340 ms `cubic-bezier(.3,0,.8,.15)`), il est rouge 2 images, puis l'écran est blanc cassé. Retour : coupe franche sur le visage. Remplace le volet de la v6 | R38, R42 |
| **M11** | **Fenêtre** | L'image passe du plein cadre à la moitié haute en 460 ms `cubic-bezier(.77,0,.175,1)` (elle se recadre, elle ne s'écrase pas) ; un filet M5 se trace sur la couture en même temps. Retour en 380 ms | R05, R08 |
| **M12** | **Mot derrière la tête** | Existant (USERS, ADDICTION). Bahnschrift, 285 px au plus, silhouette découpée devant. Présent dès la première image quand il ouvre le clip | R33, R11 |

**Ce qui ne bouge pas :** un mot arrivé reste immobile jusqu'à sa sortie. Aucune dérive, aucune respiration, aucun flottement.

**Sorties :** 140 ms, opacité seule. On ne couvre jamais une sortie par une entrée : 60 ms de vide entre les deux.

## 4. Ce qui est retiré de la v6

| Retiré | Remplacé par |
|---|---|
| Émojis Noto (48 prévus sur le lot) | le point, l'anneau, le mot-objet. Noto reste dans la bibliothèque, en réserve pour une autre campagne |
| Pastilles arrondies | un mot sur un filet (M5 + M6) |
| Feuille crème de 4 à 6 s, deux à trois par clip | bandeau ou fenêtre ; une planche claire au plus |
| Volet du bas vers le haut | bascule M10 ou coupe |
| Grand mot + pictogramme centré | mot-objet M7 |
| Entrée unique (fondu + 12 px) | une entrée par voix (M6) et par objet (M1) |

Gardés : sous-titres, cartouche de nom, mot derrière la tête, caméra, palette, règle du rouge unique, découpages.

## 5. Psychologie d'attention : les règles de ce lot

Elles servent à décider **où mettre un geste et où ne rien mettre**.

| Moment | Ce qui se passe chez le spectateur | Règle |
|---|---|---|
| **0 à 1,5 s** | il décide de rester ou non, sur l'image avant le sens | la première image contient **un visage et un objet inattendu** (un mot géant, un anneau vide, une règle sans curseur) ; la phrase d'accroche est complète avant 3 s |
| **La question ouverte** | on reste pour fermer une boucle | chaque clip pose une question visuelle dans les 3 premières secondes (qu'est-ce qui manque ? où va le point ?) et **n'y répond qu'à la fin** |
| **Vers 3 s** | premier décrochage | un changement d'échelle par coupe (serré ↔ moyen), pas un effet |
| **40 à 60 % du clip** | creux d'attention | c'est là que va le moment graphique principal (fenêtre ou planche) |
| **Charge mentale** | lire et écouter se gênent | à l'écran, jamais plus de **quatre mots** hors sous-titres ; le mot affiché est le mot en train d'être dit ; un seul objet bouge à la fois |
| **Double codage** | un mot et une forme qui disent la même chose se retiennent mieux | le geste montre le sens (le point glisse vers « pay »), il ne le décore pas |
| **Anticipation** | un rythme régulier fait attendre la suite | dans une liste, le point arrive toujours 40 ms avant le mot : au troisième, le spectateur l'attend |
| **Repos** | la stimulation continue fatigue et sonne faux | **un plan propre** (visage, sous-titres, rien d'autre) d'au moins 2,5 s avant chaque moment fort, et sur chaque aveu |
| **La chute** | on retient la fin | la dernière image tient 1 s avec le point posé ; elle répond à la première |

Limites que je m'impose : pas de fausse urgence, pas de cadrage dramatique, pas de promesse dans le texte (le brief interdit le « hate farming »), rien qui se moque.

## 6. Son

- **Un seul son de signature : le tic du point** (M1). C'est le son d'une notification, doux, toujours le même. Le spectateur l'associe au point dès le deuxième.
- Un coup sourd pour un mot derrière la tête, un glissement pour la bascule M10, une note de fin.
- Neuf sons au plus, 6 dB sous la voix au moins, **silence de sons pendant chaque plan propre**.
- Pas de musique tant que tu n'en demandes pas.

## 7. Cohérence et variété

Ce qui est commun aux dix clips : le point, les trois voix, la palette, les sous-titres, la boucle fin → début.

Ce qui change d'un clip à l'autre : **le rôle du point**.

| Clip | Le point est… | Dispositif principal | Niveau |
|---|---|---|---|
| 1 Users | l'utilisateur qu'on emmène de FREE à PAY | règle M8 qui se redresse | bandeau + fenêtre |
| 2 Like | le like, puis son absence | JOY dont le O est le point → LACK dont le C est l'anneau | bandeau |
| 3 Documents | le point final des phrases lues au tribunal | page composée, surlignage | planche + bandeau |
| 4 Cadrans | le curseur de trois réglages ; le quatrième n'en a pas | trois règles M8 en bandeau persistant | bandeau |
| 5 Not your fault | l'enfant parmi ses amis, puis le point final | champ de points gris ; phrase en serif italique | bandeau, presque rien |
| 6 Trois filles | le moment où l'on donne le téléphone | frise des âges, DELAY qui s'étire | bandeau |
| 7 Produit | la récompense qui tombe quand elle veut | mécanisme M9 | fenêtre |
| 8 Verdict | la moitié qui punit | barre qui se scinde | fenêtre |
| 9 Enfants d'abord | ce qui passe d'une industrie à l'autre | KIDS qui grandit en ADULTS ; chaîne de trois mots | bandeau |
| 10 Pub Meta | le système retourné contre lui-même | un verbe qui tourne devant « IT » | bandeau |

Deux clips voisins n'ouvrent jamais de la même façon : mot derrière la tête (1), point seul (2), page (3), règle vide (4), phrase en italique (5), frise (6), mot barré (7), mot derrière la tête rouge (8), mot qui grandit (9), visage seul (10).

## 8. Les quatre tests, mis à jour

1. **Sans le son**, comprend-on l'idée ?
2. **Sans le graphisme**, perd-on quelque chose ? Si non, on le retire.
3. **Suit-on le point** du début à la fin sans le perdre ni le voir deux fois ?
4. **Capture d'écran au hasard** : ressemble-t-elle à une affiche composée, ou à un modèle ?

## 9. Ce que cette direction ne règle pas

- Les logos des micros (SHURE, MEDIA POUCH) : toujours à trancher.
- La réponse des organisateurs sur le contenu « AI-generated » : ces graphismes sont du code, pas des images générées, mais c'est moi qui l'écris.
- Tout ce vocabulaire **demande du code** : il ne peut pas exister sans lever ta règle « aucune modification du code » pour le prototype.
