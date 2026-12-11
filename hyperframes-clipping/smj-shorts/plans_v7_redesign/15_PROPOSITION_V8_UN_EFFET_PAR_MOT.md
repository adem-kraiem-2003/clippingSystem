# 15. Proposition v8 : un effet par mot (12 nov. 2026)

Réponse à : « le rythme actuel est très joli, le zoom est parfait, mais le motion graphique est pauvre ; garder ce rythme, en créer un second pour les moments très forts ou sentimentaux ; comme dans la campagne John Morgan, chaque mot a un effet spécial ; proposer une amélioration. »
**Document de proposition : rien n'est codé, rien n'est rendu.** Les 10 clips v7 et leurs finals ne sont pas touchés.

## 1. Ce qui ne bouge pas

| Verrouillé | Pourquoi |
|---|---|
| Montage, cadrages, zoom et caméra (`camera`, `cadre`, `step`) | « le zoom et tout est parfait » |
| Rythme actuel, appelé **rythme A** ci-dessous | « le rythme actuel est très joli » |
| Sous-titres de base (placement, police, masquage dans les fenêtres) | validés |
| Sonie −14 LUFS, voix, `retirer`, alignement forcé | contrôles passés |
| Règles de la campagne : aucun logo, **aucun contenu généré par IA**, #SocialMediaJustice, pas de moquerie | brief Reach |

## 2. Ce que j'ai mesuré (clips v7, effets graphiques propres à un mot ou à un groupe de mots)

| Clip | Mots | Effets | Un effet tous les | Mots par effet |
|---|---|---|---|---|
| 5 | 91 | 7 | 3,1 s | 13,0 |
| 6 | 170 | 14 | 2,4 s | 12,1 |
| 4 | 128 | 15 | 1,8 s | 8,5 |
| 2, 3 | 108, 129 | 17, 21 | 1,6 s | 6,1 à 6,4 |
| 7, 8, 9, 10 | 93 à 125 | 16 à 22 | 1,2 à 1,4 s | 5,4 à 5,9 |

Et, en plus, le bandeau n'a **aucun graphisme animé pendant 31 à 76 % du temps** (clips 3 à 9). La référence qu'on s'était donnée (Ref 3, R35 : « un changement visible toutes les 0,6 à 1,1 s », « la forme du mot suit son sens ») est donc à 2 ou 3 fois de distance. Le défaut n'est pas le rythme de montage, c'est que la plupart des mots n'ont **rien qui leur arrive**.

Deux erreurs de ma part à corriger au passage :
- LOST (clip 8) est à l'écran dès l'image 0, **avant** le mot « lost » (1,89 s) : la leçon de `a14s` était « un effet tombe sur son mot exact, jamais avant ».
- Les recettes du catalogue (barre, anneaux, échange de lettres) ont été construites à leur version la plus pauvre : un seul état, pas de mouvement secondaire, pas de son propre.

## 3. Le principe : chaque mot bouge, et la forme suit le sens

Trois niveaux, appliqués automatiquement à partir de l'alignement des mots, puis corrigés à la main pour les mots-clés.

| Niveau | Quels mots | Ce qui leur arrive | Budget |
|---|---|---|---|
| **1. Mot-clé** | noms, chiffres, verbes de sens, négations, mots-émotion (environ 1 mot sur 4) | un effet propre choisi selon le sens (tableau §4), avec son petit son | un nouvel effet environ toutes les 0,8 à 1,2 s |
| **2. Mot de liaison** | and, but, because, so, then, or, to | micro-effet de 90 à 140 ms : un trait qui se prolonge, un tic, un connecteur qui se dessine | toujours discret, jamais seul à l'écran |
| **3. Mot ordinaire** | le reste | le sous-titre « suit » le mot : le mot dit s'allume, monte de 4 % et redescend, les autres restent calmes | aucune surcharge |

Règles de lisibilité : **un seul grand effet à la fois**, les micro-effets autour ; jamais deux rouges ensemble ; un effet ne cache jamais le visage ni le sous-titre ; sur les passages graves, un effet doux (fondu, flou qui se dissipe), jamais de flash ni de secousse.

## 4. Grammaire des effets (la forme suit le sens), avec des mots de l'interview

