# Nouvelles références : Prompt Motion (R38 à R57)

Étudié le 12 nov. 2026 avec Playwright sur https://prompt-motion.com : environ 250 vidéos faites avec Claude Opus 5.5, classées en 11 catégories (Product UI 105, Kinetic type 98, Music 51, Shapes 43, Particles 43, Charts 34, Diagrams 31, Characters 27, Photos 23, Phone 22, Code 21). J'ai lu la liste complète des titres, puis regardé 24 vidéos en 12 images chacune, avec leur prompt, et lu 4 fiches de skill.

**Cette liste s'ajoute à la bibliothèque (R01 à R37), elle ne la remplace pas.** Rien n'a été téléchargé : seulement des captures d'images pour étude, non publiables.

**Limites :** images fixes, donc les durées et courbes viennent des prompts quand ils les donnent, sinon de mon estimation entre deux images ; aucun son écouté. Ces vidéos sont **générées par une IA à partir d'un prompt** : on en reprend des principes de composition et de mouvement, jamais des images, et notre brief interdit le contenu généré.

**Classement** : `adopter` (entre dans la direction v7), `réserve` (bon, pas pour cette campagne), `repère` (leçon, pas une technique), `éviter`.

## 1. Les six références qui fondent la direction v7

### R38. Orange dot motion system (@ultimaxbt) : un seul point relie toutes les scènes
- **Lien :** https://prompt-motion.com/ultimaxbt-bbebf5 · 15 s
- **Ce qu'on voit :** fond blanc cassé, noir, **un seul accent orange**. Un point part d'un interrupteur, devient le point du « i » de « Motion », saute sur un graphique dont il trace la courbe, grossit jusqu'à remplir l'écran, redevient un point sur la carte finale.
- **Pourquoi ça marche :** l'œil suit un objet unique, donc chaque changement de scène est motivé. Le prompt interdit « tout mouvement qui n'est pas relié à un élément déjà à l'écran ».
- **Mouvement :** net, « petits dépassements de ressort », aucun temps mort ; un changement à chaque temps fort.
- **Pour nous :** notre point rouge existe déjà mais il est immobile. En faire **le personnage de la campagne** : c'est la pastille de notification. → `adopter` (M1 à M4 de la direction).

