# Plan de construction du prototype : clip 2, « Le bouton like » (v7.1)

12 nov. 2026. Dernier document avant le code. Il fixe ce qui sera construit, avec quelles valeurs, dans quels fichiers, et comment on vérifie. Il remplace, pour le prototype seulement, les valeurs de `05_STORYBOARD_PROTOTYPE_S02.md` (gardé tel quel) par celles de la **direction v7.1** (D8 à D14, `10_AUDIT_REFERENCES_FOURNIES.md`).

## 1. Périmètre

- **Un seul clip** : le clip 2. Montage, voix, sous-titres, caméra : **identiques** au clip publié en v6 (mêmes extraits, mêmes coupes, mêmes mots).
- Ce qui change : les graphismes du bandeau et les sons d'effets.
- Sortie : **un nouveau fichier**, `finals/s02_v7_prototype.mp4`. Rien d'autre n'est rendu.
- Ensuite : comparaison selon `06_PROTOCOLE_COMPARAISON.md`, **et on s'arrête** : aucun autre clip avant ta note.

## 2. Fichiers

| Inchangés (jamais ouverts en écriture) | Nouveaux |
|---|---|
| `finals/s02_master.mp4` et toutes ses versions | `cartes/s02_v7.yaml` (copie de `s02.yaml`, modifiée) |
| `cartes/s02.yaml`, `clips/s02/` | `clips/s02v7/` (dossier neuf, recalculé par l'étape `base` de la chaîne existante) |
| `tools/signal_smj.py`, `style_rl.py`, `montage_rl.py`, `render_smj.sh`, tout le reste de `tools/` | `tools/signal_smj_v7.py` (copie de `signal_smj.py` + module du point), `tools/render_smj_v7.sh` (copie) |
| caméra, zoom, 16 animations, pipeline de rendu | `finals/s02_v7_prototype.mp4`, `preview/s02v7.mp4`, `review/v7_s02/` (images de contrôle) |

L'étape `base` (montage, caméra, détourage de la personne) est **exécutée telle quelle** sur la nouvelle carte : il faut le détourage pour le mot BROKEN derrière la tête (le clip 2 en v6 n'en avait pas).

## 3. La construction, moment par moment

Les instants sont **calés sur les mots** (alignement de la carte) ; ceux ci-dessous sont les valeurs attendues. Courbes : `sortie` = `cubic-bezier(.23,1,.32,1)` ; `trajet` = `cubic-bezier(.77,0,.175,1)`.

| # | Mot | ≈ t (s) | Objet | Geste | Valeurs |
|---|---|---|---|---|---|
| 1 | **like** | 1,38 | point | M1 | disque rouge 28 px en (880, 290) ; **échelle 0,6 → 1 en 220 ms, sortie, sans dépassement (D8)** ; opacité 0 → 1 en 120 ms ; part 40 ms avant le mot ; **tic** |
| 2 | we (meant) | 2,44 | point | M2 | (880, 290) → (540, ancre), diamètre 28 → 138 px, 420 ms, trajet, arc bas de 12 % de la distance ; 3 fantômes optionnels (40 / 25 / 12 %) |
| 3 | **joy** | 3,34 | J, Y | M6 | masque qui se lève 260 ms, J puis Y 50 ms plus tard, blanc cassé ; le disque est le O ; **tic** |
| 4 | **lack** | 6,28 | point, J, Y | M3 | (a) remplissage → transparent et contour rouge → gris, 200 ms ; (b) **80 ms plus tard**, le C s'ouvre : secteur de 70° côté droit, 240 ms, trajet (D1) ; J et Y s'effacent 140 ms ; **tic grave** |
| 5 | (lack) | 6,48 | L, A, K | M6 | rouge (le seul rouge), masque 260 ms ; LACK lisible 0,5 s |
| 6 | of likes | 7,00 | L, A, K | **M7 `espace` (D9, Ref 3)** | l'anneau reste fixe ; L part de 52 px à gauche, A de 26 px, K de 26 px à droite ; 520 ms, sortie |
| 7 | feel | 8,00 | L, A, K, anneau | sortie | lettres 140 ms ; le C se referme 240 ms |
| 8 | stronger | 8,28 | anneau | M2 | (540, ancre) → (880, 290), 138 → 28 px, 520 ms, trajet ; atterrit sur « stronger » ; silence |
| 9 | **down** | 11,62 | anneau | M2 vertical | (880, 290) → (880, 410), 420 ms ; arrive sur « down » ; **tic** |
| 10 | up | 13,56 | anneau | M2 vertical | (880, 410) → (880, 170), 420 ms ; **aucun son** (il monte, vide) |
| 11 | and | 14,36 | anneau | sortie | opacité 140 ms ; plan propre |
| 12 | **clickbait** | 20,90 | point | M1 | disque rouge plein en (880, 290), même place que la première fois (D11) ; **tic** |
| 13 | **broken** | 24,96 / 25,02 | BROKEN, point | M12 + M3 | BROKEN derrière la tête, blanc cassé, **sans point** ; le point se vide en anneau gris (200 ms) et reste ; **coup sourd**, puis note de fin |