| Famille | Mots déclencheurs | Effet | Source |
|---|---|---|---|
| **Quantité** | six / three million, 19, 12, 13, 15, « tens of billions » | compteur qui roule jusqu'au chiffre (chiffres à chasse fixe), barre qui se remplit ou se scinde | code (barre déjà faite) |
| **Perte, rejet** | lost, against, broken, never, not | le mot tombe avec du poids, léger tremblement, fissure ou décalage de couleur ; mot barré par un filet rouge | code ; `mot_geant` style `barre` de Raw Law |
| **Temps, âge** | younger, forever, delay, before, after | lettres qui s'espacent ou se resserrent (`espace`), balayage, retour en arrière | `variete_rl.espace` |
| **Taille, pouvoir** | kids, adults, undefeated, giant, whole | le mot grandit ou rétrécit à l'échelle de ce qu'il dit | code (déjà fait pour KIDS/ADULTS) |
| **Addiction, boucle** | addictive, notifications, likes, hooked | pulsation en boucle, rouleau de machine à sous, orbite | code |
| **Argent, loi** | million, damages, court, settled, verdict, punish | tampon (impact + son sourd), ligne de registre, balance si une animation libre existe | `mot_geant` style `tampon` ; Lottie ouvert (voir §6) |
| **Émotion douce** | fault, know, love, alive, loved | serif italique, flou qui se dissipe, couleur chaude, aucune secousse | `rpi` de la v7 |
| **Logique** | because, so, and then, but | un connecteur se dessine entre deux objets à l'écran | code |

Une règle contre l'effet « formule » (leçon du 8 nov. : « joli mais IA ») : **deux clips voisins n'ouvrent jamais pareil**, au plus deux lignes en serif italique par clip, et la couleur d'accent suit l'émotion.

## 5. Deux rythmes

| | **Rythme A** (actuel, amélioré) | **Rythme B** (rafale) |
|---|---|---|
| Où | la plupart des clips | quelques clips aux moments très forts ou sentimentaux |
| Montage et zoom | inchangés | mêmes zooms, paliers plus serrés à tester sur le prototype |
| Effets | niveaux 1 + 2 + 3, un effet neuf toutes les 0,8 à 1,2 s | un effet neuf toutes les 0,4 à 0,6 s, éclairs de 2 à 4 images sur les impacts, essuyages rapides entre les plans |
| Sons | un son discret par famille d'effet | un coup par mot-clé, plus sec |
| Mesure visée | bandeau vide < 10 % ; ≥ 60 % des mots-clés avec leur effet | bandeau vide < 3 % ; un événement visible à 2,5 par seconde |

