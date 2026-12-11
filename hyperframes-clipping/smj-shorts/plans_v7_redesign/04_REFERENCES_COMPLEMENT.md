# Références complémentaires : Prompt Motion, deuxième passe (R58 à R65)

Étudié le 12 nov. 2026 avec Playwright sur https://prompt-motion.com, dans les catégories peu couvertes par la première passe : Phone, Code, Particles, Shapes, Music. Huit vidéos regardées en 12 images chacune, avec leur prompt. Rien téléchargé ; les captures restent dans mon dossier de travail et ne sont pas publiables.

**S'ajoute à R01–R57, ne remplace rien.** Mêmes limites que la première passe : images fixes, aucun son entendu, vidéos générées par une IA (on retient des principes, jamais des images).

**Classement** : `adopter`, `réserve`, `repère`, `éviter` (même sens que dans `01_REFERENCES_PROMPT_MOTION.md`).

## 1. Ce que cette passe ajoute

1. **Un seul objet qui ne coupe jamais** (R58) : c'est exactement ce que la fiche du clip 2 demande au point rouge. La référence montre que ça tient 15 s sans lasser **si chaque état a un sens** et si l'objet change de *fonction*, pas seulement de forme.
2. **Le point comme ponctuation de marque** (R60) : un mot en minuscules suivi d'un point de couleur, répété à chaque scène, suffit à faire une identité. Confirme M4.
3. **Des mots qui tournent en rond** (R59) : la rumination montrée par des mots en orbite. Une piste pour le clip 5 (« not your fault »), pas pour les autres.
4. **Une seule ligne qui porte tout** (R61) : un filet qui devient onde, pic, marche d'escalier. Confirme M5 / M8 et donne une variante : le filet qui **réagit** au mot dit.
5. Deux contre-exemples utiles (R62, R64) : le showreel qui empile dix styles, et l'appli de sous-titres dont nos sous-titres doivent justement se distinguer.

## 2. Les fiches

### R58. Morphing UI states loop (@demonugc) + Shape morphing (@twoclipping) : un objet, jamais de coupe
- **Liens :** https://prompt-motion.com/demonugc-4c5753 et https://prompt-motion.com/twoclipping-5cba86 · environ 15 s chacune, 16:9. Deux entrées sur la même idée ; je les regroupe.
- **Ce qu'on voit :** fond gris très clair, une pilule noire. Elle est un bouton « Generate », s'allonge en lecteur audio, s'ouvre en carte de lecture, se resserre en curseur de volume, devient un interrupteur, s'ouvre en carte de statistiques dont la courbe se trace, se referme en champ de recherche, puis en coche « Every frame is code », et redevient le bouton du début.
- **Le prompt (extraits) :** « One shape, never cut. » ; « Springs everywhere, a tiny overshoot at most » ; « The last frame is the first frame, so it loops » ; interdits : « bouncy easing, particle bursts, glows, gradients ».
- **Pourquoi ça marche :** l'œil n'a jamais à chercher où regarder ; chaque transformation garde un bord commun avec l'état précédent (la hauteur de la pilule, puis sa largeur), donc on lit une **continuité**, pas une suite d'effets.
- **Ce que ça change pour nous :**
  - Le point du clip 2 suit ce modèle : point → O de JOY → anneau → C de LACK → anneau seul → pouce bas → pouce haut vide → retour à sa place. **Règle ajoutée : à chaque transformation, une seule propriété de forme change à la fois** (remplissage, *ou* ouverture) ; position et taille peuvent bouger ensemble pendant un trajet (voir D1). La fiche 2 en change parfois deux en même temps (vider et ouvrir à 6,31 s) : le storyboard les décale de 80 ms (voir `05_STORYBOARD_PROTOTYPE_S02.md`).
  - La boucle « dernière image = première image » existe déjà en M4 ; R58 montre qu'elle vaut d'être tenue même quand ça coûte un peu de vérité de mise en page.
- **Classement :** `adopter` (principe), pas l'aspect (interface d'appli).

