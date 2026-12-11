# Plans de montage : Social Media Justice (10 clips), version 6

11 nov. 2026. Un fichier par clip, séquence par séquence. **Les clips 1, 2, 3 et 4 sont construits** (clip 1 : `../PROTOTYPE_S01.md` ; clips 2, 3, 4 : `../PROTOTYPE_S02_S03_S04.md`, construits dans la nuit du 11 au 12 nov. avec leurs écarts avec ces plans) ; les plans 5 à 10 sont écrits sur la grammaire de la version 6 et rien n'est monté d'après eux. L'ancienne version des plans est gardée dans `_v2_avant_v6/` (et la toute première dans `_v1_avant_revision/`).

## À lire, dans cet ordre

1. **`DIRECTION_ARTISTIQUE.md`** : ce que tes notes ont appris, le système (couleurs, polices, mouvement), le catalogue des éléments tels que construits, les règles de feuille et d'animation, les quatre tests. Il fait foi.
2. **`EMOJIS_NOTO.md`** : les animations tout faites (Google, CC BY 4.0), lesquelles existent, lesquelles n'existent pas, le vocabulaire du lot, l'attribution.
3. **`SCENES_PAPIER.md`** : les trois types de feuille et la liste des 15 feuilles du lot, avec leurs mots d'entrée et de sortie.
4. **`SPEC_CONSTRUCTION.md`** : ce que le moteur sait faire, ce qu'il faut ajouter (A1 à A10), l'ordre des travaux, les contrôles, les pièges. C'est le pont vers le code.
5. **Le plan du clip** (`01_users.md` à `10_pub_contre_meta.md`).

## L'idée en quelques lignes

