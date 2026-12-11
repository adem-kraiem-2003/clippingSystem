# Rapport : refonte créative v7 (phases 1 à 4)

12 nov. 2026. Règle appliquée : **aucune modification du code, des pipelines, des vidéos ni des fichiers existants**. Tout le travail est en Markdown, dans le dossier neuf `smj-shorts/plans_v7_redesign/`. Rien n'a été rendu. J'attends ton accord avant la phase 5 (prototype).

## 1. Fichiers analysés

| Groupe | Fichiers |
|---|---|
| Brief et emballage | `BRIEF_SMJ.md`, `DIRECTION_CREATIVE.md`, `packaging/PACKAGING_CHAINE.md` |
| Direction et fiches v6 | `plans/00_INDEX.md`, `DIRECTION_ARTISTIQUE.md`, `SCENES_PAPIER.md`, `EMOJIS_NOTO.md`, `SPEC_CONSTRUCTION.md`, `IMAGES.md`, `01_users.md` à `10_pub_contre_meta.md` |
| Rapports de production | `PROTOTYPE_S01.md`, `PROTOTYPE_S02_S03_S04.md`, `review/s01` à `s04_decoupage.md` |
| Rendus | planches denses et couvertures des clips 1 à 4 (`review/`, `finals/`) |
| Bibliothèque de motion | `motion-library/README.md`, `CATALOGUE_REFERENCES.md` (R01 à R37), `STYLE_REF1` à `5`, `STYLE_MIXTE.md` |
| Skills | `choisir-motion`, `clipping-playbook`, famille `hyperframes-*` (descriptions) |

Je n'ai pas revu les vidéos de référence image par image : je me suis servi de leurs fiches et planches existantes.

## 2. Fichiers Markdown créés

Aucun fichier existant n'a été modifié.

| Fichier | Contenu |
|---|---|
| `plans_v7_redesign/00_AUDIT.md` | ce qui est bon, les sept causes de l'effet générique, la tension « tout fait » contre « dessiné », état des clips |
| `plans_v7_redesign/01_REFERENCES_PROMPT_MOTION.md` | 20 nouvelles références (R38 à R57) avec analyse, classement et application ; liste négative |
| `plans_v7_redesign/02_DIRECTION_VISUELLE.md` | direction « Le point rouge » : 3 voix typographiques, 3 niveaux de scène, 12 gestes chiffrés (M1 à M12), règles d'attention, son, variété entre clips, 4 tests |
| `plans_v7_redesign/03_NOTATION.md` | grille pondérée : actuel contre visé, pour les dix clips, avec explications |
| `plans_v7_redesign/fiches/01_users.md` à `10_pub_contre_meta.md` | les dix fiches réécrites : direction éditoriale, accroche, scènes avec temps et sources, spécifications motion, rétention |
| `plans_v7_redesign/RAPPORT.md` | ce rapport |

## 3. Améliorations apportées

1. **Une idée visuelle pour toute la campagne.** Le point rouge devient la pastille de notification : un seul objet qui relie les scènes de chaque clip et boucle de la fin au début. C'est lié au sujet, ce n'est le logo de personne.
2. **Fin de l'illustration.** Les 48 émojis prévus sont retirés. Le mouvement vient de trois matériaux : la lettre, le filet, le point.
3. **Le sens décide de la forme.** JOY dont le O est le like, qui se vide en LACK ; DELAY qui s'étire ; KIDS qui grandit en ADULTS ; une règle sans curseur pour le cadran qui manque ; une barre qui se scinde pour les dommages punitifs ; une récompense qui tombe au hasard.
4. **Le visage d'abord.** Visage à l'écran 85 % du temps au moins (55 % en v6) ; une planche claire par clip au plus ; une « fenêtre » quand un schéma a besoin de place.
5. **Spécifications de production.** Chaque geste a sa position, sa taille, sa durée, sa courbe, son ordre de couche et son instant par rapport au mot (12 gestes communs, plus les réglages propres à chaque scène).
6. **Rétention.** Chaque fiche nomme ses creux, ses plans propres et ses révélations ; chaque clip pose une question visuelle dans les 3 premières secondes et ne la ferme qu'à la fin.
7. **Variété.** Le rôle du point change d'un clip à l'autre ; deux clips voisins n'ouvrent jamais pareil.
8. **Son.** Un son de signature (le tic du point), des silences voulus.

