# Audit du style actuel (Style 1) : campagne Social Media Justice

12 nov. 2026. Phase 1 de la mission « Style 2 Premium Storytelling ». Lecture seule : aucun fichier de production, aucune vidéo, aucun code n'a été modifié.

## 1. Ce qui a été regardé

| Matière | Détail | Comment |
|---|---|---|
| Clip publié | `finals/s01_master.mp4` (« Users », v6, ≈ 1,3 K vues en moins de 24 h) | planche de 16 images |
| Clips produits | v6 des clips 2 à 4, v7 des clips 2 à 10, prototypes v8 des clips 7 et 8 | planches et comparaisons déjà faites (`review/v7_*`) |
| Campagne John Morgan (Raw Law) | `rawlaw-shorts/finals/a14s_master.mp4` (noté 8 à 8,5/10), `f12_master.mp4` | planches de 16 images |
| Source | `Anthony Johnson Interview.mp4` (48 min 34 s) | une image toutes les 3 min : trois angles seulement |
| Référence vidéo | `Video by eightsenses.media.mp4` (Ref 5) | planche |
| Documents | `BRIEF_SMJ.md`, `DIRECTION_CREATIVE.md`, `plans/01` à `10`, `plans_v7_redesign/` (audits, rapports v1 à v5, catalogue R38-R76, références humaines R66-R72, proposition v8), `rawlaw-shorts/PLAYBOOK_RAWLAW.md`, `motion-library/` (catalogue R01-R37, fiches Ref 1 à 5, `STYLE_MIXTE.md`) | lecture |
| Outils | moteur `signal_smj_v7.py` + `style_rl.py` (copié de Raw Law), kits `v7_kit.py`, `v8_fx.py`, skills `choisir-motion`, `clipping-playbook`, `hyperframes-animation` (23 plans types, 13 familles de transitions), `media-use` | lecture du code et des index |
| Bibliothèque des 16 animations | `clipping-system/config/motions.yaml`, 13 gabarits `src/clipper/motions/*.html`, fonctions HyperFrames de `juvon-shorts/tools/pro.py` (dont B-roll vidéo, détourage posé, fond derrière la personne) | maquettes rendues regardées (`previews/motion_mockups/sheet_1.jpg`, `sheet_2.jpg`) ; **jamais utilisées dans SMJ** |

## 2. Ce qu'est le Style 1

Le Style 1, tel qu'il a été publié (clip 1, v6), c'est :
- AJ en plan serré ou moyen, zoom à paliers, coupes sur les pauses, quelques plans de l'hôte quand il réagit ;
- des sous-titres en minuscules grasses, un mot d'emphase rouge ;
- des titres-étiquettes rouges dans le bandeau (« · USERS », « · ADDICTION ») ;
- des **feuilles crème plein cadre** de typographie (« EVERYTHING WAS FREE », « THEN PAY », la liste ALGORITHMIC FEEDS / AUTOPLAY / PULL TO REFRESH) avec des **émojis animés Noto** (cadeau, cerveau, yeux, télévision, machine à sous) ;
- un son discret par événement, un master à −14 LUFS.

Les versions v7 et v8 ont retiré les émojis et les feuilles, et gardé le visage tout le temps à l'écran. Elles ont mis à la place un objet unique (le point rouge) et, en v8, un effet par mot-clé dans le bandeau.

## 3. Mesures

| Version | Clips | Graphisme absent du bandeau | Un effet tous les | Visage à l'écran | Images réelles d'appui |
|---|---|---|---|---|---|
| v6 (publiée pour le clip 1) | 1 à 4 | faible (feuilles fréquentes) | ~1,5 s | 64 à 81 % | **aucune** |
| v7 « point rouge » | 2 à 10 | **31 à 76 %** (clips 3 à 9) | 1,2 à 3,1 s | 91 à 100 % | **aucune** |
| v8 « un effet par mot » | 7, 8 | < 10 % | 0,3 à 0,5 s | 100 % (hors fenêtre) | **aucune** |
| Raw Law a14s (référence) | 1 | faible | ~1 s | ~70 % | images, silhouette, texture, écran partagé |

## 4. Évaluation (ma lecture ; ta note fait foi)

| Critère | v6 publiée | v7 | v8 | a14s (John Morgan) | Pourquoi |
|---|---|---|---|---|---|
| Qualité éditoriale | 8 | 8 | 8 | 7 | les moments sont bien choisis et coupés ; le montage mot à mot est propre |
| Storytelling | 6 | 6 | 6 | 7 | une idée par clip, mais aucune progression visuelle : le dernier plan ne répond pas au premier, rien ne se révèle |
| Pertinence des images | 5 | 4 | 5 | 7 | les émojis illustrent un mot, pas une situation ; ensuite il n'y a plus d'image du tout |
| Motion design | 5 | 4 | 6 | 7 | des primitives (filets, points, mots) bien réglées, mais pauvres en matière ; aucune profondeur |
| Variété des transitions | 4 | 3 | 4 | 6 | `transition: coupe` partout en v7 ; aucune des 13 familles disponibles n'est utilisée |
| Rythme | 8 | 7 | 7 | 8 | coupes et paliers de zoom très bons ; la v8 risque la surcharge |
| Lisibilité | 8 | 8 | 7 | 7 | sous-titres solides ; la v8 empile bandeau et sous-titres |
| Cohérence visuelle | 7 | 8 | 7 | 6 | palette tenue ; v6 mélange émojis et typographie suisse |
| Potentiel de rétention | 7 | 5 | 6 | 8 | le clip 1 a tenu grâce au hook et aux feuilles qui changent l'écran |
| **Moyenne** | **6,4** | **5,9** | **6,2** | **7,0** | cohérent avec tes notes (6 à 7) |

