# Bible des gestes : M1 à M12, et les deux gestes proposés

Complète `02_DIRECTION_VISUELLE.md` §3 (le tableau court des gestes), sans le modifier. Pour chaque geste : à quoi il sert, quand l'utiliser et quand non, ses valeurs exactes, comment le contrôler sur une image fixe, **ce qui le rend générique ou « fait par une IA »**, son son, et combien de fois il peut servir dans un clip.

Les valeurs reprennent la direction, plus les corrections D1 à D7 (`04_REFERENCES_COMPLEMENT.md`, `08_REFERENCES_HUMAINES.md`) quand elles sont validées. Une valeur marquée *(D…)* dépend de ta validation.

## Règles communes à tous les gestes

1. **Le mot affiché est le mot en train d'être dit.** Un geste part 40 ms avant le mot qu'il accompagne, jamais après la fin du mot.
2. **Un seul objet bouge à la fois.** Si deux gestes se chevauchent, le second attend la fin du premier, ou le premier est raccourci.
3. **Une seule propriété de forme change à la fois** *(D1)* : remplissage, puis ouverture. Position et taille peuvent bouger ensemble pendant un trajet.
4. **Lisibilité :** un mot reste entier à l'écran au moins **0,8 s** (un mot court) ou **0,3 s par mot** (une ligne). Les storyboards ont trouvé quatre violations dans les fiches (LACK, SOFTWARE, MONEY, le point final du clip 3).
5. **Même côté à l'entrée et à la sortie** (R70) : un objet qui arrive par le haut repart par le haut.
6. **Sorties :** 140 ms, opacité seule ; 60 ms de vide avant l'entrée suivante.
7. **Coupe et geste :** un geste ne commence jamais dans les 3 images avant une coupe. Un élément du bandeau peut traverser une coupe (il est fixé à l'écran, pas à l'image).
8. **Rien d'inventé :** aucun mot, chiffre ou citation qui ne soit pas dit dans le clip ; une citation entre guillemets est exacte, mot pour mot.

## M1. Notification : le point arrive

| | |
|---|---|
| Sert à | annoncer « quelque chose te concerne » ; c'est la pastille rouge du téléphone |
| Valeurs | disque 28 px, `#E5322D` ; échelle 0,6 → 1,08 en 150 ms `cubic-bezier(.23,1,.32,1)`, puis 1,08 → 1 en 110 ms ; opacité 0 → 1 sur 90 ms |
| Quand | une fois au début (accroche) ; ensuite seulement quand le point réapparaît après une absence |
| Quand non | jamais deux M1 en moins de 2 s ; jamais sur un passage sensible (clip 3, enfants ; clip 6, aveu) |
| Contrôle | image à +2 images : un disque déjà visible, un peu plus grand que sa taille finale ; à +8 images : 28 px exacts |
| Ce qui le rend générique | un rebond en plusieurs oscillations (ressort de dessin animé) ; une ombre ou une lueur ; un chiffre dans la pastille (« 1 ») ; partir d'une échelle 0 |
| Son | le tic, toujours le même fichier |
| Budget | 1 à 3 par clip |
| Clips | 1, 2, 3, 4, 5, 8 (voir la matrice) |

## M2. Point voyageur

