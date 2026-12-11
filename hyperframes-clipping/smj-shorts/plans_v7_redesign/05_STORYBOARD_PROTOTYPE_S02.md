# Storyboard image par image : prototype du clip 2, « Le bouton like »

Document de préparation, **rien n'est construit**. Il traduit `fiches/02_bouton_like.md` en images précises, pour que le prototype (phase 5) puisse être codé sans décision restante, **si tu lèves la règle « aucun code » pour ce clip**.

**Base :** le montage existant de `finals/s02_master.mp4` (26,74 s, 1080 × 1920, 30 images/s, 803 images) : découpage, caméra, sous-titres et voix ne changent pas. Seuls changent les graphismes du bandeau et les sons d'effets.
**Image n = temps × 30**, arrondi. Les temps des mots viennent de l'alignement utilisé pour la fiche ; la transcription Whisper du master (`review/verif_s02/s02_master_words.json`) donne des débuts de mot à moins de 50 ms près, sauf « joy » (3,34 s contre 3,41 s) : voir §5, point 3.
**Coordonnées :** pixels de l'image finale, origine en haut à gauche. Le bandeau est la zone au-dessus de la tête, y ≈ 150 à 430.

## 1. Les objets

| Objet | Description | Couche (bas → haut) |
|---|---|---|
| Image | plan d'AJ, caméra existante | 0 |
| BROKEN | mot derrière la tête (M12), Bahnschrift gras condensé, blanc cassé `#F2EEE6`, 285 px au plus, silhouette découpée devant | 1 (sous la silhouette) |
| Silhouette | découpe existante | 2 |
| Lettres | J, Y, L, A, K : Bahnschrift gras condensé 210 px, hauteur de capitale 150 px, base y = 400 | 3 |
| Point / anneau | un seul objet tout au long du clip ; plein rouge `#E5322D` ou anneau gris `#8A9099` | 4 (au-dessus des lettres) |
| Sous-titres, cartouche | existants | 5 |

**Épaisseur de l'anneau :** 12 % du diamètre (D2 de `04_REFERENCES_COMPLEMENT.md`) : 14 px à 118 px, 4 px à 28 px. Corrige l'écart entre M3 (5 px) et la fiche (14 px).
**Règle de forme (D1) :** le remplissage et l'ouverture ne changent jamais en même temps ; position et taille peuvent changer ensemble pendant un trajet.

## 2. Les images clés

Courbes : **sortie** `cubic-bezier(.23,1,.32,1)` ; **trajet** `cubic-bezier(.77,0,.175,1)`.

| Images | Temps (s) | Mot dit | Objet | Ce qui se passe | Courbe |
|---|---|---|---|---|---|
| 0–39 | 0,00–1,32 | i was talking to the guy that invented the | — | **rien dans le bandeau.** AJ serré, `punch` existant à l'image 2 | — |
| 40–44 | 1,33–1,48 | **like** (1,38) | point | M1 : apparaît à (880, 290), 28 px, échelle 0,6 → 1,08, opacité 0 → 1 sur les 3 premières images | sortie |
| 45–48 | 1,50–1,60 | button | point | échelle 1,08 → 1 | sortie |
| 49–73 | 1,63–2,43 | and he was like | point | **immobile.** Il est seul à l'écran ; c'est la question visuelle du clip | — |
| 74–89 | 2,45–2,95 | we meant | point | M2 : trajet en arc bas de (880, 290) à (540, 325), diamètre 28 → 118 px, plein rouge. Trois fantômes à 40, 25, 12 % d'opacité, décalés de 2 images | trajet |
| 90–101 | 2,97–3,37 | for this to be | point | immobile au centre ; le spectateur voit un disque rouge seul, sans comprendre encore | — |
| 102–110 | 3,40–3,67 | **joy** | J | M6 voix affirmation : monte de 150 px derrière un masque (bord du masque à y = 400), à gauche du disque | sortie |
| 104–112 | 3,47–3,73 | joy | Y | idem, à droite du disque, 2 images après J. **JOY se lit : le O est le like** | sortie |
| 113–187 | 3,77–6,23 | like happiness / he's like but we realized that the | JOY | **immobile 2,5 s.** Aucun battement, aucune pulsation. Coupe moyen → serré existante à 5,5 s : le bandeau ne bouge pas avec la coupe | — |
| 188–193 | 6,27–6,43 | **lack** (6,28) | point | M3, étape 1 : le remplissage rouge s'efface (200 ms) ; reste un anneau gris de 14 px | sortie |
| 188–192 | 6,27–6,40 | lack | J, Y | opacité 1 → 0 (140 ms) | sortie |
| 196–203 | 6,53–6,77 | of likes | anneau | M3, étape 2 (80 ms plus tard) : un secteur de 70° s'efface côté droit, de −35° à +35° : **C** | trajet |
| 194–202 | 6,47–6,73 | of | L | M6 à gauche du C, en **rouge** | sortie |
| 196–204 | 6,53–6,80 | of likes | A | M6, après L | sortie |
| 205–213 | 6,83–7,10 | likes | K | M6, à droite du C. **LACK se lit** à l'image 213 | sortie |
| 214–239 | 7,13–7,97 | actually made people | LACK | **tenu immobile 0,85 s** (voir §5, point 1) ; la coupe vers le plan serré à 7,07 passe dessous | — |
| 240–244 | 8,00–8,13 | feel | L, A, K | opacité 1 → 0 | sortie |
| 246–250 | 8,20–8,33 | feel | anneau | le C se referme (secteur qui revient) | trajet |
| 252–267 | 8,40–8,90 | stronger | anneau | M2 : retour à (880, 290), diamètre 118 → 28 px, épaisseur 14 → 4 px. Arrive sur « stronger » | trajet |
| 268–349 | 8,93–11,63 | than having the likes / so it was actually a tool to do like | anneau | **immobile**, gris, seul. Cartouche de nom décalé : 8,4 → 10,4 s (voir §5, point 2) | — |
| 350–363 | 11,67–12,10 | thumbs **down** | anneau | M2 vertical : (880, 290) → (880, 410), 420 ms. Arrive sur « down » (12,04) | trajet |
| 364–404 | 12,13–13,47 | it's really what it is for not having | anneau | immobile en bas | — |
| 405–418 | 13,50–13,93 | the thumbs | anneau | M2 vertical : (880, 410) → (880, 170), 420 ms. Arrive avant « up » (13,98) : **il monte, il reste vide** | trajet |
| 419–429 | 13,97–14,30 | up | anneau | immobile en haut, **aucun son** | — |
| 430–434 | 14,33–14,47 | and then | anneau | opacité 1 → 0 (140 ms). Début du plan propre | sortie |
| 435–751 | 14,50–25,03 | … the broken | — | **bandeau vide 10,5 s.** Seuls la caméra existante et les sous-titres (« CERTAINTY » en gros, « negative » rouge deux fois, coupe serrée à « clickbait » 20,9 s) | — |
| 752–760 | 25,07–25,33 | **broken** (25,02) | BROKEN | M12 : présent derrière la tête, opacité 0 → 1 en 3 images ; coup sourd | sortie |
| 762–777 | 25,40–25,90 | part | anneau | M2 depuis le haut du cadre (880, −30) vers (880, 290), 28 px, gris, 520 ms. **Il revient où le point est né** | trajet |
| 778–802 | 25,93–26,74 | (image tenue) | tout | immobile jusqu'à la dernière image : BROKEN derrière la tête, l'anneau vide au-dessus à droite | — |

