# Plan : sortir de l'effet « IA slop » sans perdre l'énergie

## Contexte

Tu notes les 15 derniers clips **8/10** : « jolis, mais ça sent l'IA ». D'après tes réponses, deux causes :

- **La formule répétée.** Les 15 clips suivent le même gabarit, et on devine la suite : ouverture sur un mot chromé derrière la tête avec l'étiquette jaune, carte de verre avec courbe, panneau strié avec chemin de nœuds, puces en verre, puis un mot or ou chromé en chute, avec le même balayage diagonal à chaque scène.
- **Le texte générique.** Les mots géants chromés, le serif italique doré répété plusieurs fois par clip et l'étiquette jaune donnent un look de modèle tout fait, pas propre à Raw Law.

Tes choix :
- garder l'énergie (même rythme, même règle du son), mais donner à chaque clip un traitement différent ;
- garder les sous-titres de `a14s_v1`, et changer tout le reste du texte ;
- prototype sur 3 clips, ta note, puis extension aux 12 autres.

Ce qui ne bouge pas :
- les règles du brief (logo, nom de l'hôte, attribution) ;
- la règle « jamais ennuyeux » ;
- la règle des 4 s sans son ;
- les animations open source Noto quand elles existent.

## 1. Une grammaire de traitements, au lieu d'un gabarit

Six familles, construites à partir de ce qui existe déjà. Chaque clip reçoit **une famille dominante et une secondaire**, notées dans sa carte (`famille: [C, E]`).

| Famille | Ce qu'on voit | Base existante |
|---|---|---|
| A. Papier éditorial | Monde crème, silhouette, dessin ou émoji Noto | `fx_rl.py` (papier), `noto_rl.py` |
| B. Données en verre | Carte, courbe, puces, chiffres | `hybrid_rl.py` (`glass_card`, `chips`) |
| C. Typo plein écran | La phrase prend tout le cadre, mot par mot, sur aplat de couleur, sans personne | nouveau, sur `fx_rl.stack` |
| D. Collage presse | Gros titre en lettres découpées façon coupure de journal, papier déchiré, tampon | nouveau |
| E. Documentaire brut | Zooms punch, coupes sèches, une image figée annotée au feutre (cercle ou souligné qui se trace sur John) | caméra existante + nouveau feutre |
| F. Réaction | Écran partagé appuyé sur l'hôte, sa réaction en grand | cadres `split` / `host` existants |

**Règles anti-formule**, vérifiées par un contrôle automatique (voir Vérification) :
- **Ouvertures :** deux clips voisins dans l'ordre de publication n'ouvrent jamais pareil. Il existe cinq types d'ouverture : mot géant, image figée annotée, phrase plein écran, question de l'hôte, scène dessinée d'abord.
- **Mot géant chromé :** au plus 1 clip sur 3, et une fois par clip au maximum.
- **Serif italique doré :** au plus 2 lignes par clip ; l'emphase passe sinon par la graisse, la taille ou la couleur d'accent du clip.
- **Étiquette jaune :** supprimée, ou remplacée par un titre propre à la famille, comme un gros titre de collage ou un bandeau documentaire.
- **Transitions :** le balayage diagonal ne sert plus partout. Chaque famille a la sienne : coupe sèche sur le temps, flash, poussée, iris ou balayage.
- **Couleur d'accent par clip :** une couleur tirée d'une petite palette (or, rouge, cyan, vert, crème) au lieu de l'or partout.

## 2. Nouveaux traitements de texte (remplacent le chrome systématique)

Les variantes du mot géant derrière la tête, dans un nouveau module `tools/variete_rl.py` :
- **Contour :** lettres en contour seul.
- **Aplat de couleur :** capitales condensées sur un bloc de couleur.
- **Feutre manuscrit :** tracé révélé par masque.
- **Lettres découpées :** chaque lettre dans un papier différent, pour la famille D.
- **Tampon :** mot posé d'un coup, avec une légère rotation.
- **Compteur :** pour les chiffres dits.

Le choix se fait dans la carte (`fx: {type: derriere, style: contour|aplat|feutre|decoupe|tampon|chrome}`). Les sous-titres de `a14s_v1` restent intacts.

## 3. Prototype sur 3 clips de tons différents

| Clip | Ton | Familles | Ouverture |
|---|---|---|---|
| `f04` paresseux et lion | humour | A + C | phrase plein écran « all they did was be born » |
| `f08` guichet drive-thru | analogie | E + B | image figée de John, cercle au feutre sur « circle » |
| `f12` assez malin | autodérision | D + F | gros titre découpé « I'M NOT A SMART PERSON », réaction « Bullshit » de l'hôte en grand |

Les anciennes versions sont gardées en `finals/<id>_v3_avant_variete.mp4`.

## Fichiers

- **Nouveaux :**
  - `tools/variete_rl.py` : variantes de mots géants, feutre, collage, typo plein écran, transitions par famille ;
  - `tools/check_variete_rl.py` : contrôle anti-formule sur le lot.
- **Modifiés :**
  - `tools/style_rl.py` : lecture de `famille`, `accent`, `titre` et `style` du mot géant ; choix de la transition par famille ; `topic_label` facultatif ;
  - `tools/hybrid_rl.py` : couleur d'accent en variable CSS au lieu de l'or codé en dur ;
  - cartes `cartes/f04.yaml`, `cartes/f08.yaml`, `cartes/f12.yaml`.
- **Rendu :** `bash tools/render_rows.sh <id>` si seules les lignes changent. Si un cadre imposé change (image figée, plan hôte), il faut un rendu complet `bash tools/render_style.sh <id>`.

## Vérification

1. `check_variete_rl.py` sur les 3 prototypes et sur le lot existant : il doit montrer que l'ancien lot échoue (même ouverture partout, chrome dans 15 clips sur 15) et que les prototypes passent.
2. `check_pacing_rl.py`, puis le contrôle final (`final_check.py`) : volume, silences, son de fin, nom de l'hôte, durée.
3. Planche dense toutes les 0,5 s de chaque prototype, comparée à la version précédente.
4. Envoi des 3 aperçus ; **ta note décide**, puis extension aux 12 autres en gardant la règle « deux clips voisins n'ouvrent jamais pareil ».
5. Mémoire : enregistrer la règle anti-formule dans `style_mixte_ref1_ref2.md` et dans `motion-library/STYLE_MIXTE.md`.
