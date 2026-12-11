# Spécification de construction (le pont vers le code)

11 nov. 2026. **Rien de ce document n'est encore codé** : il décrit ce que le moteur sait faire aujourd'hui (version 6 du clip 1), ce qu'il faudra ajouter pour les clips 2 à 10, et comment contrôler. Les cartes brouillons de chaque plan s'écrivent dans ce vocabulaire.

## 1. Ce qui existe (version 6)

| Fichier | Rôle |
|---|---|
| `tools/signal_smj.py` | étape `page` : mots d'affiche, pastilles, cartouche, feuilles (mot qui bascule, liste), animations Noto, sous-titres blancs ou à l'encre, sons |
| `tools/lottie_rl.py`, `assets/ouvert/` | lecteur lottie-web (MIT), fichiers Noto, registre, ligne d'attribution |
| `tools/style_rl.py`, `edit_rl.py`, `compose_rl.py`, `framing_rl.py`, `matte_rl.py` | base : montage serré, cadrage, détourage des mots d'affiche |
| `tools/render_smj.sh <carte> [base|matte|page|snap t1,t2]` | `base` refait tout (≈ 5 + 5 + 4 min) ; `matte` refait le détourage et la suite ; `page` ne refait que la page, le rendu (≈ 3,5 min) et les contrôles ; `snap` ne fait que des images fixes (≈ 20 s) |
| `tools/check_pacing_rl.py` | contrôle de rythme |

## 2. Clés de la carte qui existent déjà