## 5. Pourquoi les sept problèmes apparaissent (causes, pas symptômes)

| Problème | Cause réelle dans notre méthode |
|---|---|
| Motion graphics trop basiques | Tout est dessiné en code à partir de trois primitives (filet, point, mot). Je me suis fixé un budget de 3 éléments par clip en v7 et j'ai refusé les animations toutes faites après le verdict « ça sent l'IA ». Résultat : des schémas justes mais sans matière (pas de texture, de profondeur, d'objet reconnaissable). |
| Références rarement exploitées | Le catalogue compte 76 références, mais chacune est classée « adopter / réserve / éviter » sans être reliée à une **séquence précise** d'un clip. Les cartes de montage ne citent aucune référence. La règle « construire seulement si un clip le demande » n'a jamais été déclenchée, faute de fiche qui le demande. La bibliothèque des 16 animations (téléphone, cartes d'interface, compteur à barres, trait de feutre, B-roll, fond derrière la personne) existe et marche, mais SMJ a tout redessiné à partir de zéro, en plus pauvre. |
| Pas d'images illustratives | Le brief interdit le contenu généré par IA. Le plan d'images (`plans/IMAGES.md`) a donc été abandonné, et rien ne l'a remplacé : pas d'archives, pas de B-roll réel, pas d'interfaces reconstituées. Le moteur SMJ n'a pas de calque vidéo B-roll (seulement l'image fixe `fx.image`). Le brief **autorise** pourtant les images d'appui (« films, YouTube, etc. ») tant qu'elles ne montrent aucun logo. |
| Transitions sans variété ni motivation | Toutes les cartes v7 portent `transition: coupe`. Le moteur sait faire poussée, balayage, iris, flash, et la skill en décrit 13 familles, mais aucune règle ne relie une transition à un changement de sens. |
| Impression de contenu généré | Ce qui l'a provoquée : des émojis autocollants, un même gabarit répété (feuille crème + liste + émoji), des mises en page centrées et symétriques, des courbes d'animation uniformes. La v8 y ajoute un risque : un effet sur chaque mot, même quand le mot ne le demande pas. |
| Les visuels ne renforcent pas le sens | Les effets sont choisis par mot-clé (« quantité → compteur »), pas par moment du récit. Résultat : le point rouge est une métaphore abstraite qu'on ne comprend pas sans explication, et LOST apparaissait avant d'être dit (corrigé en v8). |
| Trop dépendant du visage et des sous-titres | C'est une règle que j'ai poussée moi-même (« visage 100 % du temps » célébré en v7). Les graphismes vivent dans un bandeau au-dessus de la tête, donc l'image n'est jamais remplacée par autre chose que le visage. |

**Diagnostic central** : le Style 1 montre *qui parle* et *ce qu'il dit*. Il ne montre jamais *ce dont il parle*. Le Style 2 doit faire entrer le monde réel dans le clip (documents, interfaces, lieux, personnes concernées, chiffres) sans perdre la voix et le visage qui portent la confiance.

## 6. Ce qu'il faut garder du Style 1 (le socle des deux styles)

1. **Le montage mot à mot** : pauses coupées, phrases complètes, `retirer` au mot près, ouverture à froid (`ouverture`). C'est ce qui donne le rythme que tu aimes.
2. **Le zoom à paliers et la caméra** (`camera`, `intensite`, `cadre`) : tu les juges parfaits ; on n'y touche pas.
3. **Les sous-titres** en minuscules grasses, masqués quand un graphisme porte déjà les mots ; texte affiché = mots dits.
4. **Une seule couleur forte à l'écran** (rouge signal), sur fond noir studio et lumière turquoise.
5. **Le second monde crème** : c'est lui qui a fait changer l'écran dans le clip 1 publié. On garde l'idée, sans les émojis.
6. **Les plans de réaction de l'hôte** quand ils sont vrais (« Wow »).
7. **Les contrôles** : rythme, sonie, images noires ou figées, Whisper contre l'audio final, comparaison avant / après.
8. **Les règles du brief** : aucun logo, rien de généré par IA, pas de moquerie, pas de drame, pas d'automutilation, #SocialMediaJustice, chiffres exacts.

## 7. Ce que la source permet (et ne permet pas)

- Trois angles seulement : AJ assis (plan moyen jusqu'aux genoux), l'hôte au chapeau seul, un **plan large à trois** (deux hôtes et AJ). Le plan large est le seul B-roll « interne » : il sert de respiration, ou de plan d'établissement pour une révélation.
- Lumière constante (noir, filet turquoise) : n'importe quel insert clair (papier crème, archive) crée un contraste fort. C'est un atout pour marquer les changements de monde.
- AJ bouge beaucoup les mains : on peut motiver une poussée ou un balayage par son geste (direction de la main → direction de la transition).
