# Analyse des références : ce qu'on garde, pourquoi, et où

Phase 2. Source : catalogue `motion-library/CATALOGUE_REFERENCES.md` (R01-R37), fiches `STYLE_REF1` à `STYLE_REF5`, `smj-shorts/plans_v7_redesign/bibliotheque/CATALOGUE_REFERENCES_v2.md` (R38-R76), `08_REFERENCES_HUMAINES.md` (R66-R72), playbook Raw Law (campagne John Morgan), skill `hyperframes-animation` (plans types et transitions).

**Règle de lecture** : une référence n'entre dans un clip que si elle répond à une séquence précise. Chaque ligne ci-dessous dit donc **pour quel sens** on la sort, **où** dans nos clips, et ce qu'elle coûte (S = existe ou une demi-journée, M = un jour, L = plus).

## 1. Les techniques retenues pour le Style 2, classées par fonction

### A. Montrer ce dont on parle (le manque principal)

| Technique | Réf. | Pourquoi ça marche | Usage éditorial | Application SMJ | Coût |
|---|---|---|---|---|---|
| L'interface remplit le cadre à mesure qu'on en parle | **R67** *The Social Dilemma* (Mass FX) | le spectateur reconnaît son propre écran : c'est personnel sans être dramatique | parler d'une mécanique d'appli (like, notification, fil, lecture auto) | clip 2 (bouton like, fil de titres), clip 7, clip 10 (interface de pub) | M : kit téléphone générique |
| Montrer littéralement ce qui est dit | **R33** Ref 1 | la phrase et l'image se confirment : compréhension immédiate | chaque nom concret (document, tribunal, ville, carte d'employé) | clips 3 et 8 en entier | dépend de l'objet |
| Zoom de carte et étiquette de lieu | **R10** Vox (centres de données) | situer une histoire la rend vraie | un lieu dit à voix haute | clip 8 « in LA » | S : carte du domaine public + zoom CSS |
| Surligneur sur document, cadence « fait main » à 12 images/s | **R69** Vox | le surligneur dit « c'est écrit, c'est la preuve » ; la cadence saccadée signe le fait main | citer une source, un rapport, une étude | clip 3 (« their own research studies »), clip 8 (verdict) | S : kit document |
| Image d'archive en mouvement lent (poussée de 4 à 6 %) | R27 langage de caméra | une photo immobile meurt en 1 s ; une poussée la fait lire | une personne, un événement daté | clip 3 (2021, l'employée qui part) | S : calque image + images clés |
| Écran partagé ou incrustation : la personne et ce qu'elle décrit | **R05** Diary of a CEO, **R12** alternance personne / écran | on garde la voix et le visage tout en montrant la chose | une explication de plus de 3 s | clips 2 et 3 (AJ détouré sur le monde papier) | S : `matte_rl` + monde papier existant |

### B. Expliquer une mécanique

| Technique | Réf. | Pourquoi | Usage | Application SMJ | Coût |
|---|---|---|---|---|---|
| Un schéma qui fonctionne sous les yeux, trois fois avant qu'on le nomme | **R43**, R75 | on comprend un mécanisme en le voyant tourner, pas en lisant | boucle, récompense, algorithme | clip 2 (« it optimizes for that psychology »), clip 7 (déjà prototypé) | S |
| Un seul objet qui change d'état, jamais de coupe | **R58**, R71 Dynamic Island | la continuité garde l'attention sans la fatiguer | une transformation (joie → manque, haut → bas) | clip 2 (le cœur se vide, le pouce se retourne) | S |
| Balance, comparaison à deux plateaux | R05, R68 (rendre physique l'abstrait) | « plus fort que » devient un poids | une comparaison dite | clip 2 (« felt stronger than having the likes ») | S |
| Règle graduée, frise avec curseur | R41, R47 | dater ou mesurer sans image | âge, année, durée | clip 3 (2021), clip 7 (déjà prototypé) | existe |

### C. Prouver, juger, conclure

| Technique | Réf. | Pourquoi | Usage | Application SMJ | Coût |
|---|---|---|---|---|---|
| Tampon qui s'abat | Raw Law famille D, R37 (« NEW LIFE ») | ponctue une décision, un verdict | un mot de jugement dit (lost, settled, proof) | clip 8 (SETTLED), clip 3 (PROOF) | existe (`v8_fx.stamp`) |
| Barre de censure | prototype v8 | ce qu'on ne sait pas se montre caché | une information tenue secrète | clip 8 (« those aren't disclosed ») | existe (`redact`) |
| Une forme qui se décompose et se recompose | **R66** Saul Bass, *Anatomy of a Murder* | le film de procès par excellence : l'objet brisé dit le jugement | ouverture ou chute d'un clip de tribunal | clip 8 (ouverture : les deux noms pressés, puis LOST) | S |
| Image figée + repère au feutre | Raw Law famille E (f02, f08) | on arrête le temps sur la phrase qui compte : c'est l'œil de l'enquêteur | la phrase de preuve ou de contradiction | clip 3 (« we didn't know… on purpose ») | existe (`fige`) |
| Rappel de l'ouverture à la fin | Raw Law, R59 (fin en un mot) | la boucle donne une fin et invite à revoir | toute fin de clip Style 2 | clips 2, 3, 8 | S |

