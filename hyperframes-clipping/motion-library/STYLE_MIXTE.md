# Style mixte : Ref 1 + Ref 2

Décision de l'utilisateur, 6 nov. 2026 : on combine les deux styles et on reste comme ça. On n'en garde pas un seul.
Référence de niveau : `rawlaw-shorts/finals/a14s_master.mp4`, notée 8/10. Chaque clip doit au moins l'égaler.

## Ce que chaque clip mélange

| Vient de | Élément | Quand l'utiliser |
|---|---|---|
| Ref 1 | Monde papier crème, image IA ou dessin | Il décrit une scène qu'on peut montrer |
| Ref 1 | Mots en arc derrière la tête | Il annonce ou il attire le regard |
| Ref 1 | Ruban autour de la personne | Seulement s'il parle d'un chemin, d'un tour, d'un lien |
| Ref 1 | Mot géant serif or ou rouge | Le mot est une émotion ou une exagération |
| Ref 1 | Cadre de suivi | Il parle du corps ou du visage |
| Ref 2 | Mot chromé avec trait de lumière | Le mot est un fait, une idée, le titre du moment |
| Ref 2 | Petites capitales + serif italique fin | Tout le texte, sauf les mots de choc |
| Ref 2 | Puces de verre | Deux choses qu'on oppose ou qu'on nomme |
| Ref 2 | Carte de verre avec courbe | Il cite un chiffre ou une progression |
| Ref 2 | Panneau strié et chemin lumineux | Il énumère des étapes, un parcours, une liste |
| Mixte | Panneau strié et nuée de points | Il parle d'une quantité énorme |

## Règles de dosage

- Au moins deux éléments de chaque référence par clip.
- Pas plus de 2 fois le même élément dans un clip.
- Un panneau strié dure 4,5 s au plus : l'interview reste au centre.
- Accents : or pour les mots forts, cyan seulement dans le verre et les schémas.
- Un effet qui n'explique pas la phrase est retiré, même s'il est joli.
- Les trous noirs du master se traitent avec un mot chromé, un panneau ou une image, jamais avec un effet sur la personne.

## Gabarits

`rawlaw-shorts/tools/fx_rl.py` pour Ref 1, `rawlaw-shorts/tools/hybrid_rl.py` pour Ref 2 et les dessins. Clés de carte : `style: chrome`, `puces`, `carte`, `type: panneau` avec `noeuds` ou `grille`, `dessin: parking_plein` et `parking_vide`, tailles de texte `cap` et `it`.

## Mise à jour du 7 nov. 2026

- **Typographie figée sur celle de `a14s_v1`** : sous-titres en grosse linéale noire (Segoe UI Black) en minuscules, emphase et libellés en Georgia gras italique, mots forts en or, mots géants en Georgia gras italique avec finition chromée. Constantia et Impact ne servent plus. Étiquette-titre jaune pendant l'accroche, avec le `sujet` de la carte.
- **Son** : jamais plus de 3,8 s sans son (accent discret sur le début de chaque ligne de texte), son de fin posé 1,3 s avant la fin, sons tirés de la bibliothèque des campagnes précédentes sans le « faah ». Détail dans `rawlaw-shorts/AVIS_RAPPORT_CAMPAGNE_4.md`.
- **Panneaux** : 4,5 s visés, jusqu'à 5 s quand le panneau porte le moment fort du clip.
- **Scènes dessinées** (`rawlaw-shorts/tools/drawings_rl.py`) : chemins, église et semaine, terrain, éclair, voleur, banque, donuts, clics, bocal, cubes de sucre, assiette, liste, notes A-B-C, livre, recherche, réseau, balance.

## Leçons de l'audit du 7 nov. 2026 (à appliquer à tout nouveau clip)

- **Contraste sur panneau sombre** : une silhouette, une montagne ou un personnage dessinés en `#111` disparaissent sur le panneau strié. Sur panneau, tout se dessine en crème, bleu clair ou doré ; le noir est réservé au monde papier.
- **Plein cadre imposé (`plein`, `cadre`)** : il fige le cadre pendant toute la ligne. Au-delà de 3,6 s, le contrôle anti-ennui échoue : ne l'utiliser que sur des lignes courtes.
- **Largeur des mots géants** : mesurée dans la police (Georgia gras italique) et non estimée par lettre ; un mot long (DEVASTATION, REPUTATION) prend toute la largeur au-dessus du logo.
- **Lignes d'emphase** : jamais sous 68 px ; trop longues, elles passent sur deux lignes.
- **Carte de verre** : le texte reste au-dessus d'elle (y ≤ 930) et la carte force le plein cadre, sinon elle couvre le visage en écran partagé.
- **Titre d'en-tête** : en 48 px et à droite de la colonne du logo (x ≥ 310).
- **Nom de l'hôte** : dit une seule fois, à la seconde 1 de la source ; contrôle à refaire sur les mots gardés de chaque nouvelle carte.

