# Traitement : scènes « Signal » (Social Media Justice)

11 nov. 2026. Document exigé par la skill lemo-opuscar avant tout dessin (DIRECTOR.md §4). Il complète `plans/SCENES_PAPIER.md`, qui donne les mots d'entrée et de sortie de chaque scène. **Rien n'est encore dessiné.**

## Brief

- Style de base : Swiss Motion Graphics, variante « Signal » (papier `#F4F1EA`, encre `#0B0D0E`, gris `#C9C5BC` et `#8A9099`, signal `#FF3B30`, police Bahnschrift seule).
- Onze scènes muettes, vertical **1080 × 1920, 30 images/s**, à la durée exacte de leur plage dans le clip. Pas de voix, pas de musique, pas de sous-titres : le montage du clip les ajoute.
- Langue des étiquettes : anglais, uniquement des mots dits dans le clip.
- Pas de storyboard demandé : une image de style de la scène P6, puis tout le reste.
- Zones des plateformes : rien d'utile au-dessus de 170 px, sous 1 500 px ni à droite de 930 px ; la bande 1 150-1 500 px reste libre pour les sous-titres.

## Trois structures possibles pour l'ensemble

1. **Onze scènes indépendantes**, chacune sa grille. Simple, mais elles ne se ressembleraient pas : on perd la chaîne.
2. **Un seul « programme »** : une grille de 6 colonnes et un point rouge communs, chaque scène étant une « page » du même système, comme les planches d'une identité visuelle suisse. Les scènes se ressemblent par construction.
3. **Une bibliothèque de neuf composants** (cœur, page, pile, cadran, grille de points, frise, boucle, carte, affiche) assemblés au besoin. Plus souple, mais plus long et plus de risques de dérive.

**Choix : la 2.** La fiche du style est faite pour ça : « l'image entière obéit à un système, donc l'élément qui n'obéit pas devient un personnage ». Ce personnage est le point rouge.

## Logline et arc

*Un système rigoureux de papier et d'encre dont un seul point rouge, qui échappe à la grille, porte le sens de chaque scène.*
Installation de la grille, le point arrive et agit, la scène se vide en laissant le point pour la coupe.

## Ce qu'on retient et ce qu'on laisse de la bibliothèque

- **Retenir** : grille, deux courbes seulement (accroche précise `cubic-bezier(.7,0,.2,1)` et linéaire), entrées par volet ou découpe (jamais de fondu), suppression par trait de couteau, point hors grille qui bouge en linéaire.
- **Laisser** : la musique en grille, la voix, la police à télécharger, le format 1920 × 1080 à 24 i/s, les décors de démonstration.

## Scènes, en plans

Pour toutes : plan fixe, vue de face, sauf mention. La caméra de la fiche (déplacements sur le temps fort, par volet d'une page ou d'une colonne) n'est utilisée que là où le clip a besoin d'un mouvement, indiqué ci-dessous.

| Scène | Durée | Cadre | Mouvement | Pourquoi |
|---|---|---|---|---|
| P1 cœur | 5 s | cœur seul, centré, 70 % de la largeur | aucun ; le trait pousse sur sa longueur en 0,6 s | l'objet est simple : on laisse l'état changer |
| P2 affiche | 2,9 s + 0,8 s | texte aligné à gauche sur la grille | lignes qui sortent d'un cache, 50 ms d'écart | la phrase est le contenu |
| P3 pile de pages | 4,5 s | pile au tiers central | la première page glisse de 180 px à droite sur « took » | un seul geste |
| P4 page de rapport | 6 s | page pleine largeur | traits rouges tracés en linéaire | la preuve se lit, on ne la montre pas autrement |
| P5 cadran vide | 2,8 s | cercle de 80 % de la largeur | aucun ; graduations qui apparaissent par groupe de cinq | ce qui manque doit rester immobile |
| P6 cadrans | 6 s | trois cadrans, puis le quatrième à droite | **volet horizontal** d'une colonne à chaque cadran | une liste de trois qui devient une liste de quatre |
| P7 points | 4 s | grille de 9 × 13 points | vagues depuis le centre, ordonnées par distance | « tout leur groupe d'amis » est une quantité |
| P8 carte finale | 1 s | une phrase centrée | aucun | la fin est posée |
| P9 frise | 5 s | ligne horizontale à mi-hauteur | le point glisse en linéaire, à deux reprises | retarder est un déplacement dans le temps |
| P10 boucle | 5,8 s | boucle centrée, trois étiquettes | le point fait le tour à vitesse constante | un cycle se montre en tournant |
| P11 carte | 6 s | carte centrée, deux cases dessous | la carte se retourne en 600 ms sur « tiktok » | une chose qui devient une autre |

## Séquence de travail (la skill)

1. Installer les paquets (en attente, voir plus bas).
2. **Image de style de P6**, rendue avec le vrai code de dessin, jugée par toi.
3. Les dix autres scènes, un seul projet, `node core/render/still.mjs` pour vérifier chaque scène, puis `video.mjs` à 30 i/s.
4. Contrôle de lecture des textes (`readcheck.mjs`) : chaque étiquette reste assez longtemps pour se lire.
5. Livraison : onze fichiers muets dans `smj-shorts/scenes-signal/out/`, calés ensuite mot à mot dans chaque clip.

## État

- **Fait** : la bibliothèque est clonée dans `C:\Users\Gigabyte\lemo-opuscar` (71 Mo, dépôt public de l'auteur, avec la skill que tu avais installée).
- **Bloqué** : `setup.sh deps` (paquets Node, navigateur sans fenêtre, environnement Python) a été **refusé par le système de permissions** comme exécution de code externe. Un premier essai avait aussi échoué à cause d'un chemin Windows : il faut lancer la commande avec `LEMO_OPUSCAR_HOME` indiqué.
- **Non vérifié** : la bibliothèque appelle `.venv/bin/python` (chemin Unix) ; sous Windows l'environnement Python s'installe dans `.venv/Scripts`. Il faudra peut-être adapter une ligne ou passer par WSL.
