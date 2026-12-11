# Fiche de production Style 2 : clip 2, « Le bouton like »

## En-tête

| | |
|---|---|
| Clip | 2, « Le bouton like », identifiant `s02s2` |
| Carte de départ | `cartes/s02_v7.yaml` : **montage gardé à l'identique** (même source, mêmes `retirer`). |
| Nouvelle carte | `cartes/s02_s2.yaml`, `histoire: dossier_s02` ; ligne 8 (« it optimizes for that psychology ») : `fx: {type: derriere, mot: PSYCHOLOGY}` pour le mot derrière la tête (une fois) |
| Durée | 26,74 s |
| Structure | accroche 0-1,77 · mise en place 1,89-6,95 · montée 7,07-20,73 · pause 20,73-20,83 · révélation 20,83-23,59 · clôture 23,71-26,74 |
| Mondes | Studio, **Écran** (téléphone générique, puis grille de pubs), Réel (une image de joie), Dossier (la balance) |
| Transitions (4 types) | plongée dans l'écran · zoom arrière révélateur · glissement de feuille · coupe sur le mot |
| Image signature | la case de pub fissurée, avec le cœur vide dedans et le point rouge |
| Pièces | **P9 téléphone générique** (à construire une fois, réutilisable pour les clips 9, 10 et N1), P10 boucle, balance, pouce, P3 (fissure), mot derrière la tête |
| Bibliothèque des 16 (reprises) | `phone_mockup` + `ui_world` : base de P9 (S1-S3, S6-S8, S10) · `zoom_through` : plongée dans l'écran (S3) · `pull_back_reveal` : zoom arrière (S6) · `green_screen` : AJ détouré devant la balance (S4) · option `couch_wall` : PSYCHOLOGY peint sur les lattes du mur (S9) |

### Images à acquérir (rien n'est téléchargé sans ton accord)

