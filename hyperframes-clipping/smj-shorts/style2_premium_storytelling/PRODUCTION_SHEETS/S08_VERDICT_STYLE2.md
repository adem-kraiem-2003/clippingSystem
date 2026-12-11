# Fiche de production Style 2 : clip 8, « Le premier verdict »

## En-tête

| | |
|---|---|
| Clip | 8, « Le premier verdict », identifiant `s08s2` |
| Carte de départ | `cartes/s08_v8.yaml` : **montage gardé à l'identique** (même source 702,96-736,00, mêmes `retirer`, ouverture 717,52-719,88). Les douze lignes de la v8 servent de découpage. |
| Nouvelle carte | `cartes/s08_s2.yaml`, `histoire: dossier_s08` ; `affiche: {mot: LOST, couleur: rouge, depuis: lost, sortie: ligne}` gardée (mot derrière la tête, une seule fois) |
| Durée | 23,65 s |
| Structure | accroche 0-2,29 · mise en place 2,41-9,61 · montée 9,73-17,59 · pause 17,59 (coupe sèche, 0,2 s sans graphisme) · révélation 17,57-22,33 · clôture 22,49-23,65 |
| Mondes | Studio, Réel (tribunal, carte), Dossier (accord tenu secret, registre des dommages) |
| Transitions (4 types) | coup de fouet (changement de lieu) · iris depuis l'épingle (retour au studio) · glissement de feuille (pièce) · coupe sur le mot |
| Image signature | LOST rouge derrière la tête d'AJ |
| Pièces | P3 tampon, P4 censure, P5 compteur, P6 barre de répartition, P7 carte et épingle, P1 page, mot derrière la tête |
| Bibliothèque des 16 (reprises) | `chart_grow` : compteurs et barre (S7, S9) · `doodle_boil` : soulignement de « punish » (S8) · `broll` ou `broll_top_half` : façade B1 (S2) · `green_screen` : AJ détouré devant la page (S5, S7) |

### Images à acquérir (rien n'est téléchargé sans ton accord)