### R39. Speech built as architecture (@gdgtify) : chaque mot a un rôle physique
- **Lien :** https://prompt-motion.com/gdgtify-287ddf · 20 s, 1080×1080
- **Ce qu'on voit :** un discours de cinq phrases mis en scène par la seule typographie. « WAIT » est un linteau qui écrase la phrase, « WAITING » une charge suspendue à un fil, « VOICE » un pilier vertical, « FLOOR » la plateforme finale posée sur ce que les mots précédents ont construit.
- **Pourquoi ça marche :** la forme vient du sens. Rien n'est illustré « derrière » le texte : ce sont les lettres qui font le travail. Serif fin pour la phrase, grotesque lourde pour les mots porteurs, petite mono pour les repères.
- **Mouvement :** « la pression vient de la mise en page, pas d'un tremblement de caméra » ; un mot arrivé reste et sert d'appui au suivant.
- **Pour nous :** remplacer l'émoji par **un mot qui se comporte comme ce qu'il dit** (DELAY qui s'étire, LACK dont une lettre est un anneau vide). → `adopter` (M6, M7).

### R40. Blue editorial motion showreel (@fionntobin) : la grille et deux voix typographiques
- **Lien :** https://prompt-motion.com/fionntobin-97b7af · 15 s
- **Ce qu'on voit :** papier crème, un seul bleu. Une grille visible que des carrés remplissent avec un compteur serif (4… 96… 128) ; « EVERY *frame* filmed **written.** » où chaque mot a sa police ; un point final carré.
- **Pourquoi ça marche :** la grille donne une place à chaque chose ; le mélange capitale condensée, serif italique et grotesque grasse crée une hiérarchie sans effet.
- **Pour nous :** deux voix (affirmation en grotesque, parole rapportée en serif italique) et des filets fins au lieu de puces. → `adopter` (M6, M5).

### R41. Swiss-style motion showreel (@levabashidze) : filets, repères, courbe annotée
- **Lien :** https://prompt-motion.com/levabashidze-2d713a · 15 s
- **Ce qu'on voit :** noir, crème, orange. Une règle graduée où un point se déplace ; « EASE IN. EASE OUT. *never* LINEAR » avec la courbe tracée à côté ; bandeau de texte répété qui défile ; carte finale sobre avec un point de couleur.
- **Pourquoi ça marche :** précision d'instrument de mesure : tout semble mesuré, donc crédible. Bon ton pour un sujet juridique.
- **Pour nous :** la **règle avec un point curseur** pour les cadrans (clip 4), les âges (clips 6, 7), le trajet « free → pay » (clip 1). → `adopter` (M5, M8).

### R42. Paper-style product launch film (@ik_builds) : bascule clair / sombre, une idée toutes les 1,5 à 2 s
- **Lien :** https://prompt-motion.com/ik-builds-b8bdcf · 15 s · HyperFrames + GSAP
- **Ce qu'on voit :** une bille court sur une ligne ; des notes manuscrites se tracent ; bascule nette vers un fond sombre ; gros texte ; une courbe ; retour au clair.
- **Règles du prompt, utiles telles quelles :** « un mouvement principal par transition », « ne jamais couvrir une sortie », « aucun résultat inventé : ni %, ni multiplicateur », « un son sur chaque impact », bascules clair / sombre franches, master à −14 LUFS.
- **Pour nous :** la feuille crème devient **rare** (une bascule par clip au plus) ; le reste se joue sur le noir du studio. → `adopter` (M10) ; l'écriture manuscrite reste en `réserve` (nos traits dessinés ont déjà été jugés pauvres).

### R43. Token bucket rate limiter (@ParkerRex) : un schéma qui *est* l'explication
- **Lien :** https://prompt-motion.com/parkerrex-1a54fe · 18 s, 1080×1080 · Canvas
- **Ce qu'on voit :** un seau de jetons qui se vide et se remplit, un grand chiffre qui suit, une ligne de légende qui change (« steady traffic », « empty: requests refused »), une courbe qui se trace en dessous. Un seul bleu, du rouge pour « refused ».
- **Pourquoi ça marche :** le spectateur voit le mécanisme fonctionner ; le texte ne fait que nommer l'état.
- **Pour nous :** montrer la **récompense variable** en la faisant fonctionner (clip 7) : des anneaux vides, un point qui tombe à intervalles irréguliers. → `adopter` (M9).

## 2. Références complémentaires

| Id | Entrée | Ce qu'on retient | Classement |
|---|---|---|---|
| R44 | Engraving-style Claude ad (@LexnLin), https://prompt-motion.com/lexnlin-038035, 14,5 s vertical | Beaucoup de blanc, un point orange qui passe d'image en image, un mot serif à la fois (« ask », « Keep thinking. »), un cercle tracé autour d'un détail. Le prompt : « pas de beige artistique, pas d'étiquettes au-dessus des titres, chaque morphing parfait ». Leçon : **le vide est une décision** ; nos pages vides aux deux tiers ne l'étaient pas | `repère` |
| R45 | Parenting app hype video (@francoxavier33), https://prompt-motion.com/francoxavier33-d2dfd2, 28 s vertical | Ton doux pour des parents : serif, mot-clé en italique coloré et souligné, texte tapé, cartes d'interface qui se superposent. Modèle de **ton** pour les clips 5 et 6 | `adopter` (ton) |
| R46 | Shadow theatre home story (@x4b47x), https://prompt-motion.com/x4b47x-9cc84f, 57 s vertical | Un seul décor qui évolue lentement (jour, nuit, fenêtres qui s'allument), un cartouche de texte fixe en haut. Leçon : **la continuité d'un seul objet** vaut mieux que dix scènes | `repère` |
| R47 | History of AI timeline (@kloss_xyz), https://prompt-motion.com/kloss-xyz-fe0c31, 172 s | Frise en haut à droite avec un curseur, numéro de chapitre, grand mot + légende, date géante en contour. Bon pour dater sans carte ni image | `adopter` (frise M8) |
| R48 | What happens in one second (@nolkeeg), https://prompt-motion.com/nolkeeg-bf062e, 45 s | Grand chiffre qui compte + une ligne en serif italique dessous. Hiérarchie chiffre / phrase très lisible | `réserve` (nos chiffres sont dits en mots) |
| R49 | Bold typographic showreel (@motiondsgnr), https://prompt-motion.com/motiondsgnr-9dcfa6 | Aplats vifs, texte en cercle, « NUMBERS THAT MOVE » en cartes. Énergique mais décoratif | `réserve` |
| R50 | Type, form, space (@Web3Wesley), https://prompt-motion.com/web3wesley-7bb108 | Fiche d'identité typographique, formes géométriques sur grille, mot qui passe de grotesque à script | `réserve` |
| R51 | Poster breaking its frame (@pankajkumar_dev), https://prompt-motion.com/pankajkumar-dev-0bee87, 30 s | Une lettre devient une forme (le O de FORM est un disque) ; l'affiche sort de son cadre. Confirme l'idée **lettre = objet** | `adopter` (M7) |
| R52 | Risograph studio intro (@rneayan), https://prompt-motion.com/rneayan-474bcf, 69 s | Deux encres qui se superposent, grain d'impression, grands chiffres. Texture chaleureuse | `réserve` (autre palette) |
| R53 | Synced lyrics motion video (@samaote), https://prompt-motion.com/samaote-5e2fc2, 30 s | Chaque mot entre selon la musique ; alternance serif italique fin et slab lourd | `repère` |
| R54 | Animated business explainer (@alex_prompter), https://prompt-motion.com/alex-prompter-1ea044, 34 s | Cinq scènes : problème, solution, trois étapes, preuve, nom. Propre mais **c'est le gabarit générique** : fond bleu pâle, icône dans un carré arrondi, trois cartes | `éviter` |
| R55 | Talking-head clip edit (@sab8a), https://prompt-motion.com/sab8a-364a5a, 37 s | Le seul montage de personne filmée. Fonds remplacés, autocollants, style BD, hologramme : une idée visuelle par phrase, sans lien entre elles. Amusant pour de l'humour, **l'inverse de ce qu'on cherche** ici | `éviter` |
| R56 | Deliberately terrible motion showreel (@HenkPoley), https://prompt-motion.com/henkpoley-3d3407, 69 s | Catalogue volontaire de fautes : dégradés arc-en-ciel, WordArt, « cross dissolve », reflets d'objectif, particules, texte « EPIC ». **Liste de contrôle négative** | `repère` |
| R57 | First & 10 yellow line explainer (@blueoctopusai), https://prompt-motion.com/blueoctopusai-dd17bd, 168 s | Scène 3D explicative avec titres de chapitre en haut à gauche. Hors de portée et hors sujet | `réserve` |

Skills vues sur le site (lecture seule, **rien installé**) : `cinetic` (film de lancement depuis le code), `taste-skill` (direction artistique pour agents), `session-story` (HyperFrames), `product-film`. Aucune n'est nécessaire pour cette campagne ; les installer serait une modification technique.

## 3. Ce que ces références ont en commun

1. **Une palette de trois valeurs** : un clair, un sombre, un accent. Nous l'avons ; les émojis la cassaient.
2. **Un objet fil rouge** (point, bille, ligne) que l'œil suit d'une scène à l'autre.
3. **Deux ou trois voix typographiques** au lieu d'une.
4. **Le sens décide de la forme et du mouvement** : aucun mot n'entre comme son voisin sans raison.
5. **Des filets et une grille** plutôt que des cartes, des pastilles ou du verre.
6. **Le vide est composé** : quand un écran est vide, c'est qu'on l'a voulu, et l'objet y est grand.
7. **Rien d'inventé à l'écran** : pas de chiffre ni de label qui n'appartient pas au propos.

## 4. Liste négative (tirée de R54, R55, R56 et de nos propres clips)

Émoji posé sur un mot ; pastille arrondie ; carte de verre ; dégradé ; particules ; reflet d'objectif ; trois cartes alignées avec une icône ; fondu enchaîné ; zoom répété sans raison ; texte flottant sans ancrage ; 3D ; étiquette au-dessus d'un titre qui ne dit rien ; fond remplacé derrière la personne.
