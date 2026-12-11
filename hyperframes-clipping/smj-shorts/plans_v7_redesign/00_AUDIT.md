# Audit créatif : Social Media Justice (12 nov. 2026)

Ta note : 6 à 7/10. Ton diagnostic : animations datées, génériques, prévisibles, « esthétique IA ». Cet audit dit où je suis d'accord, pourquoi, et ce qui reste bon. Aucun code, aucune vidéo, aucun plan existant n'a été modifié : tout ce qui est nouveau est dans ce dossier.

## 1. Ce que j'ai relu

| Quoi | Fichiers |
|---|---|
| Brief | `BRIEF_SMJ.md`, `packaging/PACKAGING_CHAINE.md` |
| Direction en vigueur | `plans/DIRECTION_ARTISTIQUE.md` (v6), `SCENES_PAPIER.md`, `EMOJIS_NOTO.md`, `SPEC_CONSTRUCTION.md`, `DIRECTION_CREATIVE.md` |
| Fiches de production | `plans/00_INDEX.md`, `plans/01_users.md` à `10_pub_contre_meta.md` (et leurs versions `_v1`, `_v2`) |
| Rapports | `PROTOTYPE_S01.md`, `PROTOTYPE_S02_S03_S04.md`, `review/s0N_decoupage.md` |
| Vidéos produites | planches denses des clips 1 à 4 (`review/s0N_master*_dense*.jpg`), couvertures |
| Bibliothèque de motion | `motion-library/README.md`, `CATALOGUE_REFERENCES.md` (R01 à R37), fiches `STYLE_REF1` à `5`, `STYLE_MIXTE.md` |
| Skills | `choisir-motion`, `clipping-playbook`, `hyperframes-*` (lecture des descriptions) |

**Limite :** je n'ai pas revu en continu les vidéos de référence ; je me suis appuyé sur leurs fiches et planches déjà faites (R33 à R37). Tu parles des « deux références les plus récentes » : dans la bibliothèque, ce sont la Ref 4 (ner.oprime) et la Ref 5 (eightsenses, 2e reel), ajoutées le 8 nov. Si tu pensais à deux autres vidéos, elles ne sont pas dans la collection : envoie-les.

## 2. Ce qui est bon et qu'on garde

- **Le choix des passages et le découpage** : dix moments nets, des coupes vérifiées contre l'audio, des accroches qui sont des phrases réellement dites.
- **Les sous-titres** que tu as validés (minuscules grasses, mot par mot).
- **Le mot derrière la tête** (USERS, ADDICTION) : c'est l'élément le plus fort du clip 1, il a de la profondeur et il vient de la Ref 1.
- **La page typographique du clip 3** : la phrase qui se compose ligne par ligne, un seul mot rouge, le point final. C'est le moment le plus « dirigé » des quatre clips.
- **La palette** noir, blanc cassé, rouge signal, et la règle « un seul rouge ».
- **Le système de caméra** (alternance serré / moyen, paliers, punch) : rien à changer.

## 3. Pourquoi ça fait générique : sept causes

| # | Ce qu'on voit | Pourquoi ça sent le modèle |
|---|---|---|
| 1 | **Émojis animés en haut à droite du visage** (pouce, biceps, canne à pêche, balance, billets) | C'est exactement le geste des applis de sous-titres automatiques : un mot, un émoji. L'illustration est littérale et prévisible (« money » → billets), et ses couleurs (jaune, vert, rose) cassent une palette de trois couleurs. C'est la première cause. |
| 2 | **Feuille crème plein écran, texte en haut à gauche, deux tiers vides** | Composition de diapositive. Le visage disparaît 18 à 36 % du temps, alors que c'est lui qui retient. Le passage noir → crème → noir est brutal et répété. |
| 3 | **Grand mot + émoji centré dessous** (JOY + cœur, LACK + cœur brisé) | Mise en page « titre + pictogramme » : aucune relation entre les deux objets. |
| 4 | **Pastilles arrondies dans la bande du haut** | La puce d'interface par défaut. Elles nomment, elles ne montrent rien. |
| 5 | **Une seule entrée pour tout** (fondu + montée de 12 px, 240 ms) et un seul volet | Le mouvement n'a pas de sens propre : un cœur, un chiffre et un mot entrent pareil. C'est ce qui rend le montage prévisible au bout de dix secondes. |
| 6 | **Une seule voix typographique** (Bahnschrift capitales partout) | Pas de contraste entre ce qui est affirmé, cité, chuchoté. |
| 7 | **Chaque clip rejoue la même recette** (ouverture, feuille, émojis, mot final) | Dix clips, une formule. La Ref 1 et `PLAN_ANTI_FORMULE` disaient déjà de l'éviter. |

Et une cause de fond : **les graphismes illustrent les mots au lieu de porter l'idée.** Aucune scène ne fait comprendre quelque chose qu'on n'aurait pas compris en écoutant.

## 4. Une tension à trancher

Le 11 nov., ta consigne était : « motion graphique pauvre, trouve des animations toutes faites sur le web ». Je l'ai suivie avec les émojis Noto. Aujourd'hui, ce sont eux qui donnent l'air générique. Les deux retours sont justes : mes dessins en code étaient pauvres, **et** des pictogrammes tout faits sont génériques.

La sortie que je propose : ne plus **illustrer** du tout. Ni dessin, ni émoji. Le mouvement vient de la **typographie**, d'un **trait** et d'un **point**, qui se comportent selon le sens de la phrase. C'est le terrain où le code produit un rendu professionnel (toutes les références retenues sur Prompt Motion sont faites ainsi), et c'est compatible avec le brief (rien de généré, aucun logo, mots réellement dits).

**Risque que je ne cache pas :** c'est aussi du code, comme la version 5 que tu as jugée pauvre. La différence est le périmètre (type, trait, point, jamais d'image dessinée) et la précision des fiches. Seul un prototype le prouvera.

## 5. État de la production

| Clip | État | Jugement d'aujourd'hui |
|---|---|---|
| 1 Users | construit (v6) | ouverture et fin fortes ; deux feuilles à émojis génériques au milieu |
| 2 Bouton like | construit | 8 émojis en 26 s : le plus « appli de sous-titres » des quatre |
| 3 Documents internes | construit | le meilleur : typographie seule ; pages mal remplies, pastilles faibles |
| 4 Trois cadrans | construit | l'idée du cadran manquant est bonne, la liste à émojis la dilue ; AJ mime « cranking » et on ne le voit pas |
| 5 à 10 | plans seulement | même grammaire, donc mêmes défauts à venir |

Notes détaillées : `03_NOTATION.md`.