## 3. Son

Un seul son de signature : le **tic** du point (M1), toujours le même fichier, 6 dB sous la voix au moins.

| Image | Temps | Son | Pourquoi |
|---|---|---|---|
| 40 | 1,33 | tic | le point arrive ; on l'apprend ici |
| 102 | 3,40 | tic | JOY se forme |
| 188 | 6,27 | tic grave (le même, une tierce plus bas) | le point se vide |
| 350 | 11,67 | tic | pouce bas |
| 405 | 13,50 | **rien** | le pouce monte sans récompense : le silence est le sens |
| 435–751 | 14,50–25,03 | **aucun son d'effet** | plan propre |
| 752 | 25,07 | coup sourd | BROKEN |
| 778 | 25,93 | note de fin | l'anneau est posé |

Six sons en 26,7 s (la v6 en avait neuf, tous différents).

## 4. Les huit images de contrôle

À extraire du prototype, à comparer aux mêmes instants de la v6 (`06_PROTOCOLE_COMPARAISON.md`).

| # | Image | Temps | On doit voir |
|---|---|---|---|
| 1 | 0 | 0,00 | un visage, rien d'autre |
| 2 | 60 | 2,00 | le point rouge seul, à droite au-dessus de la tête |
| 3 | 150 | 5,00 | JOY, le O rouge plein, le reste blanc cassé ; visage entier visible |
| 4 | 225 | 7,50 | LACK, L-A-K rouges, le C gris ouvert ; un seul rouge à l'écran (le mot), aucun rouge dans les sous-titres |
| 5 | 380 | 12,67 | l'anneau gris en bas, à droite de la tête, sans toucher les cheveux |
| 6 | 425 | 14,17 | l'anneau gris en haut, vide |
| 7 | 600 | 20,00 | plan propre : visage, sous-titres |
| 8 | 802 | 26,73 | BROKEN derrière la tête, anneau vide à (880, 290) : l'image répond à l'image 2 |

## 5. Écarts avec la fiche, réglés ici (à valider)

1. **LACK trop court dans la fiche.** Avec les temps de la fiche, LACK n'est entier que 0,2 s (6,87 → 7,05) : illisible. Le storyboard le tient jusqu'à 8,0 s, à travers la coupe de 7,07 s. Le bandeau est fixe à l'écran : la coupe passe dessous sans gêne.
2. **Cartouche de nom.** La fiche le place à 7,6–9,8 s, pendant LACK : trois éléments à lire (LACK, nom, sous-titres). Décalé à 8,4–10,4 s, quand l'anneau est seul. À vérifier : la v6 l'avait à 7,6 s, car c'est la première fois qu'on voit AJ moyen.
3. **« joy » à 3,34 ou 3,41 s.** Écart de 2 images entre deux alignements. Avant de coder, réécouter le mot ; le storyboard garde 3,40 s (image 102), le temps de la fiche.
4. **Épaisseur de l'anneau** : 12 % du diamètre (D2), au lieu de 5 px fixe.
5. **Vider puis ouvrir** : deux étapes séparées de 80 ms (D1), au lieu de simultanées.
6. **Signature finale** : le clip 2 finit sur l'anneau vide, pas sur le point rouge (exception écrite dans D5).

## 6. Ce qu'il faudrait coder (rappel, non fait)

Tout dans le module de page des clips, sans toucher caméra, montage, sous-titres, 16 animations ni rendu :
- un objet « point » unique avec ses états (plein, anneau, anneau ouvert), sa position, son diamètre, son épaisseur proportionnelle, ses fantômes ;
- des lettres posées autour de lui avec l'entrée M6 (masque) ;
- le retrait des émojis et feuilles de la carte actuelle du clip 2, **dans une copie de la carte** (`s02.yaml` reste tel quel) ;
- un rendu dans un nouveau fichier (`finals/s02_v7_prototype.mp4`), `s02_master.mp4` inchangé.
Taille estimée : M (une journée environ), surtout le point et ses états.
