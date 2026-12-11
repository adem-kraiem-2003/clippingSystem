# Direction artistique : Social Media Justice (version 6)

11 nov. 2026. Ce document **fait foi** sur les plans : si un plan le contredit, c'est lui qui a raison. Il décrit ce qui a été **construit** sur le clip 1 (version 6), pas seulement ce qui était prévu. L'ancienne version (limites strictes, scènes papier dessinées en code) est gardée dans `_v2_avant_v6/DIRECTION_ARTISTIQUE.md`.

But, inchangé : des clips qui ne sentent pas l'IA, qui sont beaux, et qui se ressemblent assez pour former une chaîne.

## 1. Ce que les notes ont appris

| Version du clip 1 | Ta note | Ce que j'en tire |
|---|---|---|
| 4 : affiche, petites pastilles, une petite carte ; AJ devant un mur noir presque partout | **7/10** | trop plat : 7 calques graphiques contre 20 pour `a14s` (le repère à 8/10) ; mes limites (« trois éléments graphiques au plus », « la moitié du clip sans graphisme ») étaient trop strictes |
| 5 : deux feuilles papier plein écran (courbe, liste dessinées en code) | « motion graphique pauvre, le reste très bien placé » | **la structure et les emplacements sont bons** ; ce qui est dessiné en code ne tient pas face à une animation professionnelle |
| 6 : mêmes emplacements, onze animations Noto toutes faites | à noter | c'est la version de référence de ce document |

Règle qui en sort, déjà posée le 7 nov. : **avant de dessiner une animation, chercher une animation existante sous licence ouverte et la jouer telle quelle.** Je dessine la structure (mots, feuilles, étiquettes, listes), jamais le mouvement d'une illustration.

## 2. Ce qui est dessiné en code, ce qui est tout fait

| Dessiné en code (typographie et structure) | Tout fait (animations Noto de Google, CC BY 4.0) |
|---|---|
| mots d'affiche, mot géant, étiquettes, pastilles, cartouche, lignes de liste, point rouge, feuille et son volet, sous-titres | cadeau, piège à souris, cerveau, billets qui s'envolent, courbe, yeux, télé, machine à sous, éclair, pièce, cœur, pouce, etc. (`EMOJIS_NOTO.md`) |

Les animations ne sont ni recolorées ni modifiées (seulement : taille, début décalé, boucle). Elles ajoutent du jaune, du rose, du vert à une palette noir, blanc cassé, rouge : choix assumé, puisque tu as demandé des animations toutes faites.

## 3. Le système (inchangé)

### Couleurs
| Rôle | Couleur | Emploi |
|---|---|---|
| Noir studio | `#0B0D0E` | cartes, pastilles, encre des feuilles |
| Blanc cassé | `#F4F1EA` | texte, fond des feuilles |
| Rouge signal | `#FF3B30` | **un seul élément dessiné en rouge à la fois** : un mot, le point, « PAY » ; les couleurs des animations Noto ne comptent pas |
| Gris | `#8A9099` | étiquettes |

### Typographie
- **Sous-titres** : Segoe UI Black, minuscules, blanc cassé sur l'image, **encre sur une feuille** ; un mot-clé rouge au plus par ligne.
- **Mots forts** : Bahnschrift gras condensé 75 %, capitales (mot d'affiche, mot géant de feuille, mots `gros`, étiquettes).
- Rien d'autre.

### Mouvement (principes d'Emil Kowalski)
Entrée 240 ms `cubic-bezier(0.23,1,0.32,1)` (opacité, montée de 12 px, échelle 0,96 → 1) ; sortie 140 ms ; jamais d'échelle 0 ; décalage de 50 ms entre frères ; déplacement à l'écran 400 à 600 ms `cubic-bezier(0.77,0,0.175,1)` ; flou de 3 px pendant un fondu entre deux états (« FREE » → « PAY »). Pas de rebond ajouté par moi, pas de tremblement.

## 4. Catalogue des éléments, tels que construits

| Élément | Réglage construit | Sert à |
|---|---|---|
| **Mot d'affiche** | derrière la tête (silhouette découpée), 840 px de large au plus, 285 px de haut au plus, point rouge à gauche, présent dès la première image ; un seul mot rouge ; peut changer de mot par fondu flou | l'ouverture ou la chute d'un clip |
| **Pastilles** | 60 px de texte, 112 px de haut, bande du haut au-dessus de la tête (y = 188), une par mot dit, 50 ms d'écart ; s'effacent sur une coupe qui change de personne | nommer deux ou trois choses |
| **Cartouche** | « Anthony Johnson · Lawyer », 2,2 s, 5 s après le début | la première apparition d'AJ |
| **Feuille** | plein écran blanc cassé ; découverte du bas vers le haut en 380 ms par un volet (`clip-path`), tenue, fermeture vers le haut en 300 ms ; le contenu ne bouge pas | un moment à comprendre sans le visage |
| **Mot géant** (feuille) | 520 px au plus, Bahnschrift, à gauche, y = 300 ; passe d'un mot à un autre par fondu flou 200 ms, le second en rouge | « FREE » → « PAY » |
| **Étiquette** (feuille) | 40 px, gris, interlettrage large, y = 190 ; une seconde étiquette à y = 762 sous le mot | le début de la phrase, un mot de commentaire |
| **Liste** (feuille) | lignes de 90 à 170 px (la plus grande qui tient), un point rouge qui suit la ligne en cours, une animation Noto à droite (x = 884, 230 px) | « trois choses » dites l'une après l'autre |
| **Animation Noto, héros** | 420 px, au centre de la feuille (540, 965), une à la fois, la suivante remplace la précédente | une idée par moment du récit |
| **Animation Noto, sur l'image** | 260 px, en haut à droite (880, 290), au-dessus de la tête, jamais sur le visage | un nom dit (« brain », « gold coins ») |
| **Sous-titres** | blancs sur l'image, encre sur une feuille ; le bloc est coupé quand le bord du volet traverse sa zone (entrée à +150 ms, sortie à +120 ms) ; un mot-clé rouge ; `gros` pour un mot fort | tout le clip |
| **Caméra** | alternance serré / moyen, dérive de ±2,5 %, paliers +7 % puis +14 %, `punch`, `poussee`, `humour` ; la coupe est la seule transition | le rythme du visage |

## 5. Règles de feuille

1. **6 s au plus entre le début du volet et le début de la fermeture** (la fermeture ajoute 0,3 s).
2. Une feuille s'ouvre **0,16 s avant** le mot qu'elle montre (le volet met 0,2 s à découvrir le haut) et se ferme à la fin du dernier mot qu'elle porte.
3. Elle commence et finit sur une frontière de phrase quand c'est possible ; sinon les sous-titres sont coupés en deux couches (la suite affiche d'emblée les mots déjà dits).
4. Une feuille **d'ouverture** est visible dès la première image (pas de volet).
5. Les feuilles couvrent **30 à 40 %** du clip, jamais plus de 45 % ; **le visage reste plein cadre au moins 55 % du temps**.
6. Pendant une feuille, rien en rouge n'est dessiné en plus du mot rouge ; les sous-titres sont à l'encre.
7. Une scène sans animation tout faite possible (typographie seule) est permise quand le sujet est sensible : voir §7.