### R59. Overthinking motion study (@gizakdag) : des mots en orbite
- **Lien :** https://prompt-motion.com/gizakdag-cf4ae6 · 9:16.
- **Ce qu'on voit :** fond bleu nuit, un point minuscule (« one th… » tapé à côté), un cercle jaune se trace ; « what if » en serif italique orange ; puis des anneaux concentriques de mots (« what if », « should i », « too late ») qui tournent en sens contraires ; ensuite un collage psychédélique (tête de statue, fleurs, grilles, texte OVER / THINKING doublé, scintillements) ; fin calme : « *breathe.* » en serif italique au-dessus d'un médaillon.
- **Ce qui est bon :** l'ouverture (un point, puis un cercle) et la fin (un seul mot doux en italique, après le chaos). Le mouvement circulaire dit « ça tourne en boucle dans la tête » sans un mot d'explication.
- **Ce qui est à éviter :** tout le milieu. Collage dense, couleurs saturées, statue : c'est l'esthétique d'image générée que le brief interdit et que tu as reprochée à nos clips.
- **Pour nous :** une piste pour le **clip 5** seulement (« it's not your fault » : la culpabilité qui tourne). Variante possible, à valider avant d'entrer dans la fiche 5 : trois mots gris (« MY FAULT? », « TOO MUCH », « WEAK ») en anneau lent autour du point vide ; à « not your fault », l'anneau s'arrête et les mots tombent ; reste la phrase douce en Georgia italique. **Je ne l'ajoute pas à la fiche 5 sans ton accord** : elle met des mots qu'AJ ne dit pas (règle « rien d'inventé à l'écran »). Si on la garde, les mots doivent venir du clip.
- **Classement :** `repère` (structure ouverture / chaos / calme) ; l'aspect : `éviter`.

### R60. Supademo launch (@jhylee95) : le mot + son point de couleur
- **Lien :** https://prompt-motion.com/jhylee95-e1152f · 16:9.
- **Ce qu'on voit :** des mots en minuscules grasses, chacun suivi d'un **point bleu** : « guide. », « brand. », « embed. », « as a demo. », « demo agent. », « qualifies. ». Les mots entrent avec un flou de mouvement horizontal fort (un balayage), s'arrêtent net, et alternent avec des écrans d'interface. Fonds : noir, blanc, vert acide, bleu.
- **Pourquoi ça marche :** le point est la seule chose qui ne change jamais ; il signe chaque scène. Le spectateur l'attend à la fin de chaque mot.
- **Pour nous :**
  - Confirme M4 (point final) et l'idée de **signature** : notre point rouge, posé après le dernier mot de chaque clip, est la marque de la série sans être le logo de personne.
  - Le **flou de mouvement horizontal** est une bonne entrée pour un seul cas : le mot qui **remplace** un autre (clip 10, AGAINST → ADS ; clip 9, MUSICALLY → TIKTOK si on renonce à la réécriture lettre par lettre). Valeur cible : flou 24 px → 0 en 180 ms, `cubic-bezier(.23,1,.32,1)`, déplacement 80 px. Pas ailleurs : ce serait une troisième entrée de texte et M6 en a déjà deux.
  - À ne pas reprendre : les fonds de couleur qui changent à chaque mot (quatre fonds en 15 s).
- **Classement :** `adopter` (point-signature, flou de remplacement) ; fonds : `éviter`.

### R61. Oscilloscope style (@rneayan) : une ligne qui devient tout
- **Lien :** https://prompt-motion.com/rneayan-ea6129 · 16:9.
- **Ce qu'on voit :** écran noir, trace verte phosphorescente. Le texte (en coréen) s'écrit en traits lumineux ; sous lui, une seule ligne qui devient onde régulière, puis un **pic unique** isolé, puis une marche d'escalier, puis le contour d'un dirigeable. Un grand « 10 » en contour.
- **Pourquoi ça marche :** une seule ligne continue raconte tout ; elle **réagit** à ce qui est dit (calme, pic, marches).
- **Pour nous :**
  - Variante du filet M5 : **le filet réagit au mot**. Exemple, clip 7 (la récompense variable) : sous le mécanisme M9, le filet est plat ; chaque fois que le point tombe, un **pic unique** de 40 px se dessine et s'efface en 300 ms. Les pics arrivent à intervalles irréguliers, comme les récompenses. Ça montre l'irrégularité sans un mot.
  - Couleur : notre blanc cassé, pas de vert, pas de lueur (la lueur est sur la liste négative).
- **Classement :** `adopter` (filet réactif, clip 7 seulement) ; aspect phosphore : `éviter`.

### R62. Code-only motion reel (@johnsavage-ai) : dix styles, aucune voix
- **Lien :** https://prompt-motion.com/johnsavage-ai-b091c0 · 16:9.
- **Ce qu'on voit :** un point blanc sur noir ; « MOTION *design* » (grotesque noire très grasse + serif italique, sur fond orange) ; un objet chromé ; un disque noir sur crème ; un motif de croix et de triangles ; un tourbillon de particules ; un fond bleu traversé d'une ligne ; des barres de compétences ; un disque vinyle entouré de rayons ; « CLAUDE. » avec un point orange.
- **Ce qui est bon :** le couple grotesque grasse + serif italique en une ligne (« MOTION *design* ») : notre M6 en un seul plan.
- **Ce qui ne va pas :** dix directions en 15 s. C'est l'effet « démonstration d'outil » que tu as reproché à nos clips : chaque plan est correct, l'ensemble n'a pas d'auteur.
- **Classement :** `repère` (le couple typographique) ; l'ensemble : `éviter`.

### R63. Motion is all timing (@blue-clarity) : montrer la courbe
- **Lien :** https://prompt-motion.com/blue-clarity-ef56d0 · 16:9.
- **Ce qu'on voit :** un petit graphe de courbe d'accélération en coin d'écran, un disque orange qui suit la courbe ; « MOTION / IS ALL / TIMING » en capitales condensées, la deuxième ligne en contour ; un carré qui tourne ; une forme qui ondule ; une explosion de particules ; une sphère de points ; une mosaïque de démonstrations de courbes ; carte finale « CLAUDE » soulignée.
- **Ce qui est bon :** la ligne en contour au milieu d'une pile de capitales pleines : une hiérarchie sans couleur. Utilisable pour **un** mot rapporté dans le bandeau, si Georgia italique ne passe pas en essai.
- **Ce qui ne va pas :** particules, sphère, mosaïque : liste négative.
- **Classement :** `réserve` (capitale en contour) ; le reste : `éviter`.

### R64. Matra caption app (@gautam-mer1) : la vidéo de sous-titres que nous ne devons pas ressembler
- **Lien :** https://prompt-motion.com/gautam-mer1-2ae354 · 9:16, la seule de la passe avec une vraie personne filmée.
- **Ce qu'on voit :** « Introducing » sur noir, un téléphone, puis une femme qui parle face caméra avec des sous-titres dont le mot dit est surligné dans une **pilule violette** ; titres en deux lignes (blanc, puis dégradé violet-orange) : « Captions that write themselves. », « Every word, right on time. », « 32 looks. One tap. » ; une frise de mots sous la forme d'onde ; grille de six styles ; logo final.
- **Pourquoi c'est utile :** c'est le **style par défaut** des applis de sous-titres. Le spectateur jeune le reconnaît : ce qui lui ressemble passe pour « fait en un clic ».
- **Contrôle pour nos clips :**
  - Nos sous-titres (Segoe UI Black, mot actif coloré) restent, mais **jamais dans une pilule** et jamais en dégradé.
  - Le mot rouge des sous-titres et le rouge du point ne doivent jamais être à l'écran en même temps sur deux éléments différents (sinon on retombe sur « tout est surligné »). Règle déjà écrite (un seul rouge) ; R64 montre pourquoi elle compte.
- **Classement :** `éviter` (gabarit), utile comme **contrôle négatif**.

## 3. Mises à jour proposées pour la direction (à valider, rien n'est appliqué)

Ces points complètent `02_DIRECTION_VISUELLE.md` sans le modifier. Si tu les acceptes, ils entrent dans une version 2 de la direction.

| # | Proposition | Vient de | Clips |
|---|---|---|---|
| D1 | Une seule propriété de **forme** change à la fois quand le point se transforme (remplissage, puis ouverture), 80 ms d'écart. Exception : position et taille changent ensemble pendant un trajet M2 (l'œil lit un seul mouvement, l'objet qui s'approche) | R58 | tous |
| D2 | Épaisseur de l'anneau **proportionnelle** au diamètre : 12 % (28 px → 3,5 px arrondi à 4 ; 118 px → 14 px). Corrige l'écart entre M3 (5 px) et la fiche 2 (14 px) | relecture | tous |
| D3 | Entrée « remplacement » : flou horizontal 24 px → 0, 180 ms, 80 px de déplacement, réservée au mot qui en remplace un autre | R60 | 9, 10 |
| D4 | Filet réactif : un pic de 40 px qui se dessine et s'efface (300 ms) quand le point tombe | R61 | 7 |
| D5 | Le point final est une **signature de série** : même taille (28 px), même position relative (après le dernier mot, sur la ligne de base), dans les dix clips. **Une exception voulue : le clip 2** finit sur l'anneau vide, à l'endroit où le point est né ; c'est l'absence de signature qui fait la chute | R60 | tous sauf 2 |
| D6 | Contrôle négatif « appli de sous-titres » ajouté aux quatre tests : pas de pilule autour d'un mot, pas de dégradé, pas deux rouges en même temps | R64 | tous |

## 4. Liste négative, complétée

S'ajoutent à la liste de `01_REFERENCES_PROMPT_MOTION.md` : collage psychédélique et tête de statue (R59) ; dix styles dans un même clip (R62) ; sphère et explosion de particules (R63) ; mot surligné dans une pilule colorée, titre en dégradé (R64) ; fond qui change de couleur à chaque mot (R60) ; lueur phosphorescente (R61).