## Règle du 7 nov. 2026 : animation existante d'abord

L'utilisateur demande de chercher sur internet, pour chaque animation, une version existante sous licence ouverte et de la jouer **telle quelle**, sans l'improviser.

- Sources ouvertes retenues : émojis animés Noto de Google (CC BY 4.0, attribution dans la description) et lecteur lottie-web (MIT). Registre dans `rawlaw-shorts/assets/ouvert/REGISTRE.md`.
- Mise en œuvre : `tools/lottie_rl.py` (lecteur intermédiaire calé sur le temps du rendu, début décalé au mot), scènes dans `tools/noto_rl.py`. Cartes : `dessin: <nom>_noto`.
- Scènes déjà remplacées : paresseux, lion et couronne, canne à pêche, cœurs de la famille, fourmis, éclair, coches et croix de la liste, pièces.
- Sans équivalent animé trouvé : livre ouvert, banque, bocal, ninja, loupe, presse-papiers, église, montagne, bois, famille. Ces scènes restent dessinées, en attendant des fichiers sous licence claire.

## Règle du 8 nov. 2026 : casser la formule (note 8/10, « ça sent l'IA »)

Les 15 clips suivaient le même gabarit (mot chromé et étiquette jaune en ouverture, carte de verre, panneau à nœuds, puces, serif doré répété, même balayage). On garde le rythme, les sons et les sous-titres a14s_v1 ; chaque clip reçoit **une famille dominante et une secondaire** :

| Famille | Ce qu'on voit | Clé de carte |
|---|---|---|
| A. Papier éditorial | monde crème, émoji Noto ou dessin | `fx: {type: papier}` |
| B. Données en verre | carte, courbe, puces | `carte`, `puces` |
| C. Typo plein écran | la phrase remplit l'écran, mot à mot, sur aplat | `fx: {type: derriere, vide: true, affiche: {fond, encre, cle}}` |
| D. Collage presse | lettres découpées, tampon | `fx: {style: decoupe}` / `tampon` |
| E. Documentaire brut | image figée, cercle ou trait au feutre rouge sur John | `fige: {depuis, mot, marque: cercle/souligne, duree}` |
| F. Réaction | l'hôte en plein cadre, son mot tamponné | `cadre: host`, `mot_geant: {mot, style, y}` |

