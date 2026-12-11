# Scènes papier avec Lemo-Opuscar

11 nov. 2026. L'utilisateur a précisé que la skill à employer, si besoin, est **lemo-opuscar** : une bibliothèque de 66 styles de films **faits entièrement en code**, sans modèle d'image ni de vidéo (licence MIT, github.com/lemomo-ai/lemo-opuscar). C'est la bonne réponse à notre problème : nos scènes papier peuvent être dessinées en code avec le soin d'un vrai style, et **aucune image générée n'est nécessaire**.

`IMAGES.md` reste une solution de rechange ; avec ces scènes, on n'en a plus besoin.

## Le style retenu : Swiss Motion Graphics

J'ai lu sa fiche de style (`styles/swiss-motion/STYLE.md`). Il dit presque mot pour mot ce que demande notre direction artistique :

| Fiche Swiss Motion Graphics | Notre système |
|---|---|
| papier, encre, gris, et **une seule couleur de signal** | noir, blanc cassé, gris, rouge signal |
| « une seule chose porte la couleur de signal : elle devient le personnage » | le point rouge, signature de la chaîne |
| ni dégradé, ni ombre, ni particule, ni grain | pareil |
| rien ne rebondit ; deux courbes seulement | pareil |
| les mots sortent d'un cache, les lignes poussent sur leur longueur | entrées de nos scènes |
| une suppression est un trait de couteau qui traverse l'élément | notre trait qui barre un mot |
| bruitages d'imprimerie, secs et proches | notre palette de sons |

Styles voisins à garder en tête, sans les mélanger : **Sports Telestrator** (arrêt sur image et tracé, pour nos traits de feutre), **Archive Light Table** (documents sous une loupe, si le clip 3 demande plus de matière), **Pictogram Motion** (si un jour il faut montrer des personnes sans les dessiner).

## Notre variante : « Signal »

La bibliothèque permet de dériver un style à soi. Réglages de la variante :

- Format **1080 × 1920, 30 images par seconde** (le style d'origine est en 1920 × 1080 à 24).
- Papier `#F4F1EA`, encre `#0B0D0E`, gris `#C9C5BC` et `#8A9099`, signal `#FF3B30`.
- Une seule police : **Bahnschrift** (déjà sur la machine, la même que les mots forts des clips). La fiche demande une linéale libre à télécharger : on ne télécharge rien.
- Grille : 6 colonnes, marges de 80 px, pas de 24 px.
- **L'exception** : le point rouge. Il est le seul élément hors grille, le seul qui bouge autrement (mouvement linéaire, pas d'accroche), et il porte le sens de chaque scène.
- Ni musique ni voix dans les scènes : image seule. Le son vient du montage du clip.
- Les **sous-titres** restent ceux du clip, posés par le montage en encre noire. Chaque scène laisse libre la bande de 1 150 à 1 500 px. Les étiquettes qui font partie du dessin sont des mots dits.
- Zones des plateformes : rien d'utile au-dessus de 170 px ni en dessous de 1 500 px, ni à droite de 930 px.

## Règle de durée (corrige la direction artistique)

Une scène papier dure **6 s au plus d'affilée**, et elle change à l'écran au moins toutes les 2 s. J'avais écrit 4 s, mais plusieurs plans dépassaient : j'ai recalé les entrées et les sorties sur des mots, ci-dessous. Ce tableau fait foi sur les temps des plans.

## Les onze scènes