- Le style part de la campagne John Morgan (sous-titres validés, zoom à paliers, mot derrière la tête, monde papier, listes), **épuré** : une palette (noir, blanc cassé, rouge signal), deux polices, la coupe pour seule transition.
- **Structure à moi, mouvement tout fait.** Je compose les mots, les feuilles, les listes, les étiquettes ; le mouvement des illustrations vient d'animations Noto jouées telles quelles (règle du 7 nov., rappelée le 11 nov.).
- Un clip, c'est une phrase forte, un à trois moments sur feuille papier, des animations sur les noms dits, et le visage plein cadre au moins 55 % du temps.
- Sur les passages sensibles (enfants qui souffrent, troubles de l'image du corps, accusations), **aucune animation** : typographie seule.

## Ce qui vient du brief Reach

- Aucun logo : pas de filigrane, pas d'icône d'application ; les marques dites s'écrivent en texte neutre.
- Contenu généré par IA exclu : rien n'est généré ; les images d'appui par IA du plan précédent sont abandonnées (`IMAGES.md`).
- Jeune public : aucun gros mot dans les dix passages, aucun passage sur le suicide, rien qui se moque.
- Texte affiché = mots dits.
- `#SocialMediaJustice` dans chaque légende ; lien du site en bio ; **ligne d'attribution CC BY 4.0 dans chaque description** (nouveau).

## Le lot, dans l'ordre de publication

| # | Clip | Durée | Ouverture | Feuilles | Anim. Noto | Fin |
|---|---|---|---|---|---|---|
| 1 | Users *(construit)* | 30,6 s | mot d'affiche USERS derrière la tête | 2 ; 38 % | 11 | ADDICTION rouge, image tenue |
| 2 | Le bouton « like » | 27 s + 1 | AJ serré, un pouce animé sur « like button » | 1 ; 19 % | 8 | cœur brisé animé, coupe |
| 3 | Les documents internes | 32 s + 1 | page plein écran : la phrase en capitales | 3 ; 44 % | 2 | « NOTHING » rouge, coupe |
| 4 | Les trois cadrans | 27 s + 1 | AJ serré, deux pastilles dont une en pointillés | 1 ; 24 % | 6 | Michael, « their kids » rouge, cœur |
| 5 | It's not your fault | 21,5 s + 1 | AJ serré, la phrase en `gros`, rien d'animé | 2 ; 20 % | 3 | carte papier finale, point rouge |
| 6 | Ses trois filles | 35 s + 1 | deux pastilles, « 12 » et « 13 » | 1 ; 12 % | 1 | « we didn't know » rouge, coupe |
| 7 | Le produit, pas le contenu | 32 s + 1 | page : « the content itself » + croix, « the product » + coche | 2 ; 31 % | 7 | « younger and younger », coupe |
| 8 | Le premier verdict | 24,7 s + 1 | AJ serré, « LOST » en rouge | 1 ; 23 % | 2 | le « wow » de l'hôte |
| 9 | Les enfants d'abord | 23 s + 1 | mot d'affiche KIDS → ADULTS | 1 ; 22 % | 3 | « the same psychology » rouge + cerveau |
| 10 | Pub contre Meta, sur Meta | 25 s + 1 | Michael en plein cadre, sa question | 1 ; 21 % | 5 | pastille rouge « the most addictive » seule |

Total des animations placées : 48, pour 31 animations distinctes ; 17 fichiers à télécharger pour les clips 2 à 10 (`EMOJIS_NOTO.md` §5).
**Deux clips voisins n'ouvrent jamais de la même façon** (affiche, pouce, page, pastilles, visage seul, pastilles, page, rouge, affiche, hôte) ; les fins alternent.

## Contrôle des accroches

J'ai passé les dix premières phrases dans l'outil de notation d'accroches de la skill `ig-reel` (`hookscore.py`, note sur 100, calculée sur le texte seul). L'outil prévient lui-même qu'il repère bien une mauvaise accroche mais départage mal deux accroches correctes : c'est une alerte, pas un juge.

| Clip | Accroche | Note |
|---|---|---|
| 6 | Even at 12 and 13, which all their friends do, but we still are holding out. | 58,5 (phrase entière) |
| 1 | The only two industries that use the word users are drug dealers and software. | 55,5 |
| 5 | It's not your fault. | 49,8 |
| 4 | What you don't notice is a dial that says be healthy for your kids. | 48,1 |
| 10 | I asked you, how are you marketing this lawsuit against Meta? | 45,6 |
| 8 | YouTube and Meta went to court and lost. | 38,8 |
| 9 | If you get the kids, you get the adults. | 37,8 |
| 2 | I was talking to the guy that invented the like button. | 34,2 |
| 3 | You're literally reading their own material to them in court. | 26,8 |
| 7 | This isn't about the content itself, it's about the product. | 20,4 |

- **Clip 7** : une variante note 62,2, « you get that addictive behavior before the age of 15 ». Je ne l'ai pas retenue en ouverture : elle mettrait en première seconde une affirmation scientifique que je n'ai pas vérifiée. Si tu la confirmes, elle peut ouvrir le clip à froid.
- **Clips 2 et 3** : notes basses parce que l'outil cherche des chiffres ; ce sont des accroches de curiosité. Je les garde.
- Les accroches sont des mots dits : on ne peut que choisir une autre phrase de l'interview.

## Comment lire un plan

Chaque plan a les mêmes sections : en-tête (message, format, ouverture, fin, feuilles, animations), **découpage** (plages de la source, ce qu'on retire, relevé sur l'alignement forcé `source/words_aligned.json`), **mots-ancres** (temps montés approchés à 0,5 s près), **séquence par séquence** (image, sous-titres, graphisme et animation, son), le détail des **feuilles**, une **carte brouillon** (YAML dans le vocabulaire de `SPEC_CONSTRUCTION.md`, à valider au montage : les phrases doivent correspondre mot pour mot à l'alignement), les **sons**, l'**emballage** (titre, légende, description avec la ligne d'attribution, tags, couverture), les **faits, à l'écoute et risques**, et les **contrôles propres au clip**.

## Ce qui reste à décider ou à écouter (je n'entends pas le son)

| Sujet | Où | Ce qui est attendu |
|---|---|---|
| **Logos des micros** (« SHURE », « MEDIA POUCH ») | tous les plans serrés | ton accord pour un flou fixe par caméra, ou l'attente de la réponse des organisateurs |
| **Ta note sur la version 6 du clip 1** | `../PROTOTYPE_S01.md` | elle décide si la grammaire est la bonne avant de construire le reste |
| **Style des animations** | `EMOJIS_NOTO.md` §6 | Noto (sans compte) ou un autre style que tu télécharges |
| **Réponses des organisateurs** | `../packaging/PACKAGING_CHAINE.md` §9 | contenu IA, promotion payante, logos : avant toute publication |
| **À l'écoute, clip 2** | plan 2 | « stronger » ou « stranger » |
| **À l'écoute, clip 3** | plan 3 | « in 2021 » ; la voix qui imite la défense |
| **À l'écoute, clip 4** | plan 4 | qui dit « ironically… » (Michael ou Danny) |
| **À l'écoute, clip 5** | plan 5 | « parent around » ; « kids are undefeated » |
| **À l'écoute, clip 6** | plan 6 | les âges ; « accounts on even at 12 and 13 » |
| **À l'écoute, clip 7** | plan 7 | « intermittent variable reward systems » ; « before the age of 15 » |
| **À l'écoute, clip 8** | plan 8 | les montants ; « in LA » |
| **À l'écoute, clip 9** | plan 9 | « musically » ; « eight-year-olds and ten-year-olds » |
| **À l'écoute, clip 10** | plan 10 | qui dit « meta ads, of course, we're throwing money as fast as we can » |

**Fait vérifié aujourd'hui** (clip 8) : verdict du 25 mars 2026 à Los Angeles, 3 millions de dommages réels et 3 millions de dommages punitifs (6 millions), Snap et TikTok réglés avant le procès (sources dans le plan 8).

## Ordre de travail conseillé

1. Ta relecture de ces plans, puis ta note sur le clip 1 en version 6.
2. Téléchargement des 17 animations du lot, ajouts A1 à A8 du moteur, essai sur le clip 2.
3. Trois par trois : **2, 3, 4 ; puis 5, 6, 7 ; puis 8, 9, 10**. Le clip 10 est le plus faible sur le message : à écarter si tu préfères neuf clips sûrs.
4. Avant toute publication : réponses des organisateurs, tags notés avec l'extension vidIQ (crédits épuisés jusqu'au 1er déc.), ligne d'attribution dans chaque description.

## Ce qui existe déjà

- Le clip 1 : `../finals/s01_master.mp4`, rapport `../PROTOTYPE_S01.md`, carte `../cartes/s01.yaml` ; versions gardées sous `../finals/` (v1 à v5).
- Avant ta consigne, un autre clip 1 avait été monté dans une autre direction (interface de téléphone, turquoise) : `../finals/u01_master.mp4`. Il ne suit ni ce système ni ces plans ; je le laisse en place, sans y toucher.