- **Carte** : `famille`, `accent` (or, rouge, cyan, vert, creme), `transition` (balayage, coupe, poussee, iris, flash), `titre: false` (plus d'étiquette jaune).
- **Mot géant** : `style` = contour, aplat, feutre, decoupe, tampon (module `tools/variete_rl.py`) ; `chrome` au plus dans 1 clip sur 3, une fois par clip.
- **Texte** : au plus 2 lignes en serif italique (`it`/`xl`) par clip ; sinon `gros` (capitales condensées couleur d'accent) ou `cap` avec mots-clés en accent.
- **Contrôle** : `python -X utf8 tools/check_variete_rl.py` (voisins qui ouvrent pareil, chrome, serif, étiquette, accent et transition déclarés).
### Lot complet du 8 nov. 2026 (15 clips, ordre de publication)

| Clip | Ouverture | Couleur | Transition | Familles |
|---|---|---|---|---|
| a14m | mot MONEY en aplat vert derrière la tête | vert | poussée | G + E |
| f01 | tampon rouge « OUT OF BUSINESS » posé sur l'image | violet | balayage | T + A |
| f02 | image figée, « mill » écrit au feutre rouge puis barré | cyan | coupe | E + B |
| f03 | TURN écrit au feutre sur panneau | rose | flash | G + A |
| f04 | phrase plein écran sur aplat vert | vert | iris | A + C |
| f06 | LUCK en contour | orange | poussée | G + B |
| f07 | phrase plein écran sur aplat rouge | rouge | balayage | C + A |
| f08 | image figée, cercle au feutre sur John | cyan | coupe | E + B |
| f09 | caméra seule, CERTAINTY en capitales condensées | or | iris | R + B |
| f10 | fourmis Noto animées sur le sucre (scène dessinée d'abord) | rose | poussée | S + A |
| f11 | « hire » écrit au feutre sur l'image | violet | balayage | T + B |
| f12 | SMART en lettres découpées | rouge | flash | D + F |
| f13 | balance dessinée d'abord (la même que celle de la fin) | orange | iris | S + F |
| f15 | caméra seule, I HUNT MONEY en capitales condensées | lime | coupe | R + A |
| f16 | GOLD chromé (un des 3 seuls chromés du lot) | or | poussée | C + A |

- **Codes** : G mot derrière la tête, T mot posé sur l'image, E documentaire (image figée), C typo plein écran ou chromée, S scène dessinée, R caméra seule, D collage, F réaction, A papier, B verre.
- **Nouveaux styles de mot** (`tools/variete_rl.py`) : contour, aplat, feutre, decoupe, tampon, barre (mot manuscrit barré). Sous-titres : `gros` (capitales condensées couleur d'accent), `brut` (rouge qui tremble, pour un mot dur), `espace` (capitales fines qui s'écartent, pour un mot calme).
- **Pièges rencontrés** : une animation de transition qui écrase le `transform` d'un élément (la silhouette réduite à 72 %) casse sa mise en page, d'où la propriété `translate` pour la poussée ; les éléments `fillgreen` gardent leur animation propre ; le texte du monde papier est en mode différence, donc il lui faut du blanc et jamais du noir.
- Prototypes : f04 (A+C, vert, iris), f08 (E+B, cyan, coupe), f12 (D+F, rouge, flash). Anciennes versions : `finals/<id>_v3_avant_variete.mp4`, `cartes/<id>.yaml.v3_avant_variete`.

## Réserve de techniques : Ref 3, Ref 4 et Ref 5 (ajoutées le 8 nov. 2026)

Décision de l'utilisateur : on ajoute ces références à la collection et **on ne s'en sert que si un clip en a besoin**. Rien n'est construit à l'avance. Quand un clip réclame une de ces techniques : la proposer dans la feuille de motions, la construire sur ce seul clip, la vérifier, puis la noter ici.

| Technique | Source | Quand la sortir | Chez nous | À construire |
|---|---|---|---|---|
| Forme du mot choisie par son sens (dur, calme, précieux) | Ref 3, [R35](CATALOGUE_REFERENCES.md) | déjà en service | tailles `brut`, `espace`, `gros` | rien |
| Carte calme blanche ou marine : mot de liaison minuscule + mot fort, serif italique minuscule dessous, mots espacés | Ref 4, [STYLE_REF4.md](STYLE_REF4.md) | phrase abstraite ou philosophique, conclusion posée | `variete_rl.poster` (version bruyante) | carte calme, S |
| Fuite de lumière orange de 1 à 2 images sur la coupe carte vers vidéo | Ref 4 | pour marquer l'entrée d'un moment fort | transitions `balayage`, `coupe`, `poussee`, `iris`, `flash` | transition `fuite`, S |
| Mot flou avant la coupe, texte tapé | Ref 4 | avec la carte calme | rien | CSS, S |
| Un mot blanc centré sur la vidéo | Ref 4 | **seulement si l'utilisateur change la règle des sous-titres a14s_v1** | rien | M |
| Cadran gradué et secteur de radar derrière la personne | Ref 5, [STYLE_REF5.md](STYLE_REF5.md) | temps, cycle, répétition | rien | HUD, S à M |
| Infographie calendrier dont les lignes se barrent sur les mots | Ref 5 | durée, semaines, années, régularité | scènes de `drawings_rl.py` | une scène, M |
| Puces de verre penchées de quelques degrés | Ref 5 | réglage de `chips` | `hybrid_rl.chips` | S |
| Titre vert-jaune rogné qui entre par le bas | Ref 5 | pont entre deux scènes | `chrome_word` | variante, S |
| Point lumineux qui devient une puce de statut | Ref 5 | outil, intégration, étape qui démarre | `lead_dot` | S |
| Scène « écran » en perspective, caméra qui s'éloigne | Ref 5 | on parle d'un outil, d'un site, d'étapes sur une interface | rien | CSS 3D, L |

**Ce que les deux réfs confirment** : le mot chromé derrière la tête, le panneau strié avec diagonale, les puces de verre et le point lumineux (Ref 5) sont bien la recette Ref 2 ; notre chaîne (couper les pauses, étalonner, mot derrière la tête, sous-titres sur les mots, infographies, son) est celle que la vidéo de la Ref 5 annonce.

**Combiner avec notre grammaire anti-formule** : une technique de réserve compte comme une famille de plus (famille C pour la carte calme, famille S pour la scène écran). Elle suit les mêmes règles : jamais deux clips voisins avec la même ouverture, une couleur d'accent et une transition par clip, au plus 2 lignes en serif, et `check_variete_rl.py` doit passer.
