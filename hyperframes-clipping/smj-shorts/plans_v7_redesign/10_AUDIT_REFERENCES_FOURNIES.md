# Audit des références que tu m'as fournies : les six questions du document

12 nov. 2026. Markdown seulement. Ce document comble un manque du rapport v1 : le document demande de **regarder les vidéos de référence fournies avant** et de ne pas les remplacer par les plus récentes. Mon rapport disait au contraire : « je n'ai pas revu les vidéos de référence image par image ». La direction v7 s'appuyait donc sur Prompt Motion (R38 à R43, des vidéos générées par IA) et très peu sur tes références.

**Ce que j'ai regardé aujourd'hui** (planches d'images en mon pouvoir, pas les vidéos en continu ni le son) : Ref 1, Ref 2, Ref 4, Ref 5 (`motion-library/evidence/refs/33` à `37`), le niveau de référence `a14s` (planche dense), et les trois vrais Shorts R07 (Hormozi), R08 (Abdaal) ; R02 et R05 par leurs fiches. **Ref 3** n'est pas dans la collection (Instagram demande une connexion) : je m'appuie sur l'analyse vidIQ du 8 nov.

**Les six questions du document**, pour chaque référence : (1) pourquoi c'est efficace ; (2) comment le mouvement fonctionne ; (3) durée et courbe ; (4) comment l'information passe ; (5) quel type de scène en profite ; (6) comment le reproduire **avec notre technologie** (voir `11_RESSOURCES_EXISTANTES.md`). Puis le verdict pour Social Media Justice.

## Ref 1 (R33) : « Edited by AI », 9,3 s, avant / après

1. **Efficace** parce que chaque groupe de mots change l'image et que **l'image montre littéralement ce qui est dit** : « tracking my face » fait apparaître un cadre jaune qui suit le visage, « buttons » fait pointer des flèches, « safe zone » trace un rectangle en pointillés. Une seule couleur d'accent (jaune), une base chaude et sombre. L'ouverture est une silhouette blanche lumineuse, puis « Wait, » : une question avant la première phrase.
2. **Mouvement** : les mots tournent en arc et passent derrière la tête (sujet détouré) ; coupe de 2 images sur une silhouette blanche ; monde papier crème, personne en silhouette noire, ruban brun tracé devant et derrière elle ; retour au plan réel avec le cadre de suivi et ses chiffres ; « 10x » géant derrière le sujet ; texte qui se construit en perspective.
3. **Durée / courbe** (fiche `STYLE_REF1.md`) : un grand changement toutes les **1 à 2 s**, un changement de texte toutes les 0,3 à 0,6 s, transitions de 2 à 4 images, ombres douces, flou d'entrée, **pas de rebond**.
4. **Information** : le texte animé **tient lieu de sous-titre** ; l'illustration est la démonstration.
5. **Scène** : un orateur qui explique un mécanisme ou un outil.
6. **Chez nous** : mot derrière la tête = `fx_rl` + détourage `matte_rl` (déjà là, M12) ; monde papier = feuilles de `signal_smj.py` ; cadre de suivi = recette `ai-tracking-box` de HyperFrames ; ruban = `svg-path-draw`.

**Pour SMJ.** *Retenu* : « le sens décide de la forme » (c'est le principe de la v7) et le monde papier avec la silhouette d'AJ en noir, **une fois par clip au plus**, comme planche (réserve, pas dans le prototype). *Écarté* : le cadre de suivi avec chiffres (il imite une détection par IA : l'aspect que tu rejettes) et le rythme d'un changement par seconde (un clip de procès doit rester crédible).

## Ref 2 (R34) : eightsenses.media, 7,8 s

1. **Efficace** par le **contraste d'échelle** : un mot géant (chromé) derrière la tête contre une ligne minuscule en capitales, puis une ligne en serif italique fin. Hiérarchie lisible sans effet.
2. **Mouvement** : le mot entre derrière la tête avec un trait de lumière qui le balaie ; la ligne en italique arrive en fondu flou ; des puces (« Sales call », « Prospect ») apparaissent ; une carte avec courbe se superpose.
3. **Durée** : environ 0,7 à 1 s par élément (planche : « EXACTLY » visible de 0,8 à 1,7 s).
4. **Information** : le mot-clé est visuel, la phrase est secondaire.
5. **Scène** : l'argumentaire d'un orateur face caméra.
6. **Chez nous** : `hybrid_rl` (mot chromé, puces, carte de verre).

**Pour SMJ.** *Retenu* : la hiérarchie géant / minuscule / italique (nos trois voix M6 en sont la version sobre). *Écarté* : le chrome, le verre, le panneau strié : le document interdit le « glassmorphism inutile » et ces finitions sont justement celles qui font « publicité générée ».

## Ref 3 (R35) : la forme du mot choisie par son sens, 23,7 s (lue via vidIQ)

1. **Efficace** parce qu'**aucun mot n'entre comme son voisin** : « perfect » en serif fin espacé qui s'écarte, « hard » en capitales rouges abîmées qui tremblent, « getting up » qui monte, « on your craft » en capitales condensées géantes. La couleur suit l'émotion (vert pâle pour « easy », rouge sombre pour « hard »).
2. **Mouvement** : un comportement par mot, avec des courbes qui varient (amorti lent, rebond sec), des zooms de 10 à 15 % sur les syllabes accentuées.
3. **Durée** : un changement visible toutes les 0,6 à 1,1 s ; un petit son par apparition.
4. **Information** : l'émotion est portée par la typographie.
5. **Scène** : récit à la première personne, opinion, aveu.
6. **Chez nous** : déjà en service dans `variete_rl.py` : tailles `brut`, `espace`, `gros`.

**Pour SMJ : c'est la référence humaine qui fonde M7, le mot-objet.** DELAY qui s'étire (clip 6) est l'`espace` de Ref 3 ; LACK peut s'écarter comme « perfect » (voir D9) ; JOY reste serré. Je l'avais rattachée à Prompt Motion (R39, R51) ; **la bonne source est ta Ref 3**, que R39 et R51 ne font que confirmer.

## Ref 4 (R36) : ner.oprime, 12 s

1. **Efficace** par la **simplicité** : un mot par carte, cartes blanches ou bleu marine, un seul accent (`#082571`), alternance carte / vidéo qui donne le rythme sans effet.
2. **Mouvement** : coupes franches ; mot flou juste avant la coupe ; texte tapé ; fuite de lumière orange de 1 à 2 images sur la coupe carte vers vidéo. Dans un mot : « the » minuscule au-dessus, mot fort en gras, serif italique minuscule en dessous.
3. **Durée** : 0,2 à 0,6 s par carte.
4. **Information** : le sous-titre est la carte.
5. **Scène** : phrase abstraite, philosophique ou conclusion posée.
6. **Chez nous** : `variete_rl.poster` (version bruyante) ; carte calme à construire (S).

**Pour SMJ.** *Retenu* : le **petit mot de liaison au-dessus du mot fort** (D13) : « the » en Georgia italique minuscule devant PRODUCT, par exemple ; et la carte calme comme version de notre « planche claire ». *Écarté* : la fuite de lumière (un effet de plus, signe de gabarit).

## Ref 5 (R37) : eightsenses.media n° 2, « Claude can't edit », 10 s

1. **Efficace** parce que la vidéo **est** sa propre démonstration, et parce que les infographies suivent la parole : le calendrier dont les lignes sont barrées une à une pendant que l'orateur compte les semaines.
2. **Mouvement** : cadran gradué avec un secteur de radar qui tourne derrière la personne ; lignes barrées successivement ; tampon « NEW LIFE » ; scène « écran » en perspective où la caméra s'éloigne ; titre vert-jaune rogné qui monte du bas ; **un point qui devient une puce de statut**.
3. **Durée** : un élément nouveau toutes les 0,6 à 1,2 s (lecture de la planche).
4. **Information** : le temps devient un objet graphique (calendrier).
5. **Scène** : durée, cycle, répétition, outil.
6. **Chez nous** : HUD de cadran (S à M), calendrier barré (M), scène écran 3D (L), `lead_dot` pour le point.

**Pour SMJ, deux apports directs.**
- **Le cadran (clip 4).** Ref 5 montre un vrai cadran gradué. Notre clip 4 parle de *« three dials »*, et ma fiche v7 empile quatre règles horizontales, qui demandent 320 px au-dessus de la tête alors que le plan serré n'en laisse que 130 à 160. **Un cadran, c'est notre anneau avec des graduations** : quatre cadrans de 150 px côte à côte occupent 170 px de haut et la largeur du bandeau. Le point rouge est l'aiguille de chacun ; le quatrième n'en a pas. C'est plus lisible (on voit un cadran, pas une règle) et ça règle le problème de place. → **D12**.
- **« Un point qui devient une puce de statut »** : un précédent humain pour notre point-notification.

## Niveau de référence : `a14s` (Raw Law, noté 8/10 par toi)

La planche dense montre ce qui lui vaut 8/10 : le mot en serif doré ou rouge **derrière la tête**, la **scène papier avec une métaphore dessinée** (iceberg et silhouette noire ; téléphone avec une silhouette à capuche), la plaque de nom, l'écran partagé, les sous-titres sobres.

**Ma v7 retire justement les métaphores dessinées**, qui sont ce que tu as noté 8/10 chez a14s. C'est le pari de la direction : remplacer l'illustration par un objet unique chargé de sens. **Je ne peux pas savoir si ce pari atteint 8,5**. Le prototype du clip 2 doit le dire, et je le signale d'avance dans le protocole (`06_PROTOCOLE_COMPARAISON.md`).

## R07 (Hormozi) et R08 (Abdaal) : les deux vrais Shorts d'information

- **R07** : le cadre ne change jamais ; de petits schémas au trait (cases M T W T F S S, « 45 MIN » qui devient « 15 MIN », étiquettes « FIX #3 ») sont posés au niveau des mains et mis à jour sur le mot dit. **Retenu** : « un petit schéma mis à jour sur le mot dit, jamais un panneau » (clips 7 et 8).
- **R08** : un tableau de trois colonnes reste en haut pendant tout le clip ; chaque livre cité vient s'y ranger. **Retenu** : **un repère qui persiste et se met à jour** (la frise du clip 6, les cadrans du clip 4).

## Tableau du tempo : nos clips contre les références

| Œuvre | Cadence du changement visuel | Source |
|---|---|---|
| Ref 4 | 0,2 à 0,6 s | fiche Ref 4 |
| Ref 3 | 0,6 à 1,1 s | fiche Ref 3 |
| Ref 5 | environ 1 s | ma lecture de la planche |
| Ref 1 | 1 à 2 s (grand changement) | fiche Ref 1 |
| Clip 2 v7, avant corrections | 9 moments graphiques dans le bandeau pendant les 14,5 premières secondes, puis **10,6 s sans graphisme dans le bandeau** (les sous-titres en gros et en rouge et les coupes de plan continuaient) | storyboard 05 |
| Clip 2 v7.1 | 13 moments dans le bandeau ; plus long intervalle sans graphisme : environ 6,5 s | `14_PLAN_DE_CONSTRUCTION_S02.md` |

Les références sont des Reels de 8 à 24 s faits pour accrocher ; nos clips durent 26 à 33 s et portent un propos grave : ils peuvent être plus lents, **mais pas vides**. Un tempo plancher est ajouté (D10).

## Ce que ces références changent à la direction v7 (propositions D8 à D14)

| # | Proposition | Vient de | Clips |
|---|---|---|---|
| D8 | Le point arrive **sans dépassement** (échelle 0,6 → 1, courbe de sortie forte). La règle `spring-pop-entrance` de HyperFrames dit que le rebond est « le premier motif de rejet des vidéos faites par agent » ; mon M1 avec dépassement de 8 % contredisait cette règle et ton reproche d'aspect « IA » | recette HyperFrames, R70 | tous |
| D9 | **La forme du mot suit son sens** : LACK et DELAY s'écartent (interlettrage), JOY et KIDS restent serrés ; jamais deux mots qui entrent de la même façon | **Ref 3** | 2, 6, 9 |
| D10 | **Tempo plancher** : jamais plus de 7 s sans graphisme dans le bandeau, sauf plan propre assumé et justifié dans la fiche ; le contrôle de rythme existant (un événement toutes les 2 s, un grand changement toutes les 4 s, sous-titres et caméra compris) continue de s'appliquer tel quel | Ref 1, 3, 4, 5 ; ta règle « jamais ennuyeux » | tous |
| D11 | **Continuité de l'objet** : il peut quitter l'écran, mais il revient **à la place où il est né**, et c'est le même objet qui se transforme | R58, **Ref 5** (point → puce) | 2, 5, 6, 10 |
| D12 | **Clip 4 : quatre cadrans côte à côte** au lieu de quatre règles empilées | **Ref 5** | 4 |
| D13 | Petit mot de liaison en Georgia italique **devant** le mot fort (« the » + PRODUCT), compté dans les quatre mots du bandeau | **Ref 4** | 7, 8, 10 |
| D14 | La silhouette d'AJ en noir sur crème (monde papier de Ref 1 et d'a14s) reste **la** planche claire d'un clip, au plus ; réserve, pas dans le prototype | Ref 1, a14s | 3, 9 |

## Limites de cet audit

- Planches d'images : aucune vidéo vue en continu, aucun son entendu.
- Ref 3 : lecture indirecte.
- Les durées de R02 et R05 viennent de leurs fiches (R02 : 17,5 changements de cadre par minute ; R05 : 16,4).
- Mes avis sur ce qui « fait IA » sont les miens ; c'est ta note qui tranche.
