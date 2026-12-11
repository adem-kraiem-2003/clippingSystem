# Plans de montage : Social Media Justice (10 clips)

11 nov. 2026, version révisée. Un fichier par clip, séquence par séquence. **Ce sont des plans : rien n'est monté d'après eux.**

Lire d'abord **`DIRECTION_ARTISTIQUE.md`** : palette, typographie, formes, mouvement, son, et les quatre tests à passer. Il fait foi sur tout le reste. Puis **`SCENES_PAPIER.md`** : les onze scènes papier à faire en code avec la skill lemo-opuscar, avec leurs mots d'entrée et de sortie (il fait foi sur les temps des scènes papier). `IMAGES.md` est la solution de rechange par images générées. La première version des plans est gardée dans `_v1_avant_revision/`.

## L'idée en trois lignes

- Le style part de la campagne John Morgan (sous-titres validés, zoom à paliers, mot derrière la tête, monde papier, trait de feutre, listes), **épuré** : trois éléments graphiques au plus par clip, une seule palette, deux polices.
- La chaîne se reconnaît à une matière (noir, blanc cassé, **rouge signal**) et à un signe, **le point rouge**, qui ouvre et ferme chaque clip.
- La variété vient de l'ouverture et de la composition, jamais d'un effet de plus.

## Ce qui vient du brief Reach

- Aucun logo : pas de filigrane, pas d'icône d'application ; les marques dites s'écrivent en texte.
- Contenu généré par IA exclu par le brief. Le montage n'utilise que de la typographie, des formes simples et des dessins au trait. Quatre images d'appui sont possibles si tu les génères (`IMAGES.md`), chacune avec un repli en code : à n'employer qu'en connaissant le risque, tant que les organisateurs n'ont pas répondu.
- Jeune public : aucun gros mot dans les dix passages, aucun passage sur le suicide, rien qui se moque.
- Texte affiché = mots dits.

## Le lot, dans l'ordre de publication

| # | Clip | Durée | Ouverture | Éléments graphiques | Fin |
|---|---|---|---|---|---|
| 1 | Users | 30 s | mot d'affiche USERS derrière la tête | mot d'affiche, pastilles, une carte | ADDICTION en rouge, image tenue |
| 2 | Le bouton « like » | 30 s | trait de feutre : cercle autour de « like button » | trait, cœur sur papier | « the broken part » souligné, coupe |
| 3 | Les documents internes | 35 s | affiche papier : la phrase plein écran | papier, pastilles, trait | « nothing » en rouge, coupe |
| 4 | Les trois cadrans | 28 s | scène papier : le cadran qui manque | cadrans sur papier, trait | réaction de l'hôte, « their kids » entouré |
| 5 | It's not your fault | 22 s | caméra seule, la phrase en capitales | points sur papier | carte papier avec la phrase |
| 6 | Ses trois filles | 37 s | deux pastilles, « 12 » et « 13 » | pastilles, frise sur papier, trait | « we didn't know » souligné |
| 7 | Le produit, pas le contenu | 34 s | trait de feutre : « content » barré | trait, boucle sur papier, une carte | « younger and younger », coupe |
| 8 | Le premier verdict | 26 s | caméra seule, « LOST » en rouge | pastilles, une carte | le « wow » de l'hôte |
| 9 | Les enfants d'abord | 25 s | mot d'affiche KIDS derrière la tête | mot d'affiche, carte sur papier, pastilles | « the same psychology » souligné |
| 10 | Pub contre Meta, sur Meta | 27 s | l'hôte en plein cadre, sa question | mot d'affiche, une carte, pastilles | « the most addictive » seule |

Deux clips voisins n'ouvrent jamais de la même façon, et les fins alternent.

## Contrôle des accroches

J'ai passé les dix premières phrases dans l'outil de notation d'accroches de la skill `ig-reel` (`hookscore.py`, note sur 100, calculée sur le texte seul). L'outil prévient lui-même qu'il repère bien une mauvaise accroche, mais qu'il départage mal deux accroches correctes : c'est une alerte, pas un juge.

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

- **Clip 6** : accroche changée (l'ancienne, « so i got her on the platform early », notait 24,6 et ne se comprenait pas sans contexte).
- **Clip 7** : une variante note 62,2, « you get that addictive behavior before the age of 15 ». Je ne l'ai pas retenue en ouverture : elle mettrait en première seconde une affirmation scientifique que je n'ai pas vérifiée. Si tu la confirmes, elle peut ouvrir le clip à froid.
- **Clips 2 et 3** : notes basses parce que l'outil cherche des chiffres ; ce sont des accroches de curiosité. Je les garde.
- Les accroches sont des mots dits : on ne peut que choisir une autre phrase de l'interview.

## Comment lire un plan

- **Découpage** : les plages de la source à garder, dans l'ordre du montage, et ce qu'on retire. Temps de l'alignement forcé (`source/words_aligned.json`).
- **Séquences** : temps monté approché à 0,3 s près. Les mots en gras de la colonne « Graphisme » sont les éléments du système (mot d'affiche, pastille, carte, papier, trait, point).
- **À vérifier** : les faits, et ce qui demande ton oreille, puisque je n'entends pas le son.

## Ordre de travail conseillé

1. Construire les six éléments du système une seule fois, sur le clip 1.
2. Ta note sur le clip 1.
3. Trois par trois : 2, 3, 4 ; puis 5, 6, 7 ; puis 8, 9, 10. Le clip 10 est le plus faible sur le message : à écarter si tu préfères neuf clips sûrs.
4. Avant toute publication : réponses des organisateurs sur l'IA et sur la promotion payante (`packaging/PACKAGING_CHAINE.md`, §9).

## Ce qui existe déjà et n'est pas ce style

Avant ta consigne, j'avais monté le clip 1 dans une autre direction (interface de téléphone, turquoise) : `finals/u01_master.mp4`. Il ne suit ni ce système ni ces plans. Je le laisse en place, sans y toucher.