| Code | Quoi | Où et comment | Licence | Refuser si | Repli |
|---|---|---|---|---|---|
| **B1** | 1,3 s de façade de palais de justice américain (marches, colonnes), plan fixe ou léger travelling | Pexels ou Pixabay, requêtes « courthouse steps columns », « court building exterior USA » | licence Pexels ou Pixabay | nom de tribunal lisible (cela laisserait croire que c'est celui de LA), sceau en gros plan, personne identifiable, filigrane | Dossier : le mot « TRIALS » tapé sur une page |
| **B2** | contour des États-Unis (États seuls), une couleur | Wikimedia Commons, « Blank US Map (states only).svg » | domaine public : à vérifier sur la page du fichier | — | contour de la Californie seul, dessiné en code (polygone simplifié) |

### Sons (fichiers existants)

Coup de fouet : `lhm-shorts/assets/sfx_web/swoosh_fast.wav` (−24 dB) · compteur : `ui_count_a.wav` (−26 dB) · épingle : `ui_pluck.wav` (−24 dB) · tampon : `hit_punch_medium.wav` (−18 dB) · LOST : `impact_boom.wav` (−20 dB) · censure : `ui_switch.wav` (−26 dB) · flèche contre le mur : `hit_plate.wav` (−22 dB) · point final : `tink_glass.wav` (−24 dB). Fichiers « faah » interdits.

### Décisions à valider

- **D-S08-1** : le « Wow » final est-il dit par l'hôte ? Si oui, le dernier plan passe sur l'hôte (`cadre: host`, réaction réelle) ; sinon on reste sur AJ. À vérifier à l'oreille et à l'image (source 735,8 s).
- **D-S08-2** : la barre des dommages montre **6 = 3 + 3**, et « another $3 million » est la **seconde moitié** (la punitive), jamais un troisième bloc (il ne faut pas laisser croire à 9 millions).

---

## Séquences

### S1 · 0,05 → 2,29 s · Accroche

| Champ | Contenu |
|---|---|
| 1. Timestamp | 0,05-2,29 s ; source 717,5-719,9 s ; youtube 0,05 · meta 0,79 · went 1,23 · court 1,49 · lost 1,89 |
| 2. Paroles | « youtube and meta went to court and lost » |
| 3. Objectif narratif | Le fait le plus fort dès la première seconde : deux géants ont perdu. |
| 4. Émotion | surprise |
| 5. Visuel principal | **Studio** (gros plan, `punch` 3) ; deux noms dans le bandeau ; LOST derrière la tête |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | « YOUTUBE » (à gauche) et « META » (à droite) en Bahnschrift 96 px crème, texte simple sans couleur de marque, posés sur un filet crème 3 px ; à « went », ils glissent l'un vers l'autre ; à « court », un **P3 tampon** « COURT » (70 px, crème, cadre 7 px) s'abat au-dessus d'eux ; 0,2 s avant « lost », les deux noms s'effondrent (chute de 110 px + rotation ±6°, 160 ms) ; à « lost », **LOST rouge derrière la tête** (carte `affiche`) + éclair rouge de 2 images à 35 % |
| 9. Référence | R66 Saul Bass (deux formes pressées puis brisées : le procès) ; prototype v8 (validé techniquement) |
| 10. Caméra | `punch` 3 (carte v8) ; secousse 6 px sur 4 images à « court » et à « lost » |
| 11. Transitions | entrée : image 0 ; sortie : **coup de fouet vers la gauche** à 2,33 (220 ms, flou directionnel 24 px) |
| 12. Sons | 0,05 et 0,79 `ui_tick_a` (−30 dB) · 1,49 `hit_punch_medium` · 1,85 `impact_boom` |
| 13. Timing | noms à 0,01 et 0,75 (montée 260 ms) · glissement à 1,18 (380 ms) · tampon à 1,49 · chute à 1,69 · LOST à 1,85 |
| 14. Composition | filet y 306, x 72-1008 ; noms base y 288 ; tampon centré x 540, y 176 ; LOST derrière la tête (position du moteur) ; sous-titres affichés |
| 15. Justification | Le prototype v8 tenait déjà l'idée ; le Style 2 la garde parce qu'elle raconte le procès en 2 s : deux noms, un tribunal, un verdict. |

### S2 · 2,41 → 3,69 s · Mise en place (des procès)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 2,41-3,57 s (+ 0,12 s) ; source 703,0-704,2 s ; trials 3,15 |
| 2. Paroles | « and they started doing some trials » |
| 3. Objectif narratif | Passer du verdict à son contexte : ce sont des procès, et il y en a plusieurs. |
| 4. Émotion | curiosité |
| 5. Visuel principal | **Réel** : façade de palais de justice (B1) |
| 6. Image illustrative | B1 |
| 7. Source ou recherche | voir l'en-tête ; étalonnage −15 % de saturation, noirs relevés de 3 % |
| 8. Motion graphic | étiquette en bas à gauche : filet crème 2 px + « TRIALS » Bahnschrift 72 px tapé lettre à lettre à « trials » |
| 9. Référence | R10 (bloc de nom Vox) ; R15 (coup de fouet) |
| 10. Caméra | poussée de 4 % |
| 11. Transitions | entrée : coup de fouet ; sortie : coupe sur « one » (3,69) vers la carte |
| 12. Sons | 2,33 `swoosh_fast` |
| 13. Timing | image de 2,41 à 3,69 (1,28 s) ; étiquette à 3,11 |
| 14. Composition | étiquette x 72, y 1560 ; sous-titres affichés |
| 15. Justification | Une seule image de lieu, générique et courte, sans nom : elle dit « tribunal » sans prétendre être celui du procès. |

### S3 · 3,69 → 5,95 s · Mise en place (où)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 3,69-5,83 s ; source 705,3-707,5 s ; one 3,69 · happened 3,99 · months 4,77 · la 5,61 |
| 2. Paroles | « one just happened a few months ago in LA » |
| 3. Objectif narratif | Situer le procès : c'est récent, c'est à Los Angeles. |
| 4. Émotion | proximité |
| 5. Visuel principal | **Réel graphique** : carte des États-Unis qui zoome sur la Californie, épingle rouge sur LA |
| 6. Image illustrative | B2 |
| 7. Source ou recherche | voir l'en-tête ; trait crème 3 px sur noir, rendu en `<img>` |
| 8. Motion graphic | **P5 compteur** « 1 » (Bahnschrift 150 px, crème) en haut à gauche à « one », avec « JUST HAPPENED » (Consolas 40 px gris) dessous à « happened » et « A FEW MONTHS AGO » à « few » ; **P7** : la carte, d'abord entière, zoome sur le sud de la Californie (×3,2) de 4,40 à 5,50 ; à « la », une épingle rouge (goutte Ø 34 px) tombe de 40 px, avec « LA » Bahnschrift 72 px crème à sa droite |
| 9. Référence | R10 Vox (zoom de carte) |
| 10. Caméra | le zoom de la carte en tient lieu |
| 11. Transitions | entrée : coupe sur « one » ; sortie : **iris depuis l'épingle** à 5,90 (le cercle s'ouvre sur le studio, 400 ms) |
| 12. Sons | 3,69 `ui_count_a` · 5,61 `ui_pluck` |
| 13. Timing | compteur à 3,65 (450 ms) · zoom de 4,40 à 5,50 (`cubic-bezier(.77,0,.175,1)`) · épingle à 5,57 (220 ms) · iris à 5,90 |
| 14. Composition | carte centrée, largeur 980 px à l'échelle 1 ; position de LA : sur la côte sud de la Californie, à vérifier sur une image fixe avant le rendu ; compteur x 72, y 200-330 ; sous-titres affichés |
| 15. Justification | Le lieu est le seul détail concret de la phrase ; la carte le rend vrai en 2 s, sans inventer de date (on n'écrit que « a few months ago »). |

### S4 · 5,95 → 8,51 s · Mise en place (les autres)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 5,95-8,51 s ; source 711,8-714,4 s ; snapchat 5,95 · tick 7,07 · settled 7,77 · court 8,27 |
| 2. Paroles | « snapchat and tick tock actually settled before court » |
| 3. Objectif narratif | Deux autres ont préféré payer avant le procès. |
| 4. Émotion | soupçon |
| 5. Visuel principal | **Studio** (plan moyen) ; noms dans le bandeau |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | « SNAPCHAT » et « TIKTOK » (Bahnschrift 84 px crème, texte simple) l'un sous l'autre à gauche ; à « settled », un trait rouge 8 px barre chacun (120 ms d'écart) et un **P3 tampon** « SETTLED » crème (66 px, +3°) s'abat à droite ; « BEFORE COURT » en Consolas 40 px gris sous le tampon à « before » |
| 9. Référence | Raw Law (tampon) ; prototype v8 |
| 10. Caméra | carte (plan moyen) |
| 11. Transitions | entrée : iris (S3) ; sortie : glissement de feuille à 8,51 |
| 12. Sons | 7,77 `hit_punch_medium` (−20 dB) |
| 13. Timing | noms à 5,91 et 7,03 · traits à 7,77 · tampon à 7,85 · « BEFORE COURT » à 8,01 |
| 14. Composition | noms x 80, bases y 252 et 344 ; tampon centré x 760, y 232 ; sous-titres affichés |
| 15. Justification | « Settled » est un mot de jugement : un tampon. Les traits disent « hors du procès ». |

### S5 · 8,51 → 9,73 s · Mise en place (le secret)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 8,51-9,61 s (+ 0,12 s) ; source 715,6-716,7 s ; disclosed 9,13 |
| 2. Paroles | « so those aren't disclosed » |
| 3. Objectif narratif | On ne connaît pas les montants. |
| 4. Émotion | frustration retenue |
| 5. Visuel principal | **Dossier** : une page d'accord stylisée ; AJ détouré en bas à droite |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P1 page** (barres grises, aucun en-tête, aucun mot inventé) ; une barre de la page, plus épaisse, est recouverte par une **P4 barre de censure** noire à « disclosed » ; « AREN'T DISCLOSED » en Consolas 44 px encre sous la barre |
| 9. Référence | prototype v8 (censure) ; R69 |
| 10. Caméra | aucune |
| 11. Transitions | entrée : glissement de feuille à 8,51 ; sortie : la feuille sort à 9,70 |
| 12. Sons | 8,51 `ui_swipe_in` · 9,13 `ui_switch` |
| 13. Timing | page 8,51 (380 ms) · censure 9,13 (220 ms) · texte 9,17 |
| 14. Composition | page x 140-940, y 260-1220 ; sous-titres masqués |
| 15. Justification | Un secret se montre par ce qu'on cache. Aucun chiffre n'est écrit, parce qu'aucun n'est dit. |

### S6 · 9,73 → 12,45 s · Montée (le rappel)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 9,73-12,45 s ; source 717,2-720,6 s ; youtube 10,03 · meta 10,77 · court 11,47 · lost 11,87 |
| 2. Paroles | « and then youtube and meta went to court and lost and » |
| 3. Objectif narratif | Revenir au verdict, cette fois pour en donner le prix. |
| 4. Émotion | tension |
| 5. Visuel principal | **Studio** (plan moyen puis gros plan `punch` 2 à « lost ») |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | les deux noms **tombent** d'en haut et se posent avec un rebond de 12 px (variation de S1 : on ne refait pas le glissement) ; petit tampon « COURT » (60 px) à « court » ; à « lost », les noms s'effondrent ; « lost » rouge dans les sous-titres (`cles`) ; **pas** de mot derrière la tête (déjà utilisé) |
| 9. Référence | prototype v8 |
| 10. Caméra | `punch` 2 à 11,77 |
| 11. Transitions | entrée : la feuille sort ; sortie : glissement de feuille à 12,45 vers le registre |
| 12. Sons | 11,47 `hit_punch_medium` (−22 dB) · 11,87 `boom_low` (−24 dB) |
| 13. Timing | chutes à 9,99 et 10,73 (420 ms) · tampon 11,47 · effondrement 11,87 |
| 14. Composition | noms centrés côte à côte (x 270-510 et 570-760, base y 288) ; tampon y 168 ; sous-titres affichés |
| 15. Justification | Le rappel prépare le chiffre : même verdict, mais on va voir ce qu'il coûte. |

### S7 · 12,45 → 17,59 s · Montée (le prix)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 12,45-17,59 s ; source 720,7-725,9 s (avec la coupe 724,22-727,36) ; pay 12,83 · six 12,99 · three 13,61 · actual 14,43 · three 15,41 · because 16,07 · evidence 16,71 · bad 17,33 |
| 2. Paroles | « they had to pay six million, three million was for the actual damages, and then three million was because the evidence was so bad » |
| 3. Objectif narratif | Comprendre la répartition : moitié dommages, moitié parce que les preuves étaient accablantes. |
| 4. Émotion | compréhension, puis indignation sobre |
| 5. Visuel principal | **Dossier** plein cadre (« registre ») ; AJ détouré en bas à droite |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | feuille crème plein cadre ; ligne de registre (filet gris 3 px) à « pay » ; **P5** « 6 » (180 px encre) + « MILLION » (56 px gris) à « six » ; **P6** barre 936 × 56 px encre qui se remplit en même temps ; à la 1re « three », la barre se fend au centre (fente de 24 px) et le compteur de gauche passe à « 3 » ; « ACTUAL DAMAGES » (Consolas 46 px) tapé sous la moitié gauche à « actual » ; 2e « three » : « 3 » + « MILLION » au-dessus de la moitié droite ; à « because », une flèche fine part de la moitié droite vers son étiquette ; à « evidence », la moitié droite devient **rouge** et « THE EVIDENCE WAS SO BAD » se tape dessous ; à « bad », **P3 tampon** « BAD » crème sur la moitié rouge |
| 9. Référence | R43 (le schéma se construit sous les yeux) ; R69 (registre) ; prototype v8 (fenêtre) ; **base : `chart_grow`** (compteur `pro.digits` et barres `pro.chart`, recolorés encre et rouge signal, valeurs dites seulement) |
| 10. Caméra | aucune |
| 11. Transitions | entrée : glissement de feuille à 12,45 ; sortie : **coupe sèche** sur le studio à 17,57 |
| 12. Sons | 12,99 `ui_count_a` · 13,61 `ui_switch` (fente) · 15,41 `ui_count_a` · 17,33 `hit_punch_medium` · un silence de 17,40 à 17,57 |
| 13. Timing | compteur 12,95 (700 ms) · barre 12,99 (320 ms) · fente 13,61 (300 ms) · étiquette 14,39 · 2e compteur 15,37 · flèche 16,07 (320 ms) · rouge 16,67 (280 ms) · étiquette 16,71 · tampon 17,29 |
| 14. Composition | chiffres y 300-480 ; barre y 640 ; étiquettes y 760 ; AJ détouré x 600-1080, y 1150-1920 ; sous-titres masqués |
| 15. Justification | C'est l'explication du clip : le spectateur doit pouvoir la répéter. Une barre qui se fend en deux moitiés rend évident ce qu'une phrase rapide rend confus. Cette scène dure 5,1 s : AJ reste à l'image (détouré). |

### S8 · 17,57 → 19,25 s · Révélation (la parole du jury)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 17,57-19,25 s ; source 729,9-731,6 s ; want 18,33 · punish 18,55 · facebook 18,83 |
| 2. Paroles | « they were like, we want to punish facebook » |
| 3. Objectif narratif | La volonté de punir, dite comme les jurés l'ont voulue. |
| 4. Émotion | fermeté |
| 5. Visuel principal | **Studio** (gros plan, `punch` 3) |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | parole rapportée dans le bandeau : « we want to punish » en Georgia gras italique 80 px crème (fondu flou 300 ms à 18,13), « FACEBOOK » Bahnschrift 72 px crème à « facebook » ; trait de feutre rouge 6 px sous « punish » à 18,55 |
| 9. Référence | R45, R53 (voix rapportée) ; soulignement : `doodle_boil` (`pro.doodle_line`) |
| 10. Caméra | `punch` 3 à 17,57 |
| 11. Transitions | entrée : coupe sèche (après le silence) ; sortie : coupe |
| 12. Sons | 18,55 `ui_tick_b` |
| 13. Timing | serif 18,13 · trait 18,55 (350 ms) · FACEBOOK 18,79 |
| 14. Composition | texte au-dessus de la tête (y 200-320) ; ligne de sous-titres masquée (le bandeau la porte) |
| 15. Justification | Ce sont les mots des jurés rapportés par AJ : la serif italique les distingue des siens. Le visage revient pour la phrase la plus forte. |

### S9 · 19,37 → 20,57 s · Révélation (la moitié punitive)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 19,37-20,57 s ; source 732,2-733,4 s ; added 19,77 · $3 20,21 · million 20,39 |
| 2. Paroles | « and actually added another $3 million » |
| 3. Objectif narratif | Relier « punir » à la seconde moitié de la barre. |
| 4. Émotion | évidence |
| 5. Visuel principal | **Studio** (plan moyen) ; rappel de la barre en petit dans le bandeau |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | la barre de S7 revient en miniature (520 × 30 px) dans le bandeau : moitié gauche grise, **moitié droite rouge** ; à « added », un « + » crème 80 px apparaît devant la moitié rouge ; à « $3 », « $3 MILLION » (Bahnschrift 64 px crème) se pose au-dessus de la moitié rouge. Le total visible reste 3 + 3. |
| 9. Référence | rappel de S7 |
| 10. Caméra | carte (plan moyen) |
| 11. Transitions | entrée : coupe ; sortie : coupe |
| 12. Sons | 19,77 `ui_tick_a` · 20,21 `ui_count_a` (−28 dB) |
| 13. Timing | barre 19,37 (300 ms) · « + » 19,73 · montant 20,17 |
| 14. Composition | barre x 280-800, y 300 ; sous-titres affichés |
| 15. Justification | Évite l'erreur de lecture « 6 + 3 = 9 » : le « another » d'AJ désigne la seconde moitié. |

### S10 · 20,69 → 22,33 s · Révélation (dissuader)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 20,69-22,33 s ; source 733,7-735,4 s ; deter 21,17 · more 22,15 |
| 2. Paroles | « just to deter them from doing it more » |
| 3. Objectif narratif | Le but de la punition : arrêter le comportement. |
| 4. Émotion | soulagement ferme |
| 5. Visuel principal | **Studio** (gros plan `poussee` 2) |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | un mur vertical crème (12 × 150 px) apparaît à x 764 à « deter » − 0,1 ; une flèche crème (7 px, pointe 22 px) se trace de x 96 vers le mur et **bute** dessus (secousse 6 px) ; à « more », une seconde flèche, plus bas, bute à son tour |
| 9. Référence | R68 (rendre physique l'abstrait) ; prototype v8 |
| 10. Caméra | `poussee` 2 |
| 11. Transitions | entrée et sortie : coupe |
| 12. Sons | 21,47 `hit_plate` · 22,45 `hit_plate` (−26 dB) |
| 13. Timing | flèche 1 à 21,13 (320 ms, impact à 21,45) · flèche 2 à 22,11 (impact à 22,43) |
| 14. Composition | flèches à y 214 et 268 ; sous-titres affichés |
| 15. Justification | « Deter » est abstrait ; une flèche qui bute sur un mur se comprend sans lire. |

### S11 · 22,49 → 23,65 s · Clôture

| Champ | Contenu |
|---|---|
| 1. Timestamp | 22,49-22,65 s puis la queue jusqu'à 23,65 ; source 735,8 s |
| 2. Paroles | « Wow. » |
| 3. Objectif narratif | Laisser la réaction humaine conclure. |
| 4. Émotion | stupéfaction partagée |
| 5. Visuel principal | réaction de l'hôte si D-S08-1 = oui, sinon AJ |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | à 22,70, « LOST » rouge en petit (64 px) revient en haut à droite du bandeau (rappel de l'ouverture), puis un point rouge Ø 30 px se pose après le mot à 22,95 |
| 9. Référence | rappel de l'ouverture (Raw Law), R59 |
| 10. Caméra | aucune ; tenue jusqu'à la fin |
| 11. Transitions | coupe nette à 23,65 |
| 12. Sons | 22,95 `tink_glass` |
| 13. Timing | LOST 22,70 (260 ms) · point 22,95 (220 ms) |
| 14. Composition | « LOST » x 760-1000, y 150-210 ; sous-titres affichés (« Wow. ») |
| 15. Justification | La fin répond au début (LOST), le clip se boucle. La réaction de l'hôte est vraie : c'est la seule « émotion » qu'on s'autorise. |

---

## Contrôle propre à ce clip

- Sans AJ à l'image : 2,41-3,69 (1,3 s) et 3,69-5,95 (2,3 s), cumul 3,6 s. Dossier avec AJ détouré : 8,51-9,73 et 12,45-17,59.
- Transitions : 4 types (coup de fouet, iris, glissement, coupe).
- Un seul mot derrière la tête (LOST, S1). Jamais deux rouges à la fois : en S1, l'éclair rouge et LOST ne font qu'un événement ; en S7, la moitié rouge est seule en rouge.
- Chiffres affichés : 1, 6, 3, 3, $3, tous dits.