| Code | Quoi | Où et comment | Licence | Refuser si | Repli |
|---|---|---|---|---|---|
| **C1** | 1,3 s d'un jeune adulte qui rit en regardant son téléphone, lumière chaude, intérieur, écran **non visible** | Pexels ou Pixabay, requêtes « young woman laughing looking at phone », « man smiling at smartphone evening » ; vidéo, verticale si possible | licence Pexels ou Pixabay | écran lisible, logo sur le dos du téléphone, personne d'apparence mineure, filigrane | Écran : six cœurs rouges qui montent sur la carte du téléphone (pas d'image réelle) |

Le reste du clip (téléphone, carte de publication, fil, grille de pubs) est **dessiné en code**, sans aucune marque.

### Sons (fichiers existants)

Toucher : `ui_click_a.wav` (−26 dB) · cœur qui se remplit : `pop_bubble.wav` (−28 dB) · cœurs qui montent : `ui_pluck.wav` (−30 dB) · plongée dans l'écran : `whoosh_soft.wav` (−26 dB) · zoom arrière : `whoosh_reverse.wav` (−26 dB) · pouce qui se retourne : `ui_swipe_out.wav` (−26 dB) · réticule qui accroche : `ui_select_a.wav` (−26 dB) · fissure : `crunch_hit.wav` (−20 dB) · point final : `tink_glass.wav` (−24 dB).

### Décisions à valider

- **D-S02-1** : le pouce levé et le pouce baissé sont dessinés en trait simple (crème), sans reprendre l'icône d'aucune appli. D'accord ?
- **D-S02-2** : on garde le cœur (et non le pouce) comme bouton « like » du téléphone, parce qu'il est générique à toutes les applis. D'accord ?

### La pièce P9 (spécification commune, à construire une fois)

Base : `pro.phone` et `pro.ui_card` de Juvon (animations `phone_mockup` et `ui_world`), **sans** l'heure « 9:41 », la barre d'état ni l'îlot, qui évoquent une marque. Téléphone noir mat 520 × 1060 px, coins 64 px, bord 10 px `#1A1D20`, aucun bouton, aucune encoche de marque, aucun logo. Écran `#111316`. **Carte de publication** : bloc image gris `#2A2E33` 460 × 460 px, deux barres de texte grises (14 px) dessous, rangée d'actions avec un **cœur** (contour crème 4 px, 44 px ; plein : rouge signal). **Fil** : cartes de 460 × 300 px (bloc gris + deux barres), espacées de 24 px. **Grille de pubs** : 3 × 4 cases de 300 × 300 px, gris `#2A2E33`, chacune avec une barre. **Toucher** : point crème Ø 36 px à 60 % d'opacité, ripple qui s'élargit (Ø 36 → 110 px, 300 ms). **Incrustation d'AJ** : cercle Ø 300 px, bord crème 4 px, en haut à gauche (x 60, y 120), recadré sur son visage depuis le détourage. Aucun texte d'interface inventé : uniquement des barres grises et les mots dits.

---

## Séquences

### S1 · 0,05 → 1,77 s · Accroche

| Champ | Contenu |
|---|---|
| 1. Timestamp | 0,05-1,77 s ; source 2062,7-2064,4 s ; guy 0,57 · invented 1,01 · like 1,37 · button 1,53 |
| 2. Paroles | « I was talking to the guy that invented the like button » |
| 3. Objectif narratif | Créer la curiosité : il a parlé à l'inventeur de ce bouton que tout le monde touche. |
| 4. Émotion | curiosité |
| 5. Visuel principal | **Studio** (zoom à paliers de la carte) ; à « invented », le téléphone monte à côté d'AJ |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P9** à l'échelle 0,62, entre par le bas à droite (420 ms) et se pose à côté d'AJ ; carte de publication avec le cœur en contour ; à « like », un toucher : ripple + le cœur se remplit de rouge (échelle 1 → 1,18 → 1, 260 ms) |
| 9. Référence | R67 *The Social Dilemma* (l'interface entre dans le cadre) ; R70 Sonner (une entrée franche, sans rebond) |
| 10. Caméra | carte v7 (le palier de zoom à 0,05 donne le mouvement avant 0,8 s) |
| 11. Transitions | entrée : image 0 ; sortie : coupe sur « and » (1,89) |
| 12. Sons | 1,37 `ui_click_a` · 1,45 `pop_bubble` |
| 13. Timing | téléphone 0,95 (420 ms, `cubic-bezier(.23,1,.32,1)`) · toucher 1,37 · cœur 1,41 |
| 14. Composition | téléphone x 600-922, y 840-1497 (échelle 0,62), sans couvrir le visage ; sous-titres affichés au-dessus du téléphone (y 1200 → x décalé à gauche, 72-560) |
| 15. Justification | Tout le clip parle de ce bouton : on le montre et on le touche à l'instant où il est nommé. Le visage d'AJ reste plein pour l'accroche. |

### S2 · 1,89 → 4,65 s · Mise en place (la promesse)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 1,89-4,67 s ; source 2064,9-2067,7 s ; meant 2,63 · joy 3,41 · happiness 4,23 |
| 2. Paroles | « and he was like, we meant for this to be joy, like, and happiness » |
| 3. Objectif narratif | La promesse d'origine : de la joie. |
| 4. Émotion | chaleur |
| 5. Visuel principal | **Studio** de 1,89 à 3,41 (parole rapportée dans le bandeau), puis **Réel** C1 de 3,41 à 4,65 |
| 6. Image illustrative | C1 (jeune adulte qui rit devant son téléphone) |
| 7. Source ou recherche | voir l'en-tête ; étalonnage chaud conservé (seule image chaude du clip) |
| 8. Motion graphic | dans le bandeau : « we meant for this to be » en Georgia gras italique 64 px crème (à 2,45) ; sur C1 : « JOY » en Georgia gras italique 140 px crème en haut ; à « happiness », six cœurs rouges (Ø 18 à 30 px) montent en bas à droite de l'image, décalés de 110 ms |
| 9. Référence | R45 (ton doux : serif italique) ; R12 (alternance personne / image) |
| 10. Caméra | studio : carte ; C1 : poussée de 4 % |
| 11. Transitions | coupe sur « joy » (3,41) vers C1 ; retour au studio par une coupe sur « he's » (4,65) |
| 12. Sons | 4,23 trois `ui_pluck` espacés de 110 ms (−30 dB) |
| 13. Timing | serif 2,45 (300 ms, fondu flou) · JOY 3,41 · cœurs 4,23 → 4,90 |
| 14. Composition | texte du bandeau y 200-300 ; JOY y 260 ; cœurs x 760-980, y 1300 → 900 ; sous-titres masqués sur C1, affichés au studio |
| 15. Justification | La joie est une émotion humaine : une vraie personne la montre mieux qu'un symbole. C'est la seule image chaude du clip, ce qui rendra la suite (le manque) plus froide. |

### S3 · 4,65 → 7,07 s · Mise en place (le retournement)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 4,65-6,95 s ; source 2068,3-2070,6 s ; but 5,07 · realized 5,71 · lack 6,35 · likes 6,67 |
| 2. Paroles | « he's like, but we realized that the lack of likes » |
| 3. Objectif narratif | Le retournement : c'est l'absence de likes qui compte. |
| 4. Émotion | malaise |
| 5. Visuel principal | **Studio** de 4,65 à 5,50, puis **Écran** plein cadre de 5,50 à 7,07 avec AJ en incrustation ronde |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **plongée dans l'écran** à 5,50 ; la carte de publication remplit le cadre (téléphone à l'échelle 1,7) ; à « lack », le cœur rouge se vide (remplissage 1 → 0, 300 ms) et toute l'interface passe au gris (désaturation 80 %, 400 ms) |
| 9. Référence | R58 (un objet change d'état, sans coupe) ; R67 |
| 10. Caméra | la plongée en tient lieu |
| 11. Transitions | entrée : **plongée dans l'écran** (450 ms, zoom ×1,8 + flou 6 px) à 5,50 ; sortie : glissement de feuille à 7,07 |
| 12. Sons | 5,50 `whoosh_soft` |
| 13. Timing | plongée 5,50-5,95 · vidage du cœur 6,35 · gris 6,40 |
| 14. Composition | téléphone centré, cadre rempli ; incrustation ronde x 60, y 120 ; sous-titres affichés en bas (y 1500) |
| 15. Justification | « The lack of likes » se voit sur l'objet du début : le même cœur, vide. Le passage au gris prépare le malaise de la suite. |

### S4 · 7,07 → 10,19 s · Montée (plus fort)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 7,07-10,19 s ; source 2070,9-2074,0 s ; feel 8,31 · stronger 8,77 · having 9,49 · likes 9,93 |
| 2. Paroles | « actually made people feel stronger than having the likes » |
| 3. Objectif narratif | Comprendre que le manque pèse plus lourd que la récompense. |
| 4. Émotion | prise de conscience |
| 5. Visuel principal | **Dossier** : une balance sur la feuille crème ; AJ détouré en bas à droite |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | balance dessinée au trait encre 6 px : fléau de 640 px sur un pied ; plateau gauche : cœur rouge plein (64 px) ; plateau droit : cœur en contour, vide ; à « stronger », le fléau penche vers le cœur vide (+12°, amorti en 600 ms, un seul dépassement de 2°) et « STRONGER » (Bahnschrift 72 px encre) apparaît au-dessus du plateau droit ; à « having », « HAVING THE LIKES » (Consolas 40 px) sous le plateau gauche |
| 9. Référence | R68 (rendre physique l'abstrait) ; R05 (comparaison) |
| 10. Caméra | aucune |
| 11. Transitions | entrée : glissement de feuille à 7,07 ; sortie : la feuille sort à 10,25 |
| 12. Sons | 7,07 `ui_swipe_in` · 8,77 `hit_soft` (−24 dB) |
| 13. Timing | balance posée à 7,10 (380 ms) · bascule à 8,77 · STRONGER 8,81 · étiquette 9,45 |
| 14. Composition | balance centrée x 540, fléau y 620 ; AJ détouré x 600-1080, y 1150-1920 ; sous-titres masqués |
| 15. Justification | « Plus fort que » est une comparaison de poids : une balance la rend évidente. Le cœur vide qui l'emporte est l'image la plus mémorable du clip. |

### S5 · 10,31 → 14,19 s · Montée (le pouce baissé)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 10,31-14,19 s ; source 2075,2-2079,1 s ; tool 11,01 · thumbs 11,85 · down 12,09 · not 13,33 · up 14,09 |
| 2. Paroles | « so it was actually a tool to do, like, thumbs down is really what it is for, not having the thumbs up » |
| 3. Objectif narratif | Le vrai usage : faire ressentir le pouce baissé. |
| 4. Émotion | amertume |
| 5. Visuel principal | **Studio** (plan moyen) ; un pouce dans le bandeau |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | pouce levé dessiné au trait crème 6 px (140 px de haut), à x 540, y 230 ; à « down », il pivote de 180° (380 ms, `cubic-bezier(.77,0,.175,1)`) et devient rouge ; à « not », un pouce levé fantôme (gris, 40 %) apparaît à sa gauche ; à « up », un trait fin le barre |
| 9. Référence | R58 (un objet, un changement) |
| 10. Caméra | carte (plan moyen) |
| 11. Transitions | coupe à l'entrée et à la sortie |
| 12. Sons | 12,09 `ui_swipe_out` |
| 13. Timing | pouce 10,97 · rotation 12,05 · fantôme 13,29 · trait 14,09 (300 ms) |
| 14. Composition | pouces au-dessus de la tête (y < 330) ; sous-titres affichés |
| 15. Justification | La phrase est longue et répétitive : un seul geste (le pouce qui se retourne) la résume, et le visage reste plein pendant presque 4 s pour reposer l'œil avant la suite. |

### S6 · 14,31 → 17,45 s · Montée (le modèle publicitaire)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 14,31-17,45 s ; source 2081,4-2084,5 s ; advertising 15,57 · model 15,99 · certainty 16,57 · behavior 17,05 |
| 2. Paroles | « and then they also realized that the advertising model wanted certainty on behavior » |
| 3. Objectif narratif | Révéler le système derrière le bouton : la publicité veut prévoir le comportement. |
| 4. Émotion | froideur |
| 5. Visuel principal | **Studio** de 14,31 à 15,57, puis **Écran** : le téléphone recule et devient une case d'une grille de pubs |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | à 15,57 : le téléphone (carte grise, cœur vide) apparaît plein cadre puis **zoom arrière** (600 ms) jusqu'à n'être qu'une case d'une grille 3 × 4 ; « ADVERTISING MODEL » (Bahnschrift 72 px crème) tapé en haut ; à « certainty », un **réticule rouge** (cercle 120 px, quatre traits) se pose sur une case (250 ms) ; à « behavior », un point crème (le toucher) apparaît dans la case visée |
| 9. Référence | R67 ; R68 Apple « Data Auction » (ironie froide, le système rendu visible) ; plan type `zoom-out-workspace-reveal` |
| 10. Caméra | le zoom arrière en tient lieu |
| 11. Transitions | entrée : coupe sur « advertising » ; **zoom arrière révélateur** dans l'écran ; sortie : coupe sur « and » (17,57) |
| 12. Sons | 15,57 `whoosh_reverse` · 16,57 `ui_select_a` |
| 13. Timing | zoom arrière 15,57-16,17 · texte tapé 15,57 · réticule 16,57 · toucher 17,05 |
| 14. Composition | grille x 60-1020, y 380-1620 ; incrustation ronde d'AJ ; sous-titres masqués |
| 15. Justification | Le zoom arrière montre en une image que « notre » téléphone n'est qu'une case d'un marché. Le réticule rend littéral « certainty on behavior ». |

### S7 et S8 · 17,57 → 22,11 s · Montée et révélation (le titre négatif)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 17,57-22,11 s ; source 2085,1-2091,2 s ; negative 17,91 · negative 18,93 · click 19,29 · headlines 19,93 · clickbait 20,83 · works 21,61 · better 21,85 |
| 2. Paroles | « and negative certainty and negative click, like headlines or whatever / clickbait actually works better » |
| 3. Objectif narratif | Le négatif fait cliquer, donc il gagne la place. |
| 4. Émotion | malaise, puis évidence |
| 5. Visuel principal | **Écran** : un fil de cartes qui défile ; AJ en incrustation ronde |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P9 fil** : 7 cartes défilent vers le haut (départ à 1 200 px/s, ralentissement en 900 ms) ; à chaque « negative », une carte reçoit un bord gauche rouge 8 px et une étiquette « NEGATIVE » (Bahnschrift 36 px, contour rouge) ; quand la seconde devient rouge, le bord et l'étiquette de la première passent au gris (un seul rouge à l'écran) ; à « click », un toucher sur la seconde ; à « headlines », « HEADLINES » tapé en haut à gauche ; pause de 0,1 s (20,73-20,83) sans mouvement ; à « clickbait », la carte touchée **remonte en tête du fil** (350 ms) et « CLICKBAIT » est tapé ; à « works better », elle grandit à 1,15 et les autres s'assombrissent de 50 % |
| 9. Référence | R67 (le fil) ; R43 (le mécanisme fonctionne sous les yeux) |
| 10. Caméra | aucune |
| 11. Transitions | entrée : coupe ; sortie : coupe sur « it » (22,23) |
| 12. Sons | 19,29 `ui_click_a` · 20,83 `ui_click_a` + `whoosh_soft` (−30 dB) · aucun son pendant la pause |
| 13. Timing | défilement 17,57-18,47 · étiquettes 17,91 et 18,93 (200 ms) · toucher 19,29 · HEADLINES 19,93 · remontée 20,83 · agrandissement 21,61 |
| 14. Composition | fil plein cadre ; incrustation ronde ; sous-titres masqués (le fil et les étiquettes portent les mots-clés ; le reste est dit) |
| 15. Justification | Le spectateur reconnaît son propre fil : le mécanisme devient personnel. La remontée de la carte rend « works better » visible sans chiffre inventé. |

### S9 · 22,23 → 23,59 s · Révélation (la psychologie)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 22,23-23,59 s ; source 2093,2-2094,6 s ; optimizes 22,39 · psychology 23,13 |
| 2. Paroles | « it optimizes for that psychology » |
| 3. Objectif narratif | Nommer la cible : notre psychologie. |
| 4. Émotion | lucidité |
| 5. Visuel principal | **Studio** (gros plan `punch`) ; mot derrière la tête |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | à « optimizes », une flèche circulaire crème (trait 5 px, rayon 220 px) commence à tourner au-dessus de la tête ; à « psychology », **« PSYCHOLOGY »** apparaît derrière la tête (crème, mot d'affiche du moteur), la flèche en fait deux fois le tour (1,1 s) |
| 9. Référence | R33 Ref 1 (mot derrière la tête) ; R43 (la boucle tourne) |
| 10. Caméra | `punch` (carte) |
| 11. Transitions | coupe à l'entrée et à la sortie |
| 12. Sons | 23,13 `hit_soft` (−24 dB) |
| 13. Timing | flèche 22,39 → 23,59 · mot 23,09 |
| 14. Composition | mot derrière la tête (position du moteur) ; sous-titres affichés |
| 15. Justification | C'est le titre du moment, donc la seule utilisation du mot derrière la tête dans ce clip. La flèche qui tourne dit « optimiser en boucle » sans un mot de plus. |

### S10 · 23,71 → 26,74 s · Clôture (le modèle cassé)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 23,71-25,67 s puis la queue jusqu'à 26,74 ; source 2095,1-2097,2 s ; advertising 24,15 · model 24,57 · broken 25,07 · part 25,41 |
| 2. Paroles | « so I think the advertising model is the broken part » |
| 3. Objectif narratif | Le verdict d'AJ : ce n'est pas le bouton, c'est le modèle publicitaire. |
| 4. Émotion | clarté |
| 5. Visuel principal | **Écran** : la grille de pubs revient (rappel de S6) ; AJ en incrustation ronde **agrandie** (Ø 360 px) |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | à « advertising », la grille réapparaît avec « ADVERTISING MODEL » ; à « broken », la case centrale **se fissure** : 6 traits de fissure crème (2 px) se dessinent depuis un point (250 ms), les morceaux se décalent de 4 à 8 px avec une légère rotation, secousse de 6 px ; à « part », le cœur vide de S3 apparaît dans la case fissurée ; à 25,90, un point rouge Ø 30 px se pose à côté du cœur |
| 9. Référence | catalogue `css-destruction` (version légère, sans débris qui tombent) ; rappel de l'ouverture |
| 10. Caméra | aucune ; tenue jusqu'à la fin |
| 11. Transitions | entrée : coupe sur « advertising » (24,15) ; fin : coupe nette à 26,74 |
| 12. Sons | 25,07 `crunch_hit` · 25,90 `tink_glass` |
| 13. Timing | grille 24,15 (300 ms) · fissure 25,07 · cœur 25,41 · point 25,90 |
| 14. Composition | grille x 60-1020, y 380-1620 ; incrustation ronde Ø 360 x 40, y 100 ; sous-titres affichés |
| 15. Justification | La conclusion désigne un coupable abstrait : on le rend visible (la grille) et on le casse au mot « broken ». Le cœur vide dans la case fissurée relie la fin au début du clip (le bouton) et sert de couverture. |

---

## Contrôle propre à ce clip

- Visage plein (studio) ≈ 10,3 s (39 %) ; sans AJ à l'image : C1 seulement (1,2 s) ; ailleurs, AJ reste présent (à côté du téléphone, détouré ou en incrustation ronde).
- Transitions : 4 types. Un seul mot derrière la tête (PSYCHOLOGY).
- Aucun texte d'interface inventé : barres grises seulement ; mots affichés = mots dits (JOY, STRONGER, HAVING THE LIKES, ADVERTISING MODEL, NEGATIVE, HEADLINES, CLICKBAIT, PSYCHOLOGY).
- Rouge : un élément à la fois (cœur plein, puis pouce baissé, puis réticule, puis bords « negative », puis point final).