### D. Typographie

| Technique | Réf. | Usage | Application |
|---|---|---|---|
| La forme du mot suit son sens (dur, calme, précieux) | **R35** Ref 3 | 1 à 3 mots par clip, jamais plus | « LOST », « BROKEN », « NOTHING » |
| Deux voix : affirmation en capitales condensées, parole rapportée en serif italique | R40, R45, R53 | quand AJ cite quelqu'un (« we didn't know », « we want to punish ») | clips 3 et 8 |
| Mot derrière la tête | R33, R11, Raw Law famille G | **une fois par clip**, pour le titre du moment | clip 8 (LOST) |
| Texte tapé lettre à lettre | R36 Ref 4 | quand un document « s'écrit » | clip 3 |

### E. Transitions motivées

| Transition | Réf. | Ce qu'elle signifie | Application |
|---|---|---|---|
| Coupe sur le mot (défaut) | R27 | la parole commande | partout |
| Glissement de feuille (le document entre comme on le pose sur la table) | Raw Law famille A, R69 | « voici la pièce » | clip 3 |
| Iris depuis un objet (le point s'ouvre sur la scène suivante) | R38, `circle_grow` existant | la pièce mène à la suite | clip 3 (carte → studio) |
| Fuite de lumière de 1 à 2 images | **R36** Ref 4 | entrée d'un moment fort | clip 3 (« came to light » : littéral) |
| Coup de fouet (whip) | **R15** HyperFrames | changement de sujet ou de lieu | clip 8 (studio → tribunal) |
| Plongée dans l'écran (zoom through) | catalogue `css-scale` | on entre dans l'interface | clip 2 |
| Zoom arrière qui révèle le système | catalogue `css-scale` | « ce n'est qu'une case d'un ensemble » | clip 2 (le téléphone devient une case d'une grille de pubs) |
| Changement de plan au rack de mise au point | **R21** | passer du présent au souvenir | clip 3 (2021) |

### F. Son

| Technique | Réf. | Application |
|---|---|---|
| Un petit son par apparition, de la famille de l'objet (papier, tampon, tapotement d'interface, frappe) | R35 Ref 3, Raw Law (règle des 4 s) | toutes les fiches ; bibliothèques `clipping-system/assets/sfx`, `lhm-shorts/assets/sfx_web`, Kenney (CC0) |
| Silence de 0,3 à 0,6 s avant la phrase-clé | R44 (« le vide est une décision ») | clip 3 (« as proof they did it »), clip 8 (« lost ») |

## 2. Ce que la campagne John Morgan apporte (sans remplacer le reste)