**Clips en rythme B (ma proposition, à valider)** : le 8 (verdict, le plus fort), le 3 (« ils savaient »), le 9 (les enfants d'abord) et le nouveau clip sentimental possible (§7). Les autres restent en A, dont 5 et 6 : un aveu supporte des effets doux, riches en détails mais lents.

## 6. Exemple concret : clip 8, deux passages mot par mot (rythme A amélioré ; entre crochets, ce que le B ajoute)

**0 à 2,4 s : « youtube and meta went to court and lost »**

| Mot | Instant | Effet | Son |
|---|---|---|---|
| youtube | 0,05 | le mot s'écrit à gauche sur un filet (un nom est une étiquette) | tic |
| and | 0,67 | le filet se prolonge de 40 px | rien (micro) |
| meta | 0,79 | le second nom arrive de la droite sur le même filet | tic |
| went to | 1,23 | les deux noms glissent l'un vers l'autre | glissement |
| court | 1,49 | tampon « COURT » : impact, les deux noms sont pressés [+ éclair de 3 images] | coup sourd |
| and | 1,79 | micro | rien |
| **lost** | **1,89** | **LOST rouge tombe derrière la tête avec du poids ; les deux noms se fissurent et grisent** [+ secousse de 6 px sur 4 images] | impact grave |

**12,7 à 17,6 s : « they had to pay six million, three million was for the actual damages, and then three million was because the evidence was so bad »**

| Mot | Instant | Effet |
|---|---|---|
| pay | 12,83 | une ligne de registre se trace, un petit tampon « PAID » reste en attente |
| six million | 12,99 | compteur qui roule de 0 à 6 en chiffres géants, MILLION dessous ; la barre se remplit |
| three million | 13,61 | la barre se scinde, le compteur passe de 6 à 3 sur la moitié gauche |
| actual damages | 14,43 | « ACTUAL DAMAGES » s'écrit lettre par lettre, souligné d'un balayage |
| and then | 15,25 | micro : un trait relie les deux moitiés |
| three million | 15,41 | second compteur 0 → 3 sur la moitié droite |
| because | 16,07 | une flèche se dessine de la moitié rouge vers son étiquette (connecteur logique) |
| evidence | 16,71 | la moitié rouge se tamponne « EVIDENCE », texture de papier déchiré |
| so bad | 17,13 | « BAD » en rouge brut, tremblant [+ éclair de 2 images, coup grave] |

Ce passage passe de 4 effets à environ 9 en 4,8 s. Le point rouge reste la signature : posé à la fin des phrases fortes, plus comme seul objet du clip.

## 7. Où se procurer les effets (règle : open source d'abord, pas d'IA)

| Source | Usage | Condition |
|---|---|---|
| **Boîte à outils Raw Law déjà écrite** (`rawlaw-shorts/tools/variete_rl.py`, `hybrid_rl.py`, `fx_rl.py`) | tailles `gros`, `brut`, `espace` ; `mot_geant` (contour, aplat, feutre, découpe, tampon, barre) ; `fige` + repère ; essuyage diagonal | à copier dans un module neuf `tools/v8_*.py`, originaux intacts |
| Code dessiné ici (kit v7) | compteurs, barres, connecteurs, rouleaux | déjà en place |
| Animations Lottie ouvertes (Noto : balance, pièce, cloche, sablier, etc.) | uniquement quand un objet dessiné serait pauvre ; pas en feuille plein cadre (c'est ce qui sonnait « IA » en v6) | CC BY 4.0, mention dans la description ; seuls les fichiers déjà testés sont téléchargeables, **après ton accord** |
| Sons CC0 (Kenney, bibliothèque des campagnes passées, jamais les fichiers « faah ») | un son par famille d'effet | déjà dans les dossiers |
| **Interdit ici** | images générées par IA (utilisées dans Raw Law), logos, marques | brief Reach : une infraction = exclusion |

Nouveau clip possible, à ne lancer qu'avec ton accord : **2840 à 2905 s** de l'interview (« i have beautiful beautiful daughters… have fun, have passion, know that they're loved, be your most alive authentic self »), jamais utilisé, très sentimental. Le passage sur le suicide (1292 s) n'est pas proposé.

## 8. Plan de travail proposé

| Étape | Contenu | Sortie |
|---|---|---|
| 1 | tu valides ce document : grammaire, liste des clips en rythme B, le clip sentimental | décision |
| 2 | fiche mot par mot **complète** de deux clips (tous les mots, avec instants et sons), en markdown | `fiches/` |
| 3 | prototype : **le clip 8 en rythme B** et **le clip 7 en rythme A amélioré** (même montage que la v7, seuls les effets changent) | deux aperçus + comparaison v7 / v8 |
| 4 | tu juges (la note est la tienne) ; si ≥ 8,5, application aux autres clips un ou deux à la fois | |

Contrôles ajoutés au contrôle de rythme : part des mots-clés avec leur effet, part du bandeau vide, aucun effet avant son mot, deux rouges simultanés, effet sur passage grave.

## 9. Risques, dits franchement

1. **Trop d'effets = bruit.** C'est pourquoi les mots de liaison et ordinaires n'ont que des micro-effets, et pourquoi le prototype passe par ta note avant toute application.
2. **La grammaire peut paraître mécanique** si je l'applique sans choix : les mots-clés de chaque clip seront décidés un par un, la grammaire ne sert qu'à ne rien oublier.
3. **Je n'entends pas les sons** : je te donne la liste d'écoute.
4. Le rythme B demande de tester des paliers de zoom plus serrés ; si le zoom actuel ne s'y prête pas, B gardera exactement les cadrages actuels et ne jouera que sur les effets.

## 10. Décisions demandées

1. La grammaire « la forme suit le sens, un effet par mot-clé » te convient-elle ?
2. Rythme B pour quels clips ? (ma proposition : 8, 3, 9, et le clip sentimental de 2840 s)
3. Prototypes : clip 8 en B et clip 7 en A amélioré, d'accord ?
4. Veux-tu le clip sentimental de 2840 s ?
