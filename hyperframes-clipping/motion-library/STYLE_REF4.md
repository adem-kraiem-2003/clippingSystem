# Fiche de style : Ref 4 (ner.oprime, typographie calme sur cartes blanches et marine)

Source : fichier fourni par l'utilisateur le 8 nov. 2026, `Video by ner.oprime.mp4`, 12,0 s, 720x1280, copié dans [source_neroprime.mp4](evidence/refs/36_ref4_neroprime/source_neroprime.mp4).
Preuves : [planche de la page entière](evidence/refs/36_ref4_neroprime/sheet_001.jpg), [carte « after » seule, 0 à 6 s](evidence/refs/36_ref4_neroprime/inner/sheet_001.jpg), [6 à 12 s](evidence/refs/36_ref4_neroprime/inner/sheet_031.jpg), [la fuite de lumière image par image](evidence/refs/36_ref4_neroprime/glitch_sheet.jpg).
Ce qu'il faut regarder : la grande carte « after » (392x695 px au milieu de la page). La carte « before » et le logo servent seulement à présenter le travail.

## Ce qui se passe, mot par mot

Sujet de l'extrait : l'orateur dit que les gens avisés veulent tout savoir avant de décider, que l'occasion alors s'est envolée, et que la seule certitude absolue qu'on ait dans la vie est la foi. Les mots du tableau sont ceux qui s'affichent.

| Temps | Mot | Ce qu'on voit |
|---|---|---|
| 0,0-0,2 | the | carte blanche, un tout petit « the » noir au milieu |
| 0,2 | the smartest | « the » reste petit, « smartest » arrive en gras bleu marine, serré |
| 0,4-0,6 | people | « people » noir moyen, avec une petite icône grise de groupe de personnes au-dessus |
| 0,8 | want to | deux petits mots noirs très espacés |
| 1,0-1,4 | everything | **carte pleine bleu marine**, mot blanc |
| 1,6-2,0 | before, they decide | retour blanc : « before » noir gras ; « they » tout petit au-dessus de « decide » bleu marine |
| 2,2 | decide | le mot se **floute** avant la coupe |
| 2,4-3,6 | if, wait, till, know, everything | **coupe sèche sur la vidéo** : un seul mot blanc gras, centré à hauteur de poitrine, qui remplace le précédent à chaque mot dit |
| 3,8-4,2 | the opportunity | carte blanche : « the » minuscule au-dessus de « opportunity » bleu marine |
| 4,4-4,8 | gone | « gone » noir, seul, un peu plus bas que le centre |
| 4,93 | and | **fuite de lumière orange de 1 à 2 images** sur la coupe vers la vidéo, puis la vidéo propre |
| 5,0-6,0 | that's, not, just, in, finance | mots blancs centrés sur la vidéo (lecture à 0,2 s près) |
| 6,2-7,3 | I think that's true in life… | carte blanche, texte noir moyen qui se **tape** lettre par lettre, point de suspension à la fin |
| 7,4-8,0 | wait, we, have | autre plan, plus serré, mêmes mots blancs centrés |
| 8,2-9,0 | absolute | « absolute » grand et blanc, puis **« certainty » minuscule en serif italique dessous** (à 8,8 s) |
| 9,2-9,6 | there's no absolute | **carte marine**, trois mots blancs **très espacés** sur la largeur, chacun posé à son tour |
| 9,8-10,2 | certainty in life | carte blanche : « certainty » bleu marine gras, puis « in life » en serif italique minuscule dessous |
| 10,4-11,8 | the only absolute certainty faith | retour vidéo, mots blancs centrés, un par un |

## Les règles du style

1. **Une idée, une carte.** Des cartes pleines (blanc ou bleu marine), sans décor, qui alternent avec la vidéo : carte, vidéo, carte. Chaque segment dure 0,2 à 1,4 s.
2. **Un mot à la fois, au centre.** Sur la vidéo comme sur les cartes, jamais de ligne de sous-titre en bas.
3. **Deux niveaux dans un même mot.** Un mot de liaison tout petit (« the », « they ») au-dessus du mot fort, ou un mot en serif italique minuscule dessous (« certainty » sous « absolute », « in life » sous « certainty »).
4. **Le mot fort est en gras bleu marine serré**, le reste en noir (carte blanche) ou en blanc (carte marine ou vidéo). Un seul accent de couleur.
5. **L'icône explique le mot** : un petit groupe de personnes gris au-dessus de « people ». Jamais colorée.
6. **Mots espacés** (« want   to », « there's   no   absolute ») : ils tombent un par un sur la largeur de la carte marine.
7. **Entrées et sorties soignées** : mot flou avant la coupe, texte tapé, et une fuite de lumière orange de 1 à 2 images quand on passe d'une carte à la vidéo.
8. **Cadence rapide** : un changement toutes les 0,2 à 0,6 s, plus vite que nos clips.

Couleurs relevées : carte marine `#022457`, mot fort `#082571`, blanc `#FFFFFF`, fond de page gris `#D2D2D2`. Le rouge-orange n'existe que dans la fuite de lumière.

## Quand s'en servir, et quand non

- **Oui** : une phrase calme, abstraite ou philosophique (« certainty », « faith », « opportunity »), une conclusion où l'orateur pèse ses mots, un clip qui doit paraître sobre après plusieurs clips bruyants.
- **Non** : humour, récit physique, énumération d'étapes (le panneau à nœuds de la Ref 2 est meilleur).
- **Conflit avec une décision de l'utilisateur** : les sous-titres a14s_v1 sont gardés en bas de l'image. Le mode « un mot centré sur la vidéo » ne s'applique donc que si l'utilisateur le demande ; on prend seulement les **cartes** et la **fuite de lumière**.

## Ce qu'on a déjà, ce qui manque

| Élément | État chez nous |
|---|---|
| Carte pleine de couleur avec texte (famille C) | existe : `variete_rl.poster`, mais en lignes empilées et bruyantes |
| Mot de liaison minuscule + mot fort | à construire (carte « calme », coût S) |
| Mot serif italique minuscule sous le mot fort | à construire avec la carte calme (police Georgia italique déjà là) |
| Icône qui illustre le mot | à construire, ou utiliser un émoji Noto statique (CC BY 4.0) |
| Mots espacés sur la largeur | à construire avec la carte calme |
| Mot flou avant la coupe, texte tapé | CSS simple, coût S |
| Fuite de lumière orange de 1 à 2 images | nouvelle transition `fuite`, calque orange en mode « écran » sur 2 images, coût S |
| Un mot blanc centré sur la vidéo | à construire seulement si l'utilisateur change la règle des sous-titres |

Ne rien construire avant qu'un clip le demande : voir [STYLE_MIXTE.md](STYLE_MIXTE.md), section « Réserve de techniques ».
