# Direction artistique finale : Social Media Justice

11 nov. 2026. Révision faite avant tout codage, en trois rôles : motion designer, monteur, et simple spectateur qui fait défiler son téléphone. Ce document **fait foi** sur les plans : si un plan le contredit, c'est lui qui a raison.

But : des clips qui ne sentent pas l'IA, qui sont beaux, et qui se ressemblent assez pour former une chaîne.

## 1. Ce que la relecture a trouvé

| Avant | Après | Pourquoi |
|---|---|---|
| 6 à 8 effets différents dans un clip de 30 s (mot géant, puces, carte, panneau, émoji, tampon, image figée) | **3 éléments graphiques au plus par clip**, dont un seul moment fort | un monteur humain choisit un motif et le fait revenir ; l'accumulation est la première marque de l'IA |
| une couleur d'accent différente par clip (rouge, cyan, or, orange, vert, violet, rose, lime) | **une seule palette pour toute la chaîne** : noir, blanc cassé, rouge signal | dix couleurs font dix chaînes ; on reconnaît une page à sa couleur |
| cinq polices (Segoe, Impact, Georgia italique, Ink Free manuscrite, lettres découpées) | **deux polices** : Segoe UI Black pour les sous-titres, Bahnschrift condensé pour les mots forts | Impact fait mème, Ink Free fait police par défaut, les lettres découpées font gadget |
| puces et cartes « de verre » (flou, reflets) | **pastilles et cartes plates** : fond noir, filet fin, ombre douce | le verre flou est le look des maquettes générées ; l'utilisateur l'a déjà rejeté le 8 nov. |
| mot chromé (clip 8) | mot en rouge signal, caméra seule | le chrome est un effet, pas une idée |
| tampons penchés dans 5 clips | aucun tampon | cliché ; le trait de feutre fait le même travail avec une main humaine |
| mots écrits « à la main » avec une police | **traits de feutre dessinés** (souligné, cercle, barré) sur de vrais mots composés | une police manuscrite se voit ; un trait tracé, non |
| texte rouge qui tremble (`brut`) | mot en rouge, sans mouvement | rien ne tremble ni ne clignote sur un sujet sérieux |
| panneau strié qui réduit AJ en bas de l'écran, dans 6 clips | **monde papier plein écran**, 6 s au plus d'affilée, une à deux fois par clip | on perd le visage ; le spectateur est venu pour lui |
| cinq transitions (balayage, coupe, poussée, iris, flash) | **la coupe**, et un glissement vertical pour entrer dans le papier | les transitions voyantes sont du remplissage |
| un son sur chaque événement | **6 sons au plus par clip**, tous doux | le « pop » permanent est l'autre marque du montage automatique |
| quatre clips finissent sur une image figée | fins variées : coupe nette, réaction de l'hôte, carte, image tenue | la même fin partout se remarque au troisième clip |
| émojis animés Noto (pièces) | retirés | un vocabulaire de plus, et une ligne d'attribution en moins |

## 2. Le système

### Couleurs
| Rôle | Couleur | Emploi |
|---|---|---|
| Noir studio | `#0B0D0E` | cartes, pastilles, encre du monde papier |
| Blanc cassé | `#F4F1EA` | texte, fond du monde papier |
| Rouge signal | `#FF3B30` | **un seul élément rouge à la fois** : le mot qui compte, un trait de feutre, le point |
| Gris | `#8A9099` | étiquettes secondaires, filets (blanc à 14 %) |

Le turquoise du décor reste dans l'image filmée ; aucun graphisme ne le reprend. Aucun dégradé, aucune lueur, aucun reflet.

### Typographie
- **Sous-titres** : Segoe UI Black, minuscules, blanc cassé (forme validée). Un mot-clé rouge par ligne au plus.
- **Mots forts** (`gros`) et chiffres : Bahnschrift gras condensé, capitales, interlettrage légèrement serré.
- **Étiquettes** : Bahnschrift, petites capitales, gris.
- Rien d'autre : ni serif italique, ni manuscrite, ni lettres découpées.