Ce qui reste du travail existant : découpages, sous-titres, mot derrière la tête, caméra, palette, règle du rouge unique, voix de Michael remontée.

## 4. Références et animations étudiées

- **Prompt Motion** (https://prompt-motion.com) : liste complète des 250 entrées lue ; **24 vidéos** regardées en 12 images avec leur prompt, dans les catégories kinetic type, diagrams, charts, shapes, photos, phone, product UI, characters, music, particles ; **4 skills** lues (cinetic, taste-skill, session-story, product-film), aucune installée.
- **Retenues pour la direction** : R38 orange dot motion system, R39 speech built as architecture, R40 blue editorial showreel, R41 Swiss-style showreel, R42 paper-style launch film, R43 token bucket explainer ; en complément R45, R47, R51.
- **Contre-exemples** : R54 explainer générique, R55 montage de talking-head à effets, R56 showreel volontairement raté.
- **Bibliothèque existante, gardée** : Ref 1 (mot derrière la tête), R05 (contraste d'échelle par coupe), R08 (bandeau persistant), R11, R22 (règles de mouvement HyperFrames), R33 à R37.
- **Les 16 animations et le système de zoom** : non modifiés ; les fiches s'appuient sur la caméra existante (`punch`, `poussee`, `humour`, paliers).
- **Limite** : ces vidéos sont générées par IA ; on en reprend des principes, aucune image, et le brief interdit le contenu généré.

## 5. Recommandations pour la suite

**Ce qui demande du code (non fait, à ta décision).** Aucun geste v7 n'existe dans le moteur. Pour le prototype, il faudrait :

| Ajout | Sert à | Taille |
|---|---|---|
| point rouge animé (M1 à M4) avec trajets et fantômes | tous les clips | M |
| filet et règle graduée (M5, M8) | 1, 4, 6, 7, 8 | S |
| deuxième voix en Georgia italique (M6) | 3, 5, 6 | S |
| mots-objets (M7) : lettre remplacée par le point ou l'anneau, interlettrage animé, roulement, réécriture | 2, 6, 9, 10 | M |
| fenêtre M11 (recadrage du haut de l'image) | 1, 3, 7, 8 | M |
| mécanisme M9 et barre qui se scinde | 7, 8 | M |
| retirer les émojis et les feuilles des clips 1 à 4 | 1 à 4 | S |

Tout se ferait dans le module de page des clips (`tools/signal_smj.py`), sans toucher à la caméra, au montage, aux 16 animations ni au pipeline de rendu.

**Ordre proposé.**
1. **Ton accord sur la direction** (`02_DIRECTION_VISUELLE.md`) et sur le retrait des émojis.
2. **Prototype sur le clip 2, « Le bouton like »** : il a la plus grande marge (6,3 → 8,8 visé), il est court (26,7 s), il est déjà monté, et il teste le cœur de la direction (un seul objet qui arrive, devient une lettre, se vide, revient). Il demande de lever ta règle « aucun code » pour lui seul.
3. Comparaison avant / après, planches côte à côte, ta note.
4. Puis clips 3 et 4 (corrections), clip 1, et seulement ensuite 5 à 9 ; le 10 en dernier ou écarté.

**Toujours en attente, indépendamment de la refonte** : les logos des micros (SHURE, MEDIA POUCH), les réponses des organisateurs (contenu « AI-generated », promotion payante), les points à écouter des clips 2 à 4.