| Apport | Ce qu'on en garde pour le Style 2 | Ce qu'on laisse |
|---|---|---|
| Deux mondes (réel / papier crème avec silhouette) | le monde papier comme **monde « dossier »** ; AJ détouré **en couleur** plutôt qu'en silhouette noire (on garde la confiance du visage) | la silhouette noire anonyme |
| Familles A à G et règles anti-formule | tout : deux clips voisins n'ouvrent jamais pareil, une transition par sens, accent déclaré | l'étiquette jaune, le mot chromé |
| Suivi du visage avec étiquette | réservé : seulement si on parle du visage (aucun cas ici) | — |
| Image figée + feutre | oui (clip 3) | — |
| Images IA (alligator, téléphone à capuche) | **non** : interdit par Reach | — |
| Lettres découpées, tampon | tampon oui ; lettres découpées seulement pour un mot dit en colère (aucun cas ici) | — |

## 3. À éviter (vérifié sur nos rendus ou sur les références)

| Ce qu'on évite | Pourquoi | Réf. |
|---|---|---|
| Émojis autocollants plein cadre | c'est ce qui a fait dire « IA » en v6 | v6, R54 |
| Mot chromé, cartes de verre, panneau strié | formule rejetée le 8 nov. (Raw Law) | R34, R37 |
| Lueurs, particules, dégradés de récompense | gabarit « appli » | R74 |
| Pilule de sous-titres colorée | look d'appli de sous-titres | R64 |
| Une idée visuelle différente par phrase, sans lien | fatigue, aucun fil | R55 |
| Parallaxe 3D par estimation de profondeur (DepthFlow) | la carte de profondeur est produite par un modèle d'IA : risque d'interprétation « contenu IA » | R30 |
| Images banales qui remplissent (poignée de main, marteau de juge, écrans verts) | ne disent rien de plus que le mot | — |
| Extraits de films avec logo de diffuseur | brief : aucun logo ; risque de droits (Content ID) | — |

## 4. Ce que la bibliothèque HyperFrames offre et qu'on n'a jamais utilisé

Plans types utiles (dans `~/.claude/skills/hyperframes-animation/blueprints/`) : `device-surface-showcase` (un écran d'appareil qui porte une interface), `dataviz-countup` (chiffre qui compte), `comparison-split` (deux colonnes), `fixed-anchor-cycle` (un mot fixe, l'autre qui défile), `spatial-pan-stations` (la caméra passe d'une station à l'autre : utile pour un dossier de pièces), `zoom-out-workspace-reveal` (le zoom arrière qui révèle le système), `typewriter-reveal`.

Transitions utiles (13 familles dans `transitions/`) : iris circulaire, balayage diagonal, zoom à travers, zoom arrière, fondu flou, fuite de lumière, flou directionnel, volet mécanique. **À éviter** : iris en étoile, bascule de porte, reflet d'objectif (règles du catalogue), aberration chromatique sauf pour « algorithme / manipulation » et au plus une fois par clip.

**Limite technique à connaître** : notre moteur rejoue les animations CSS des éléments HTML, pas celles du SVG. Un tracé SVG qui se dessine doit donc passer par l'adaptateur GSAP ou être refait en HTML (voir `SONNET_EXECUTION_GUIDE.md`, ticket T5).

## 5. La bibliothèque des 16 animations (Clipper et Juvon) : ce qu'on reprend

Ajoutée après ta remarque du 12 nov. Où elle se trouve : `clipping-system/config/motions.yaml` (fiches : but, quand, quand non, limites), 13 gabarits HyperFrames dans `clipping-system/src/clipper/motions/*.html`, et leurs versions en fonctions dans `hyperframes-clipping/juvon-shorts/tools/pro.py` (déjà utilisées pour les clips Juvon). J'ai regardé les maquettes rendues (`clipping-system/projects/2026-10-20_spending-9-700-in-72-hours-in-2/previews/motion_mockups/`, planches `sheet_1.jpg` et `sheet_2.jpg`). Note de l'audit du 24 oct. : 6/10, et la moitié n'avaient jamais servi. **Aucune n'a été utilisée dans SMJ** : c'est une ressource prête qu'on n'a pas exploitée.

**Règle : la bibliothèque d'abord.** Avant de construire une pièce, vérifier si une de ces animations la porte déjà ; l'adapter à notre palette et à la règle « mots dits seulement », plutôt que de repartir de zéro.