## 6. Règles d'animation Noto

1. **Une idée, une animation.** Elle reprend un nom ou un verbe dit, à ce mot (début 0,04 s avant, plus tôt quand l'animation a un temps fort : piège qui se referme à 0,9 s, courbe dont la montée finale tombe à 1,0 s).
2. **Huit par clip au plus**, jamais deux sur l'image d'AJ à moins de 2,5 s d'intervalle ; une seule à la fois dans une même zone.
3. **Entrée 240 ms, sortie 140 ms** ; une animation de moins d'1 s tourne en boucle ; les autres s'arrêtent sur leur dernière image.
4. **Seulement celles qui existent.** Vérifier sa disponibilité (requête HEAD sur `https://fonts.gstatic.com/s/e/notoemoji/latest/<code>/lottie.json`) : liste dans `EMOJIS_NOTO.md`. Pas d'équivalent dessiné en code.
5. **Pas d'émoji sur les passages sensibles** : enfants qui souffrent, troubles de l'image du corps, culpabilité des parents (hors clip 5, gentiment), accusation d'une personne ou d'une entreprise (pas de « menteur », pas de ricanement).
6. **Pas d'émoji de marque**, pas de drapeau, pas de visage moqueur.
7. **Attribution CC BY 4.0** dans chaque description : `Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)`.

## 7. Les quatre tests avant de valider un clip

1. **Sans le son** : comprend-on l'idée avec les sous-titres seuls ?
2. **Sans les animations et les feuilles** : le clip tient-il encore ? Un élément qui n'ajoute pas de sens est retiré.
3. **Le visage** : AJ ou l'hôte plein cadre, sans rien dessus, 55 % du temps au moins.
4. **Le rouge** : un seul élément dessiné en rouge à tout instant.

Puis : mots affichés = mots dits (contrôle de la carte), rythme (contrôle anti-ennui), niveau sonore, aucune couche de moins de 50 ms, aucun texte fantôme, et ta note.

## 8. Son

Neuf sons au plus, tous doux, au moins 6 dB sous la voix ; un glissement de papier à chaque feuille, un tic par mot qui change, un coup sourd sur l'affiche, une note de fin ; **un silence de sons avant la chute**. Pas de musique, pas de caisse enregistreuse, pas de rire.

## 9. Ce qui est relâché, ce qui reste

| Règle de la version 5 | Version 6 |
|---|---|
| trois éléments graphiques au plus | supprimée : feuilles, affiche, pastilles, animations sont autorisées ensemble, dans les limites des §5 et §6 |
| la moitié du clip sans graphisme | remplacée par « le visage plein cadre 55 % du temps » |
| six sons au plus | neuf |
| tampon, trait de feutre dessiné, courbe dessinée | **écartés** : le trait de feutre est remplacé par un mot en rouge et une animation ; un souligné rouge ne reste permis que comme trait de typographie (350 ms), jamais comme illustration |
| cinq transitions | la coupe, et le volet de la feuille |

## 10. Risques qui touchent tous les clips

- **Logos sur les micros** : sur les plans serrés, le micro de chaque intervenant porte « SHURE » et l'emblème « MEDIA POUCH ». Le brief dit « no logos of any kind » : décision en attente (`PROTOTYPE_S01.md` §12). Un flou fixe par caméra règle les trois intervenants d'un coup.
- **Contenu « AI-generated »** : rien n'est généré ; la silhouette découpée utilise un modèle de segmentation ; le fond est prolongé par répétition de pixels. Les organisateurs n'ont pas répondu.
- **Promotion payante** : sans réponse, pas de mention.
- **Attribution CC BY 4.0** : une ligne de plus dans chaque description.
- Les polices sont celles de la machine : aucun téléchargement.
