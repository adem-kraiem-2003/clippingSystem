# Améliorations proposées pour sortir de l'« IA slop » (clips Cancún, version pro)

Constat sur les 4 montages pro : ils sont propres, mais ils ressemblent à une démonstration d'effets. Chaque clip enchaîne
7 à 9 styles différents, chaque graphisme a son whoosh, et plusieurs éléments sont des maquettes qui n'ont rien de réel.
C'est ce mélange qui donne l'impression d'un montage généré.

## 1. Moins de styles, une signature
- **Problème** : 9 styles en 28 s (001), aucun ne revient ; on ne retient pas le clip, on retient les effets.
- **Proposition** : une famille visuelle par clip (ou par page) et 2 ou 3 gestes qui reviennent : par exemple Kinetic
  Type + mosaïque + punch-in. Les 16 styles restent une bibliothèque, pas une liste à cocher.

## 2. Plus de fausses interfaces
- **Problème** : téléphone « 9:41 » avec des bulles, cartes « MY GUY / JUST HIT ME BACK », couverture de magazine,
  pastilles Orbit. Personne n'a envoyé ces messages : c'est du décor inventé.
- **Proposition** : montrer du réel (plans de la vidéo où il tient son téléphone ou son ordinateur, captures fournies par
  Juvon) ou ne rien montrer. Les logos seulement quand une marque est citée (YouTube, fait).

## 3. Des sous-titres qui soulignent un mot, pas tous
- **Problème** : chaque mot devient rouge quand il est dit, plus des boîtes rouges : l'accent ne veut plus rien dire.
- **Proposition** : sous-titres blancs, un seul mot-clé coloré par phrase.

## 4. Le titre du haut seulement pour l'accroche
- **Problème** : la même phrase reste affichée 30 s en haut ; elle double les sous-titres.
- **Proposition** : titre pendant les 2 ou 3 premières secondes, puis la place sert aux mots cinétiques ou reste noire.

## 5. Le son : moins mais mieux
- **Problème** : un whoosh pour chaque graphisme, toujours au même volume : on entend la recette.
- **Proposition** : 4 à 6 sons par clip, sur les vraies coupures et la chute ; silence ailleurs. Nouveaux whooshes
  Pixabay pour les transitions, un seul gros impact sur le mot fort.
- **Musique** : exporter sans musique et ajouter le son tendance dans TikTok ou Instagram au moment de publier (musique
  sous licence de la plateforme, volume bas). C'est ce que font les pages qui percent, et ça évite les droits.

## 6. Accroche : le visage et la meilleure phrase dès la première image
- **Problème** : 001 s'ouvrait sur un drone, puis un plafond.
- **Proposition** : « cold open » : commencer sur la phrase la plus forte (« everything you're seeing right now came from
  believing in myself »), puis dérouler. Fin qui boucle vers le début.

## 7. Transitions motivées
- **Problème** : Zoom-Through flou et glitch posés pour faire « effet ».
- **Proposition** : coupes franches sur le temps fort, J-cuts (le son arrive avant l'image), punch-in seulement sur
  l'accent. Une transition marquée (mosaïque) au maximum deux fois par clip.

## 8. Fini le clip-art
- **Problème** : Doodle en police Segoe Print, lettres de rançon Paper Cut, autocollant détouré : effets de banque d'images.
- **Proposition** : garder le détourage pour le texte derrière la tête (Couch Wall), qui est le plus réussi ; retirer le
  reste ou le réserver à un clip comique.

## 9. Une typographie et un étalonnage maison
- Arial Black / Arial est générique. Une police libre (OFL) plus marquée, par exemple Archivo Black ou Anton, donnerait
  une identité. Téléchargement à valider.
- Un étalonnage commun à tous les clips, y compris le B-roll (même contraste, même chaleur).

## 10. Le texte de publication écrit comme Juvon parle
- Légendes et titres sans formules génériques (« didn't know … was this locked in » est la formule de la campagne : à
  varier), avec ses mots à lui tirés du clip.

## Appliqué dans la version B du clip 001 (`tools/build_pro_001b.py`)
Points 1, 3, 4, 5, 6, 7 et 8 : ouverture sur la phrase forte, Kinetic Type comme seule signature (mots blancs et rouges
qui débordent du cadre, mot en arc, deux mosaïques), Couch Wall en rouge derrière la tête, sous-titres blancs avec un mot-clé,
six sons, plus de titre fixe ni de maquette.