| Animation | Ce qu'elle fait | Verdict Style 2 | Où on la reprend | Adaptation obligatoire |
|---|---|---|---|---|
| `phone_mockup` | téléphone qui monte du côté opposé au visage, bulles ou notifications qui s'animent | **reprendre** comme base de P9 | clip 2 (S1, S3, S6-S8, S10) ; vague 2 : 10, N1 | retirer l'heure « 9:41 », la barre d'état et l'îlot (ils évoquent une marque de téléphone) ; textes d'écran = barres grises ou mots dits ; aucun montant inventé |
| `ui_world` | cartes d'interface (notifications, likes) qui surgissent autour du présentateur | **reprendre** | clip 2 S2 (cœurs autour de la carte) ; vague 2 : clip 10 | aucune phrase inventée (« Views up », « $0.00 » de la maquette sont interdits ici) ; icônes génériques |
| `chart_grow` | barres qui poussent avec un compteur qui monte jusqu'à la valeur | **reprendre** comme base de P5 et P6 | clip 8 S7 (6 → 3 + 3) | valeurs dites seulement ; dernière barre en rouge signal, pas en vert ; libellés = mots dits |
| `doodle_boil` | annotation dessinée à la main (cercle, flèche, soulignement) qui se trace puis tremble | **reprendre** comme trait de feutre (P11) | clip 3 S7 (« on purpose »), clip 8 S8 (« punish ») | une seule annotation à la fois ; rouge signal ; jamais sur un passage grave (S8-S9 du clip 3 : non) |
| `zoom_through` | à une coupe, zoom avant flou puis arrivée nette | **reprendre** comme « plongée dans l'écran » | clip 2 S3 | le pic tombe sur une coupe réelle |
| `pull_back_reveal` | départ serré, recul freiné qui révèle le contexte | **reprendre** comme « zoom arrière révélateur » | clip 2 S6 et S10 (le téléphone devient une case de la grille) | appliqué au calque d'interface, pas à la vidéo |
| `green_screen` | la personne détourée parle devant un fond illustré | **reprendre** : c'est le monde Dossier (AJ détouré devant la page) | clips 3, 8, 2 (scènes Dossier) | fond = page crème, jamais une image qui ressemble à une marque |
| `broll_top_half` | B-roll dans la moitié haute en gardant le visage | **reprendre** en option | clip 8 S2 (façade du tribunal) si la vue plein cadre gêne | licence vérifiée |
| `paper_cut` | feuille déchirée qui s'ouvre sur un titre en lettres découpées | **réserve** (vague 2) | clip 9 (« gamification »), N1 | à éviter sur un ton grave ; titre = mots dits |
| `couch_wall` | un mot peint sur le mur du décor, derrière la personne | **option** | clip 2 S9 (« PSYCHOLOGY » sur les lattes du mur au lieu du mot derrière la tête) | le mur du studio est strié : vérifier la lisibilité sur image fixe |
| `checklist` | liste dont chaque élément entre sur son mot et se coche | **réserve** | vague 2 (énumérations) | carte papier, pas verre |
| `headline_wipe` | bandeau de couleur qui laisse un titre de journal | **réserve** | vague 2 | pas de faux titre de presse : texte = mots dits |
| `frame_break` | la personne détourée déborde du cadre | **non** pour SMJ | — | notre cadre n'a pas de barres noires |
| `digital_zoom` | zoom sec avec pixellisation | **non** | — | effet gadget, contraire au ton calme du brief |
| `glass_type`, `orbit` | panneau de verre, pastilles en 3D | **non** | — | formule « verre » rejetée le 8 nov. |
| `cover_story` | une de magazine fictive | **non** | — | une fausse une de presse brouille le vrai et le faux |
| (existants) `halo_image`, `money_burst` | photo en carte lumineuse ; billets qui jaillissent | **non** | — | lueur verte et billets : ton promotionnel, contraire au brief |

Point technique : dans `pro.py`, le trait du `doodle_boil` se révèle par un `clip-path` sur un conteneur HTML (rejoué image par image), mais le tremblement est animé sur le `<svg>` (non rejoué par le moteur). À l'image fixe, vérifier le trait ; si le tremblement décale, le porter sur le conteneur HTML.