| Scène | Clip | Entre sur | Sort sur | Durée | Ce qu'on voit | Le point rouge |
|---|---|---|---|---|---|---|
| P1 | 2 | « we meant » | « the lack of likes » | 5 s | un cœur au trait qui pousse sur sa longueur ; il se remplit sur « joy », reste plein pendant la pause, se vide sur « lack » | le remplissage du cœur est rouge ; le point s'y fond, puis reste seul |
| P2 | 3 | première image | « in court » | 2,9 s | la phrase d'ouverture, ligne par ligne, alignée à gauche sur la grille | sert de point final à la phrase |
| P2 bis | 3 | « and i'm like » | « to them » | 0,8 s | la même affiche, reprise telle quelle | idem |
| P3 | 3 | « the woman left » | « research of facebook » | 4,5 s | une pile de pages ; la première glisse hors de la pile sur « took » | posé sur la page qui part |
| P4 | 3 | « their own research studies » | « young women » | 6 s | une page pleine largeur, texte suggéré par des barres grises ; les deux phrases dites apparaissent, chacune soulignée d'un trait rouge sur ses mots | les deux traits rouges ; pas de point |
| P5 | 4 | première image | « for your kids » | 2,8 s | un cadran gradué en pointillés, sans aiguille, étiqueté « healthy for your kids » | absent : c'est l'aiguille qui manque |
| P6 | 4 | « make more money » | « healthy for your kids » | 6 s | trois cadrans pleins, un par groupe de mots, puis le quatrième en pointillés | l'aiguille de chaque cadran plein ; le quatrième n'en a pas |
| P7 | 5 | « their whole friend groups » | « about it » | 4 s | une grille de points noirs qui s'allument par vagues, depuis le centre | un seul point rouge, au centre : l'enfant |
| P8 | 5 | fin de « your fault » | fin du clip | 1 s | « it's not your fault » en minuscules, centré | le point final de la phrase |
| P9 | 6 | « we try to delay » | « on the platform » | 5 s | une ligne horizontale avec des repères sans chiffres | étiqueté « platform », il glisse vers la droite sur « delay », puis sur « as long as possible » |
| P10 | 7 | « there's things called » | « likes and notifications » | 5,8 s | une boucle fléchée, trois étiquettes (« intermittent », « variable », « reward »), puis « likes » et « notifications » | il fait le tour de la boucle, à vitesse constante |
| P11 | 9 | « you've seen it » | « turned into tiktok » | 6 s | une carte « musically », deux petites cases « eight » et « ten », puis la carte se retourne sur « tiktok » | posé sur la carte ; il reste après le retournement |

Changements que ce tableau impose aux plans :
- **Clip 2** : « and he was like » reste sur AJ ; le papier n'entre que sur « we meant », et sort avant « actually made people feel stronger ».
- **Clip 3** : « and basically launched it to the world » repasse sur AJ (la scène des pages s'arrête à 4,5 s) ; la page de rapport n'entre que sur « their own research studies ».
- **Clip 4** : « and it was » reste sur AJ ; les cadrans entrent sur « make more money ».

## Comment les produire

- **Un seul projet**, pas onze films : les onze scènes partagent la grille, la police et le point. Dossier : `smj-shorts/scenes-signal/`.
- Sortie : onze fichiers vidéo muets, à la durée exacte de leur plage, calés ensuite mot à mot dans chaque clip.
- Avant de tout produire : **une image de style** de la scène P6 (les cadrans), pour que tu juges la matière.

## Ce qu'il faut pour commencer

- La bibliothèque n'est pas encore sur la machine. La skill doit **cloner le dépôt GitHub** dans `C:\Users\Gigabyte\lemo-opuscar`, puis installer ses outils (paquets Node, un navigateur sans fenêtre, un environnement Python). C'est un téléchargement, puis du code d'un tiers exécuté ici : **j'attends ton accord explicite**.
- La machine convient : Node 22, ffmpeg 9, Python 3.12 et 3.14 sont présents ; 72 Go libres sur C:.
- Deux réserves, dites par l'auteur lui-même : ses styles sont réglés pour Claude Opus 5.5 et peuvent rendre moins bien avec un autre modèle (cette session tourne sur Fable 5.2) ; un film demande 30 à 60 minutes et beaucoup de jetons.
- Le brief Reach : ces scènes sont du code, pas des images générées. La question aux organisateurs sur les graphismes faits en code reste posée.