**Haut de carte** : `clip`, `sujet`, `mixte`, `titre`, `accent`, `transition`, `source: [début, fin]`, `ouverture: [début, fin]` (ouverture à froid : cette plage passe d'abord), `queue` (image tenue, en secondes), `corriger: {temps_source: mot}` (un mot corrigé ; `''` le retire de l'affichage), `hote: [[début, fin]]` (plages où l'hôte parle), `retirer: [[début, fin, raison]]`, `cartouche: {texte, sous, apres, duree}`, `lignes`.

**Ligne** (`phrase` = mots dits, dans l'ordre, tels que l'alignement les donne) :
- `camera` : `punch`, `poussee`, `humour`, `aucune` ; `intensite` 1 à 3 ; `cadre` : `solo_cu` (serré), `solo_ms` (moyen).
- `fx: {type: derriere, mot, style: affiche}` + `affiche: {mot, couleur: blanc|rouge, premier, depuis, jusqua}` : mot d'affiche derrière la tête (demande un détourage de la plage).
- `pastilles: [{mot, texte}]`, `etendre` (lignes suivantes couvertes).
- `carte: {etiquette, etiquette_apres, valeur, bascule, etendre, fin: {mot, n}, tenir, animations: [...]}` : **feuille « mot qui bascule »**.
- `liste: {etendre, etiquette: {mot, texte}, elements: [{mot, texte, anim}], fin: {mot, n}}` : **feuille « liste »** (le point rouge suit la ligne en cours).
- `animations: [{nom, mot, n, avant, jusqua, x, y, taille, boucle, etiquette}]` : animations Noto. Dans `carte.animations`, une suite au centre de la feuille (chacune s'arrête quand la suivante commence) ; dans une ligne, sur l'image, en haut à droite.
- `texte: [cap:..., gros:...]` : coupes de lignes des sous-titres ; `cles: [mot]` : mot en rouge ; `sans_texte` ; `y`.

Contrôles faits à la construction : chaque mot affiché par un élément (affiche, pastille, feuille, étiquette) doit être dit dans la ligne et les `etendre` lignes suivantes ; les sous-titres reprennent les mots dits, dans l'ordre.

## 3. Ce qu'il faut ajouter pour le lot

Chaque ajout réutilise le volet, la police, le point et le lecteur Noto de la version 6 ; **aucun n'introduit de dessin d'illustration**. Les cartes brouillons des plans emploient ces clés.

| # | Ajout | Clips | Détail |
|---|---|---|---|
| A1 | **Feuille d'ouverture** `premiere: true` | 3, 7 | visible dès la première image, sans volet d'entrée ; sa sortie reste le volet de 300 ms ; les sous-titres de la première phrase sont supprimés (`sans_texte`) puisque la page est la phrase |
| A2 | **Feuille « page »** `page` | 3, 5, 7 | `page: {premiere, centre, point, etiquette: {mot, texte}, lignes: [{texte, mot, n, rouge, boite}], animations: [...], fin: {mot, n}, sortie}` : lignes de texte composées plein écran, alignées à gauche (ou centrées), chacune à son mot (240 ms, 50 ms d'écart) ; `rouge: true` colore la ligne, `rouge: <mot>` un mot ; un seul rouge à la fois, qui passe d'une ligne à la suivante ; taille = la plus grande qui fait tenir toutes les lignes entre 330 et 1 130 px |
| A3 | **Mot qui change en N étapes** `carte.etapes` | 8 | `etapes: [{texte, mot, n, couleur, etiquette: {texte, mot}}]` : chaque étape a son mot déclencheur, sa couleur et sa propre étiquette ; fondu flou de 200 ms au même endroit ; `valeur`/`bascule` restent pour deux étapes sans étiquette propre |
| A4 | **Liste avec animations en suite** `liste.animations` | 7 | une suite d'animations dans la colonne de droite, indépendante des lignes, avec `y` (centre vertical) ; peut coexister avec `elements[].anim` |
| A5 | **Lignes de liste enrichies** | 4, 10 | `elements[].n` (n-ième occurrence du mot déclencheur : « more » 1, 2, 3 ; « change » 2), `elements[].boite: pointille`, `elements[].rouge` |
| A6 | **Mot d'affiche qui change** `affiche.puis` | 9 | `affiche: {mot: KIDS, puis: {mot: ADULTS, depuis: adults}}` : fondu flou de 3 px, même place, mot plus grand |
| A7 | **Hôte différent** | 4, 10 | `hote: [[début, fin, "michael"]]` : choix de la caméra de l'hôte par plage (caméra 0 = Danny, 1 = Michael, 2 = AJ dans `review/shots.json`) ; cadrage et détourage par caméra |
| A8 | **Pastilles enrichies, petites étiquettes** | 4, 8, 9, 10 | `pastilles[].petite: {mot, texte}` (étiquette grise sous la pastille : « settled ») ; `pastilles[].rouge: true` ; `pastilles[].pointille: true` (contour en traits : le cadran qui manque, clip 4) ; `pastilles[].reste: true` (la pastille reste jusqu'à la fin) ; `carte.petites: [{mot, texte}]` (« EIGHT », « TEN » à côté du mot géant, sans le déplacer) |
| A9 | **Souligné rouge typographique** (facultatif) | aucun pour l'instant | un trait de 10 px, 350 ms, sous un mot déjà affiché ; permis seulement comme typographie ; à construire seulement si ta note le demande |
| A10 | **Feuille finale sans fermeture** `sortie: aucune` | 5 | la feuille reste jusqu'au dernier instant du clip, image tenue comprise |

**Sens de `cartouche.apres`** : instant minimal (temps monté) à partir duquel le cartouche peut apparaître, au début du premier plan d'AJ suivant. Il ne doit jamais tomber pendant une feuille (le cartouche est au-dessus d'elle) : chaque plan donne la valeur qui convient (clip 2 : 7,5 ; 3 : 3,0 ; 4 : 3,0 ; 5 : 1,1 ; 6 : 3,4 ; 7 : 4,1 ; 8 : 2,5 ; 9 : 2,1 ; 10 : 14,3).

**Camera** : seuls `punch`, `poussee`, `humour`, `aucune` existent ; pas de recul ni de mouvement plus lent que `poussee` (le plan 5 n'en demande pas).

## 4. Ordre des travaux

1. **Ta relecture des plans** (ces fichiers) et ta décision sur les logos des micros.
2. Télécharger les 17 animations du lot dans `assets/ouvert/noto/`, régénérer le registre (`python -X utf8 tools/registre_ouvert.py`), contrôler chaque fichier.
3. Construire A1, A2 et A5 (le trio 2, 3, 4 en a besoin : le clip 2 n'a besoin d'aucun ajout), les essayer sur le clip 2, puis sur les clips 3 et 4.
4. Trois clips à la fois, comme pour la version 6 : **2, 3, 4 → 5, 6, 7 → 8, 9, 10**. Pour chacun : carte, `bash tools/render_smj.sh <carte> snap t1,t2,…` (images fixes d'abord), rendu `page`, contrôles, planches denses, envoi, ta note.
5. Le clip 10 à la fin ; à écarter si tu préfères neuf clips sûrs.
6. Avant toute publication : réponses des organisateurs (IA, promotion payante, logos), ligne d'attribution CC BY dans chaque description.

## 5. Contrôles à lancer après chaque rendu

| Contrôle | Comment | Attendu |
|---|---|---|
| Export | `ffmpeg -v error -i master -f null -` ; `blackdetect`, `freezedetect`, `ebur128` | aucune erreur, aucune image noire ou figée, −14,5 LUFS, crête réelle sous −2 dB |
| Rythme | `check_pacing_rl.py` (affiché par le script de rendu) | `dans_la_cible: true` |
| Couches | lister `id`, `data-start`, `data-duration` de chaque couche de sous-titres, d'animation et de feuille | aucune durée sous 50 ms, aucun chevauchement de plus de 60 ms entre blocs |
| Mots affichés | contrôle de la carte (automatique) ; pour les feuilles, comparer les lignes de sous-titres aux mots dits | aucun écart |
| Visage | part du temps sans feuille | 55 % au moins |
| Rouge | un seul élément dessiné en rouge à l'écran à tout instant | oui |
| Animations | planche dense à 1 image par seconde, et images fixes aux moments forts | chaque animation sur son mot, pas sur le visage |
| Attribution | `clips/<id>/attribution.txt` présent | oui |

## 6. Pièges déjà rencontrés (à ne pas refaire)

- Une couche de durée nulle reste affichée jusqu'à la fin : le module refuse toute couche de moins de 50 ms.
- `var()` dans une image clé CSS casse l'animation : écrire la courbe en toutes lettres.
- Glisser une feuille avec `translateY` fait passer son contenu dans la zone des sous-titres : le volet `clip-path` ne bouge rien.
- Ne pas lancer l'étape `page` (ni `snap`) pendant qu'un rendu tourne : la page est relue pendant la capture.
- Un mot d'affiche derrière la tête demande une plage de détourage : ajouter une affiche ajoute environ 5 minutes (`matte`), alors qu'une feuille ou une animation n'en ajoute pas.
- Les commandes très longues sont tronquées : écrire les gros scripts avec l'outil d'écriture.

## 7. Ce qu'on ne touche pas

Les cadrages et le zoom (`camera_lhm`, `framing_rl`), les modules de la campagne Raw Law, les fichiers déjà livrés (`finals/`, `preview/` : on garde chaque version sous un nom daté), les compétences globales. Toute modification d'outil est faite sur les copies de `smj-shorts/tools/`, avec une copie `.vN_avant_...` du fichier d'origine.
