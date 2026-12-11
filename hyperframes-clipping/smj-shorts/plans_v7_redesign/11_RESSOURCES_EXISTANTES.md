# Ce que notre technologie offre déjà, geste par geste

12 nov. 2026. Markdown seulement. Répond à la question 6 du document (« comment le reproduire ou l'adapter avec notre technologie existante ») et à ta règle permanente : **chercher une animation existante et la jouer telle quelle, plutôt que l'improviser** (`open_source_animations_first`). Avant d'écrire du code pour le prototype, je regarde ce qui existe.

## A. Ce qui est déjà dans le moteur (réutilisé sans le modifier)

| Pièce | Où | Rôle dans la v7 |
|---|---|---|
| Montage, cadrage, caméra (`punch`, `poussee`, `humour`, paliers) | `montage_rl.py`, `style_rl.py` (étape `base`) | inchangés : le prototype réutilise la base déjà calculée |
| Détourage de la personne | `matte_rl.py` (u2net), `clips/<id>/assets/video/person_*.webm` | mot derrière la tête (M12) |
| Mot derrière la tête, calque derrière / devant | `fx_rl.py` (`X.layer`, `X.person`, `Z_BEHIND`), `poster_layer` dans `signal_smj.py` | M12 |
| Sous-titres a14s_v1 | `edit_rl.py`, `signal_smj.caption_layers` | inchangés |
| Cartouche de nom | `signal_smj.place_tags` | inchangé |
| Sons : planificateur, master, contrôle de rythme | `sfx_lhm.plan_v2`, `master.py`, `check_pacing_rl.py` | inchangés |
| Styles de mot selon le sens (`brut`, `espace`, `gros`) | `variete_rl.py` | M7, Ref 3 |
| Lecteur Lottie (animations toutes faites) | `lottie_rl.py`, `assets/js/lottie_svg.min.js` | v6 seulement (émojis Noto) ; **retiré en v7** |
| Rendu HyperFrames 0.8.141, instantanés rapides | `hyperframes snapshot`, `render_smj.sh` | vérification image par image |

**Moteur de mouvement actuel :** animations **CSS par calque** (`data-start` propre à chaque calque, donc rejouables à l'image près). Aucune page n'a jamais utilisé GSAP : la doc de HyperFrames le charge depuis un CDN (`cdn.jsdelivr.net/npm/gsap@3`) et il n'est **pas copié en local**. Pour le prototype : **CSS seulement**, aucune dépendance ajoutée, aucun accès réseau pendant le rendu.

## B. La bibliothèque de recettes HyperFrames (open source, déjà installée)

`~/.claude/skills/hyperframes-animation/` contient **48 recettes atomiques**, **22 gabarits de scène** et un catalogue de transitions. Ce sont les « animations existantes » que ta règle demande d'utiliser. Elles sont écrites pour GSAP ; je **reprends leurs valeurs et leurs règles** et je les traduis en CSS (même résultat, même contrat « rejouable »).

| Geste v7 | Recette ou gabarit existant | Ce que je reprends | Ce que j'adapte |
|---|---|---|---|
| **M1** le point arrive | `spring-pop-entrance` | départ explicite (`fromTo`), sortie forte et longue, **pas de dépassement** | échelle de départ 0,6 et non 0 (R70) ; 220 ms |
| **M2** trajet avec fantômes | `motion-blur-streak` (écho qui se rabat sur la tête), `nudge-curve` (lent-rapide-lent), `cursor-drag` (fantôme en lockstep) | écho de 3 copies qui se rabat à l'arrivée ; courbe lent-rapide-lent | seulement pendant 420 à 520 ms ; opacités 40 / 25 / 12 % |
| **M3** plein → anneau → C | `stat-bars-and-fills` (anneau SVG mesuré), `svg-path-draw` (départ à midi) | anneau SVG, longueur calculée à partir du rayon (jamais devinée) | l'ouverture du C = deux valeurs de `stroke-dasharray` qui s'ouvrent |
| **M5** filet | `svg-path-draw`, `css-marker-patterns` (balayage `scaleX`, origine à gauche) | tracé par échelle horizontale, origine à gauche, 3 px | aucun arrondi ; `transform` seulement (la largeur n'est jamais animée) |
| **M6** deux voix | catalogue `animate-text` : **`mask-reveal-up`** (affirmation), **`soft-blur-in`** (rapportée) ; `waterfall-entry` | les noms et le principe d'un masque par ligne ; marge de 0,2 em pour ne pas couper les jambages | valeurs de durée et de courbe : les nôtres (260 ms / 300 ms) |
| **M7** mot-objet : roulement, remplacement | `vertical-spring-ticker`, gabarit **`fixed-anchor-cycle`** (un mot fixe, un autre qui change), `discrete-text-sequence`, `scale-swap-transition` | « UN seul mécanisme de remplacement et UNE seule cadence » ; l'ancre ne bouge jamais ; la zone qui change ne touche pas l'ancre | le rebond du ticker retiré (D8) ; clips 9 et 10 |
| **M8** règle et curseur | `chart-scrub-readout` (tête de lecture sur une courbe), `control-target-sync` | un seul pilote pour la position et la lecture | positions calculées à l'avance |
| **M9** mécanisme, barre qui se scinde | `stat-bars-and-fills` (barres `scaleX`), `anchored-layout-expand`, `card-morph-anchor` | échelle au lieu de largeur ; la poussée sur le voisin dans le même mouvement | clips 7 et 8 |
| **M10** bascule claire | `theme-crossfade-morph`, `card-morph-anchor` | deux couches empilées, fondu d'opacité | clip 3 (inverse) |
| **M11** fenêtre | `anchored-layout-expand`, `coordinate-target-zoom` | recadrage par masque et translation, jamais par hauteur | clips 1 à 3, 7, 8 |
| Surlignage du clip 3 | `css-marker-patterns` mode *highlight* | balayage `scaleX` 0 → 1, `power2.out`, 0,5 s, débord de 6 px | 280 ms ; rouge de la chaîne, pas jaune |
| Cadre de suivi (Ref 1) | `ai-tracking-box` | — | **non retenu** (aspect détection par IA) |
| Marqueur dessiné | `css-marker-patterns` modes cercle, gribouillis | — | **non retenu** : nos traits dessinés ont déjà été jugés pauvres |

**Règles communes à toutes les recettes** (`rules-index.md`) que la v7 doit respecter, et que j'ajoute à `07_BIBLE_DES_GESTES.md` :
1. aucune **transition CSS** (`transition:`) sur un élément animé : elle ne se rejoue pas à l'image près ;
2. **jamais** d'animation de `width`, `height`, `top`, `left` : échelle, translation ou masque ;
3. un groupe qui arrive dure au plus **0,5 s** au total (nombre d'éléments × décalage) ;
4. les positions sont **calculées à l'avance**, pas mesurées pendant l'animation ;
5. aucune valeur aléatoire : tout est une fonction du temps.

## C. Ce que la bibliothèque m'a obligé à corriger dans mon propre travail

| Dans ma direction v7 | La bibliothèque dit | Correction |
|---|---|---|
| M1 : « le seul objet qui a droit à un dépassement » (0,6 → 1,08 → 1) | « Smooth beats bouncy. Le rebond est le premier motif de rejet des vidéos faites par agent » | **D8 : plus de dépassement** |
| M2 : trois fantômes sur tout le trajet | l'écho sert aux entrées rapides et se rabat sur la tête à l'arrivée | fantômes limités au milieu du trajet, rabattus à l'arrivée |
| « Une barre qui se scinde » : largeur animée | largeur interdite | deux barres déjà coupées, qui s'écartent par translation |
| Texte du bandeau : aucune règle de masque | marge de 0,2 em en haut et en bas d'un masque de texte | ajoutée |

## D. Ce qui n'existe pas tout fait

| Besoin | Constat | Décision |
|---|---|---|
| Point qui devient la lettre O, puis un C ouvert | aucune recette ne le fait ; c'est la combinaison anneau SVG + lettres calées | **à écrire**, en composant `stat-bars-and-fills`, `svg-path-draw` et `mask-reveal-up` |
| Barre qui se scinde en deux parties dont une rouge (clip 8) | pas de recette | à écrire à partir de `stat-bars-and-fills` |
| Rangée d'anneaux où le point tombe au hasard (clip 7) | proche de `stat-bars-and-fills` et de `particle-burst` (trajectoire balistique déterministe) | à écrire, trajectoire de `particle-burst` |
| Rangée de cadrans avec aiguille (clip 4, D12) | recette la plus proche : `svg-icon-enrichment` (aiguille qui tourne autour d'un centre explicite) | à écrire, **en `setAttribute('transform','rotate(…)')`** comme la recette l'exige |

Rien n'est inventé sans l'avoir cherché : pour chacun, la recette la plus proche est nommée.

## E. Open source hors HyperFrames

| Source | Licence | Statut |
|---|---|---|
| Émojis animés Noto (Google) | CC BY 4.0, attribution obligatoire | en service en v6 ; **retirés de la v7** (c'est la « récurrence générique » que tu as notée) ; restent dans la bibliothèque |
| lottie-web (lecteur) | MIT | en service ; inutile en v7 |
| `animate-text` (Pixel Point, 24 effets nommés) | aucune licence déclarée en amont | **je n'emploie que les noms comme vocabulaire** ; je n'ai rien copié, la bibliothèque HyperFrames elle-même ne les embarque pas |
| openmotion.design | générateur par IA | **inutilisable** (contenu généré interdit par le brief) |
| GSAP | gratuit, via CDN | non utilisé ; pas de dépendance réseau |
| LottieFiles, Rive, Lordicon | non recherchés pour cette passe | v7 n'a aucun besoin d'illustration ; si un clip en demande une, je cherche d'abord (politique) |

## F. Son

Bibliothèque des campagnes précédentes, autorisée sauf le « faah » : `lhm2_tick_a_0/1/2`, `lhm2_tick_b_0`, `lhm2_tick_select_0/1` (tics), `lhm2_sub_hit_0` (coup sourd), `lhm2_end_tink` (note de fin), `lhm2_wipe_simple_0` (glissement). **Le tic de signature de la v7 sera un seul de ces fichiers, toujours le même**, plus une version abaissée d'une tierce pour le tic grave. Le planificateur de sons choisit aujourd'hui une variante parmi plusieurs : je vérifierai dans le code comment imposer un fichier unique.

## G. Décision pour le prototype

1. Mouvement : **CSS par calque**, valeurs tirées des recettes ci-dessus.
2. Aucune dépendance, aucun fichier téléchargé, aucune copie d'animation de tiers.
3. Les pièces à écrire (§D) le sont dans des **copies** des outils : `tools/signal_smj_v7.py`, `tools/render_smj_v7.sh`, `cartes/s02_v7.yaml`. Les originaux ne sont pas touchés.
4. Sortie dans un **nouveau fichier** : `finals/s02_v7_prototype.mp4`.