### Formes
- **Pastille** : rectangle arrondi au maximum, fond noir à 92 %, filet fin, texte blanc cassé. Sert à nommer deux ou trois choses.
- **Carte** : rayon 28, même matière, une étiquette grise et une valeur. Sert à un chiffre, une liste, une courbe. Trait de courbe blanc de 6 px.
- **Mot d'affiche** : un mot en très grand, derrière la tête ou sur le papier.
- **Papier** : plein écran blanc cassé, dessins au trait noir de 6 px, un seul accent rouge. C'est l'unique « autre monde » de la chaîne.
- **Trait** : geste de feutre rouge, 10 px, bouts ronds, légèrement irrégulier : souligné, cercle ou barré, toujours sur un mot réellement affiché.
- **Point** : disque rouge de 28 px. C'est la signature de la chaîne (la pastille de notification). Il accompagne le premier graphisme de chaque clip et c'est le dernier élément qui reste à l'écran.

### Mouvement (principes d'Emil Kowalski, appliqués à la vidéo)
- **Entrée** : opacité 0 → 1, montée de 12 px, échelle 0,96 → 1, en 240 ms, courbe `cubic-bezier(0.23, 1, 0.32, 1)` (départ vif, arrivée douce).
- **Sortie** : 140 ms. Une sortie est toujours plus rapide qu'une entrée.
- **Rien ne naît de zéro** : jamais d'échelle 0, jamais d'apparition sèche d'un graphisme.
- **Décalage** : 50 ms entre deux éléments frères (pastilles, lignes d'une liste).
- **Déplacement à l'écran** (carte qui se retourne, courbe, point qui glisse) : 400 à 600 ms, courbe `cubic-bezier(0.77, 0, 0.175, 1)`.
- **Origine** : un élément grandit depuis ce qui le déclenche (le mot, le côté de la personne), jamais depuis le centre par défaut.
- **Flou de 2 à 4 px** pendant un fondu entre deux états, pour qu'on voie une transformation et non deux objets.
- **Trait de feutre** : tracé en 350 ms, départ vif.
- Aucun rebond, aucune rotation décorative, aucun tremblement, aucun effet de pellicule.
- **Caméra** : paliers 1,00 / 1,07 / 1,14 ; un `punch` (1,10 au plus) toutes les 6 s au maximum.

### Son
Coup sourd doux (mot fort), glissement de papier, trait de feutre, tic unique, note de fin. Six par clip au plus, au moins 6 dB sous la voix, un silence avant la chute. Rien de comique, pas de caisse enregistreuse, pas de musique.

## 3. Les quatre tests avant de valider un clip

1. **Sans le son** : comprend-on l'idée avec les sous-titres seuls ?
2. **Sans les graphismes** : le clip tient-il encore ? Un graphisme qui n'ajoute pas de sens est retiré.
3. **Le visage** : AJ ou un hôte, plein cadre et sans rien dessus, pendant la moitié du clip au moins.
4. **Le rouge** : un seul élément rouge à l'écran à tout instant.

Puis les contrôles habituels (brief, mots affichés réellement dits, rythme, niveau sonore), et ta note.

## 4. Ce que ça change par rapport à la règle du 8 nov.

La règle anti-formule demandait une couleur et une transition propres à chaque clip. Tu demandes maintenant la cohérence des couleurs et de la typographie : je garde de cette règle **l'ouverture différente entre voisins** et le choix selon le contenu, et j'abandonne la couleur et la transition par clip. La variété vient de la composition, la cohérence vient de la matière.

## 5. Scènes papier et images

**Voie retenue : les scènes papier se font en code avec la skill lemo-opuscar**, dans une variante de son style Swiss Motion Graphics (papier, encre, une seule couleur de signal, rien qui rebondit) : exactement notre système. Onze scènes, leurs mots d'entrée et de sortie, et ce qu'il faut pour commencer : `SCENES_PAPIER.md`. Aucune image générée n'est alors nécessaire.

Solution de rechange : une image peut servir quand elle clarifie une idée ; l'utilisateur la génère à part. Elle reste dans la matière de la chaîne : fond blanc cassé, dessin au trait noir, sans texte, sans personne, sans logo ; le rouge et les mots s'ajoutent au montage. Quatre images seulement sont prévues, chacune avec un repli dessiné en code : liste et prompts complets dans `IMAGES.md`.

Le brief Reach exclut le contenu généré par IA : tant que les organisateurs n'ont pas répondu, employer ces images est un risque à décider, pas une évidence.

## 6. Limites

- Les polices sont celles déjà présentes sur la machine : aucun téléchargement.
- Ce système s'appuie sur la skill d'Emil Kowalski, sur la bibliothèque de la campagne John Morgan et, pour les scènes papier, sur la skill lemo-opuscar (pas encore installée sur la machine : accord à donner).
- Tout ceci reste un plan : rien n'est monté, et le rendu réel peut demander des réglages que seul l'œil verra.