| | |
|---|---|
| Sert à | relier deux idées par le même objet ; l'œil suit, donc la scène change sans rupture |
| Valeurs | ligne droite ou arc bas (flèche 12 % de la distance) ; 420 ms sous 400 px, 520 ms au-delà ; `cubic-bezier(.77,0,.175,1)` ; trois fantômes à 40, 25, 12 % décalés de 2 images ; arrêt net |
| Quand | quand le point change de rôle (pastille → lettre ; règle → règle) |
| Quand non | pour « animer » un temps mort ; un trajet doit toujours finir sur quelque chose qui a un sens |
| Contrôle | image au milieu du trajet : point + trois fantômes alignés sur la courbe, aucun flou |
| Ce qui le rend générique | flou de mouvement fort, traînée continue (comète), rebond à l'arrivée, trajectoire en S décorative |
| Son | aucun (le son est sur l'arrivée, si elle est un événement) |
| Budget | 2 à 5 par clip |

## M3. Plein / vide

| | |
|---|---|
| Sert à | dire le **manque** ; c'est le geste le plus chargé de sens de la campagne |
| Valeurs | remplissage qui s'efface en 200 ms ; reste un anneau gris `#8A9099` d'épaisseur **12 % du diamètre** *(D2)* ; l'inverse (anneau → plein rouge) en 200 ms pour « c'est là » |
| Quand | LACK (clip 2), la règle sans curseur (clip 4), les récompenses qui manquent (clip 7) |
| Quand non | pour décorer ; un anneau vide doit toujours vouloir dire « absent » |
| Contrôle | l'anneau n'est jamais rouge ; son épaisseur se lit à 28 px (4 px) comme à 118 px (14 px) |
| Ce qui le rend générique | anneau de chargement qui tourne ; anneau en pointillés animés ; anneau de progression |
| Son | tic grave (le tic, une tierce plus bas) quand le plein devient vide ; rien dans l'autre sens, sauf à la chute |
| Budget | 1 ou 2 par clip |

## M4. Point final

| | |
|---|---|
| Sert à | fermer ; c'est la signature de la série *(D5)* |
| Valeurs | 28 px (ou 0,2 × la taille du texte qu'il suit), posé sur la ligne de base, 12 px après la dernière lettre *(R71)*, montée de 8 px en 240 ms `cubic-bezier(.23,1,.32,1)`, sans dépassement ; reste jusqu'à la dernière image |
| Quand | dernière image de chaque clip, sauf le clip 2 (exception voulue : l'anneau vide) |
| Contrôle | dernière image : un seul rouge, le point ; il répond à la première image du clip |
| Ce qui le rend générique | un point qui clignote, qui pulse, ou qui devient un logo |
| Son | note de fin, 30 ms après la pose |
| Budget | 1 (plus, au clip 3, le point qui ferme la page d'ouverture) |

## M5. Filet

| | |
|---|---|
| Sert à | donner un sol aux mots ; remplacer les boîtes et les pastilles |
| Valeurs | 3 px blanc cassé (2 px gris pour un repère) ; tracé de gauche à droite en 320 ms `cubic-bezier(.23,1,.32,1)` ; sortie 140 ms. Animé « en deux » *(D7, à l'essai)* |
| Variante réactive *(D4)* | sous le mécanisme du clip 7 seulement : un pic de 40 px qui se dessine et s'efface en 300 ms quand le point tombe |
| Contrôle | horizontal au pixel ; jamais d'extrémité arrondie |
| Ce qui le rend générique | souligné qui « rebondit », filet en dégradé, filet lumineux |
| Son | aucun |
| Budget | libre, mais il porte toujours un mot ou un point |

## M6. Deux voix

| Voix | Police | Entrée | Sens |
|---|---|---|---|
| Affirmation | Bahnschrift gras condensé, capitales | masque qui se lève : le mot monte de sa hauteur derrière son filet, 260 ms `cubic-bezier(.23,1,.32,1)` | ce que le clip affirme |
| Rapportée | Georgia gras italique, minuscules, guillemets typographiques | fondu + flou 3 px → 0, 300 ms | ce que **quelqu'un d'autre** a dit |

| | |
|---|---|
| Quand non | la voix rapportée n'est jamais en capitales, jamais en rouge ; un passage dit par AJ lui-même n'est jamais en italique |
| Contrôle | deux voix ne sont jamais à l'écran ensemble, sauf au clip 3 si tu le valides |
| Ce qui le rend générique | lettres qui entrent une par une avec rebond ; texte qui s'écrit à la machine avec curseur ; police manuscrite |
| Charge | quatre mots au plus hors sous-titres ; au-delà, masquer les sous-titres pendant le passage (clip 3) |

## M7. Mot-objet

| | |
|---|---|
| Sert à | faire **se comporter** le mot comme ce qu'il dit (R39, R51, R66) |
| Règle | **une seule propriété** par mot : interlettrage (DELAY), hauteur (KIDS → ADULTS), lettre remplacée par le point (JOY), défilement (ALGORITHMIC FEEDS), réécriture (MUSICALLY → TIKTOK), retournement (ITSELF) |
| Quand non | si le comportement demande une explication ; si deux mots-objets se suivent à moins de 4 s |
| Contrôle | sur une image fixe au milieu du geste, le mot reste lisible |
| Ce qui le rend générique | mot qui tremble, qui « glitche », qui se découpe en morceaux colorés ; tout effet qui s'applique à n'importe quel mot |
| Son | au plus un tic, sur l'état final |
| Budget | 1 ou 2 par clip |

## M8. Règle graduée

| | |
|---|---|
| Sert à | mesurer : un trajet (FREE → PAY), un réglage (les cadrans), un âge |
| Valeurs | filet M5 + graduations de 14 px tous les 111 px (règle de 888 px) ; seuls textes posés : des mots dits |
| Contrôle | aucun chiffre qui ne soit pas dit ; graduations régulières |
| Ce qui le rend générique | règle avec chiffres inventés (0 %, 50 %, 100 %) ; jauge en arc de cercle ; barre de progression arrondie |
| Budget | 1 par clip |

## M9. Mécanisme

| | |
|---|---|
| Sert à | montrer un processus qui fonctionne sous les yeux (R43) |
| Exemples | la barre qui se scinde (clip 8) ; la rangée d'anneaux où le point tombe à intervalles irréguliers (clip 7) |
| Règle | le mécanisme fonctionne au moins **trois fois** à l'écran avant qu'on le nomme ; rien n'y est écrit qui ne soit dit |
| Ce qui le rend générique | schéma en cases avec icônes et flèches ; organigramme |
| Budget | 1 par clip, dans le creux d'attention (40 à 60 % du clip) |

## M10. Bascule claire

| | |
|---|---|
| Valeurs | le point grossit de 28 px au plein cadre en 340 ms `cubic-bezier(.3,0,.8,.15)`, rouge 2 images, puis blanc cassé ; retour par coupe franche |
| Constat | **un seul clip l'utilise** (le 3, en sens inverse). Le geste est bon, mais rare ; il ne doit pas être ajouté pour « faire de la variété » |
| Ce qui le rend générique | volet coloré, transition en forme, zoom-transition |
| Budget | 0 ou 1 par clip |

## M11. Fenêtre

| | |
|---|---|
| Valeurs | l'image se recadre dans la moitié haute (1080 × 1040) en 460 ms `cubic-bezier(.77,0,.175,1)` ; scène noire y 1060 à 1720 ; filet de couture tracé en même temps |
| Ouverture | **avant** le premier mot de la scène basse, sur la fin de la phrase précédente (clip 3 : sur « saying that ») |
| **Retour, règle nouvelle** | si une coupe tombe moins de 0,5 s après la fin de la scène basse, **la coupe rend le plein cadre** ; sinon retour en 380 ms. Trouvé deux fois (clips 1 et 3) : un recadrage coupé au milieu ressemble à une erreur |
| Contrôle | le visage reste entier dans la moitié haute ; aucun élément ne chevauche la couture |
| Ce qui le rend générique | écran partagé avec bord arrondi ou ombre ; image qui rétrécit au lieu de se recadrer |
| Budget | 1 par clip au plus |

## M12. Mot derrière la tête

| | |
|---|---|
| Valeurs | Bahnschrift gras condensé, 285 px au plus, calé sur la ligne des cheveux ; silhouette devant |
| Lisibilité | **0,8 s au moins** avant la coupe suivante. Le clip 4 (MONEY, 0,23 s) ne la respecte pas : remplacé par un mot en gros dans les sous-titres |
| Constat | **sept clips sur dix** l'utilisent. C'est notre meilleure signature héritée (Ref 1), mais l'audit reprochait déjà « la même recette à chaque clip ». Proposition : **au plus un M12 par clip**, et pas en ouverture de deux clips voisins (aujourd'hui, 1 et 9 ouvrent sur un M12, 8 aussi : 8 et 9 se suivent) |
| Ce qui le rend générique | mot en contour lumineux, mot avec ombre portée, mot qui tourne |
| Son | coup sourd |

## Gestes proposés (à valider)

| Code | Geste | Valeurs | Clips |
|---|---|---|---|
| **D3 / M13** | Remplacement | flou horizontal 24 px → 0, 180 ms, 80 px de déplacement ; le mot sortant part du même côté | 9, 10 |
| **D4 / M5r** | Filet réactif | pic de 40 px, 300 ms, à chaque chute du point | 7 |

## Matrice : quel clip utilise quoi (d'après les fiches v7)

● = utilisé ; ○ = absent. Compté dans les fiches, avant les corrections des storyboards.

| Clip | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 | M11 | M12 | Remarque |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Users | ● | ● | ○ | ○ | ● | ● | ● | ● | ○ | ○ | ● | ● | **pas de M4** alors qu'il ferme sur le point : c'est un M2 qui se pose. À écrire en M4 |
| 2 Like | ● | ● | ● | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ● | exception M4 voulue ; JOY/LACK est un M7 non nommé dans la fiche |
| 3 Documents | ● | ● | ○ | ● | ● | ● | ○ | ○ | ○ | ● | ● | ● | le plus complet |
| 4 Cadrans | ● | ● | ● | ○ | ● | ● | ○ | ● | ○ | ○ | ○ | ● | M12 retiré par le storyboard |
| 5 Not your fault | ● | ● | ○ | ● | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | le plus sobre, exprès |
| 6 Trois filles | ○ | ○ | ○ | ● | ● | ● | ● | ● | ○ | ○ | ○ | ○ | le point n'apparaît qu'à la fin : bon contraste avec le 5 |
| 7 Produit | ○ | ● | ● | ○ | ● | ● | ● | ● | ● | ○ | ● | ○ | M3 implicite (anneaux) ; pas de M4 noté |
| 8 Verdict | ● | ○ | ○ | ○ | ○ | ● | ○ | ○ | ● | ○ | ● | ● | M12 trois fois (LOST, PUNISH) : en retirer un |
| 9 Enfants | ○ | ● | ○ | ● | ● | ● | ● | ○ | ○ | ○ | ○ | ● | ouvre sur M12 comme le 8 |
| 10 Meta | ○ | ○ | ○ | ● | ● | ● | ● | ○ | ○ | ○ | ○ | ○ | le point n'arrive jamais (pas de M1/M2) avant de se poser : à vérifier |

**Ce que la matrice montre**
1. **Le point final (M4) manque dans quatre fiches** (1, 2, 4, 7). Pour 2, c'est voulu ; pour 1 et 4, la chute existe mais n'est pas nommée M4 (anneau rempli au 4, point posé sur le N au 1) ; pour 7, il faut l'ajouter si D5 est validé.
2. **M12 est partout** (7 clips). Recommandation : un par clip au plus ; clips 8 et 9 ne s'ouvrent pas tous les deux sur un mot derrière la tête (proposer au 9 d'ouvrir sur le point seul, KIDS arrivant à « kids » au lieu d'être présent à l'image 0).
3. **M10 ne sert presque jamais** : on peut le retirer du vocabulaire de base et le garder en réserve. Un vocabulaire plus court est plus reconnaissable.
4. **M9 sert deux fois** (7 et 8), dans deux clips voisins : les deux mécanismes doivent être très différents (une rangée qui se remplit au hasard ; une barre qui se coupe). C'est le cas.