**Ce que la v7.1 change par rapport au storyboard 05**, et pourquoi :

| Changement | Raison |
|---|---|
| M1 sans dépassement | recette HyperFrames `spring-pop-entrance` : « le rebond est le premier motif de rejet » (D8) |
| Disque de **138 px** au lieu de 118 | un O de 150 px de capitale entouré de lettres doit avoir la hauteur des lettres ; 118 px donnait une puce |
| L'**ancre** du O et du C reste au centre (540) pour JOY et LACK | l'ancre ne bouge jamais (gabarit `fixed-anchor-cycle`) ; LACK se décale donc un peu vers la gauche, on l'accepte |
| LACK s'écarte | Ref 3 : un mot dont la forme dit le sens (D9) |
| **Le point revient à « clickbait »** et se vide à « broken », au lieu d'un anneau qui arrive du haut | continuité d'un seul objet (D11, R58, Ref 5) ; supprime l'événement « il arrive du haut » ; comble le trou de 10,6 s |
| Plus de mot rouge « like » dans les sous-titres (`cles` retiré de la ligne 1) | un seul rouge à la fois : le point **est** l'accent sur « like » |
| Cartouche de nom décalé à 8,4 s (si un plan d'AJ le permet, sinon 7,6 s) | éviter trois choses à lire pendant LACK |

**Le rouge à tout instant.** 1,38 → 2,86 : le point. 2,86 → 6,28 : le disque O. 6,28 → 8,00 : LACK (le C est gris). 8,00 → 14,36 : aucun rouge (anneau gris). 17,7 et 18,9 : « negative » dans les sous-titres, seul rouge. 20,90 → 24,96 : le point. À partir de 25,16 : « broken part » dans les sous-titres, seul rouge. **Jamais deux rouges ensemble**, sauf les 200 ms où le point se vide.

**Tempo.** 13 moments dans le bandeau ; plus long intervalle sans graphisme dans le bandeau : environ 6,5 s (14,36 → 20,86), avec trois mots en gros ou en rouge dans les sous-titres et trois coupes de plan dans l'intervalle. Le contrôle de rythme existant s'applique inchangé.

## 4. Choix techniques

**Moteur de mouvement : CSS par calque** (`11_RESSOURCES_EXISTANTES.md` §G). Le point est **un seul élément SVG**, dessiné à sa plus grande taille (138 px, contour 12 %, soit 16,6 px), et mis à l'échelle : à 28 px, le contour vaut automatiquement 3,4 px (D2).
- Deux animations par élément : la pose (`transform` : translation et échelle, `opacity`) et l'état (`fill-opacity`, `stroke`, `stroke-dasharray`, `stroke-dashoffset` du cercle). Les images clés sont **calculées en Python** à chaque image dans un mouvement, avec la vraie courbe de Bézier, et interpolées linéairement : la courbe est exacte, pas approchée par le navigateur.
- L'ouverture du C : un seul trait dont la longueur visible passe de 360° à 290°, le secteur vide centré sur 3 heures ; **aucun `pathLength`** (piège connu) : la longueur est calculée à partir du rayon.
- Aucune `transition` CSS, aucune animation de `width`, `height`, `top` ou `left` (règles de `rules-index.md`), aucune valeur aléatoire.

**Lettres.** Bahnschrift gras condensé, 210 px, calées sur la ligne de base avec la même calibration que le mot d'affiche existant (interligne 0,82 ; capitales de 0,70 em). Largeurs mesurées avec PIL dans la même police. Marge de 0,2 em dans le masque.

**Place du bandeau.** La ligne de base de JOY et de LACK est **calculée à partir du sommet des cheveux** mesuré sur la silhouette détourée pendant 3,0 → 8,5 s, avec 12 px de marge, et la taille des lettres diminue si la place manque : **jamais de lettre devant la tête**.

**Mot BROKEN.** Fonction du mot d'affiche existant (`poster_layer`), copiée sans le point rouge qui l'accompagne en v6.

**Sons.** Un seul tic de signature (copies de la même recette `tick_select`), un tic grave (recette `tick_b`), le coup sourd existant du mot d'affiche, la note de fin existante. Sept sons au plus, aucun pendant le plan propre.

**Pas d'émoji, pas de feuille, pas de Lottie** : la carte `s02_v7.yaml` ne garde ni `carte`, ni `animations`, ni `sons_animations`.

## 5. Vérifications, dans l'ordre

1. **Texte affiché = mot dit** (contrôle `check_texts` de la chaîne) : JOY, LACK, BROKEN.
2. **Images fixes avant tout rendu** (`hyperframes snapshot`, 3 s les 12) aux instants : 1,2 ; 2,7 ; 3,8 ; 6,2 ; 6,4 ; 6,9 ; 7,4 ; 8,1 ; 8,6 ; 12,2 ; 14,0 ; 21,5 ; 25,3 ; 26,5. On y regarde : le contour du C, l'épaisseur de l'anneau, la lisibilité de JOY et de LACK, aucune lettre sur la tête, un seul rouge.
3. **Calques** : liste de tous les calques avec leur durée ; aucun de moins de 50 ms (piège du calque de durée nulle).
4. **Rendu** complet, puis `master.py` (sonie, limiteur).
5. **Contrôles automatiques** de la chaîne : rythme, sonie (−14 LUFS ± 1), transcription du son final contre les sous-titres (Whisper, ≥ 0,98), durée (26,74 s ± 0,05).
6. **Images de contrôle** : les huit du storyboard, v6 et v7 côte à côte, à `review/v7_s02/`.

## 6. Critères

**Le prototype est montrable si** : les contrôles 1 à 5 passent ; aucun élément ne touche le visage ; JOY et LACK se lisent d'un coup d'œil sur image fixe ; le point et l'anneau ont la même épaisseur relative à toute taille.
**Je ne dirai pas qu'il atteint 8,5.** La note est la tienne (protocole §6).

## 7. Risques et replis

| Risque | Repli |
|---|---|
| Une animation SVG (contour, tirets) ne se rejoue pas à l'image près dans le rendu | le C devient deux éléments HTML (un anneau en `border` et un masque en rotation) ; ou l'ouverture est faite par un second anneau recouvrant |
| Les lettres n'ont pas la bonne ligne de base | calibration par image fixe, une constante |
| Pas de place au-dessus de la tête en plan serré | lettres plus petites (sans dépasser 150 px de capitale) ou décalées vers la droite ; sinon JOY et LACK en plan moyen seulement, **et je le dis** |
| Le tic planifié n'est pas toujours le même | recette copiée, nom unique par événement |
| Le détourage échoue sur le dernier plan | BROKEN en gros dans les sous-titres, et je le dis |
| La chaîne de base ne reproduit pas exactement le même montage | arrêt : je compare les durées et les blocs avant tout rendu |

## 8. Ce que je ne fais pas

Je ne touche ni au zoom, ni à la caméra, ni aux 16 animations, ni au pipeline, ni aux vidéos publiées ou finales existantes, ni aux fiches originales. Je n'installe rien, je ne télécharge rien, je ne publie rien.

## 9. Écarts constatés à la construction (12 nov., après le rendu)

Ce plan est resté tel qu'il a été écrit ; voici ce que la construction a changé. Détail et résultats : `RAPPORT_v4.md`.

| # | Plan | Réalité | Pourquoi |
|---|---|---|---|
| 1 | « La chaîne de base reproduit le même montage » | **non, au premier essai** : 21 blocs sur 26 différaient | retirer `carte` de la ligne 2 a supprimé le cadre moyen qu'elle imposait (`auto_frames`) ; `cadre: solo_ms` remis : 26 blocs identiques, mêmes mots, mêmes temps |
| 2 | Point en SVG, animé en CSS | point en **`div`** (disque, anneau en bordure, masque conique `--g`) | le moteur de rejeu de HyperFrames **ne rejoue pas les éléments SVG** : le point était décalé de l'instant de départ du calque (constaté sur image fixe, isolé par un test, cause lue dans le code du moteur) |
| 3 | Point de 28 px (D8 et M1) | **40 px (D15)** | 28 px = 1,8 mm sur un téléphone : une poussière, pas une pastille de notification |
| 4 | Maison du point en (880, 290) | **(972, 330) (D16)** | à 880 px, l'anneau final tombait sur le N de BROKEN ; en (972, 330) il se pose juste après le mot, sur sa ligne de base |
| 5 | Ancre du O et du C en (540, 326) | **(540, 286)**, ligne de base 360 | le sommet des cheveux est entre 366 et 450 px selon le plan (mesuré sur les images de base) : les lettres restent à 25 px au moins au-dessus |
| 6 | Instants de la fiche (alignement Whisper) | instants de **l'alignement de la carte** | « feel » est à 8,31 s dans la carte, 8,08 s selon Whisper : LACK reste donc jusqu'à 8,23 s |
| 7 | Cartouche de nom à 8,4 s | **8,05 s** | il doit tenir entièrement dans un plan d'AJ ; le plan se termine à 10,26 s |
| 8 | Au moins 2 plans propres de 2,5 s | **1** (14,37 → 20,79 s) | le point reste visible de 20,79 à 25,02 s (D11) ; à signaler dans ta lecture |
| 9 | Fantômes derrière le point (facultatifs) | **non faits** | la recette `motion-blur-streak` les destine aux entrées rapides ; effet de traînée = risque de gabarit |
