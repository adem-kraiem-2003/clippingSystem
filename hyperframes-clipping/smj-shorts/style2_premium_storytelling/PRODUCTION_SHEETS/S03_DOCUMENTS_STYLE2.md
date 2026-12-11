# Fiche de production Style 2 : clip 3, « Leur propre matériel » (pilote)

## En-tête

| | |
|---|---|
| Clip | 3, « Leur propre matériel », identifiant `s03s2` |
| Carte de départ | `cartes/s03_v7.yaml` : **montage gardé à l'identique** (source, retirer, ouverture 2706,8-2709,5 s, tenir). Seules les clés visuelles des lignes changent. |
| Nouvelle carte | `cartes/s03_s2.yaml`, `histoire: dossier_s03` |
| Durée | 32,73 s |
| Structure | accroche 0-2,75 · mise en place 2,87-12,95 · montée 13,07-23,43 · pause 23,55-24,39 · révélation 24,39-27,87 · clôture 27,99-32,73 |
| Mondes | Dossier (ouverture, pièces), Réel (archive, tribunal, carte du monde), Studio |
| Transitions (4 types) | glissement de feuille (entrée d'une pièce) · mise au point (vers le passé) · iris depuis un objet (retour au présent) · coupe sur le mot (défaut) |
| Image signature | la page vide, sans texte, avec le seul point rouge final |
| Pièces | P1 page, P2 surligneur, P3 tampon, P7 carte (version monde), P8 frise, P11 image figée + feutre, P12 archive |
| Bibliothèque des 16 (reprises) | `green_screen` : AJ détouré devant la page (S1, S4, S8-S9, S11) · `doodle_boil` : trait de feutre sous « on purpose » (S7) · `broll` de `pro.py` : archive A1 et salle A2 (S3, S6) |

### Images à acquérir (rien n'est téléchargé sans ton accord)

| Code | Quoi | Où et comment | Licence | Refuser si | Repli |
|---|---|---|---|---|---|
| **A1** | 2,6 s de l'audition du 5 oct. 2021 au Sénat américain : la témoin (l'ancienne employée) assise à la table, plan large ou moyen | site officiel de la commission du Commerce du Sénat (commerce.senate.gov), page de l'audition « Protecting Kids Online: Testimony from a Facebook Whistleblower » ; prendre la vidéo officielle de la commission, **pas** la copie C-SPAN | œuvre du gouvernement fédéral américain (domaine public) : à vérifier sur la page | logo ou bandeau de chaîne incrusté, chevalet nominatif lisible en gros plan (AJ ne la nomme pas) | Dossier : badge d'employée dessiné (voir S3, repli) |
| **A2** | 1,3 s de salle d'audience vide, bancs en bois, travelling lent | Pexels ou Pixabay, requêtes « empty courtroom », « courtroom interior wooden benches », filtre vidéo, orientation verticale si possible | licence Pexels ou Pixabay (usage commercial, sans attribution) | sceau d'État lisible, personne identifiable, filigrane | Studio seul (on reste sur AJ) |
| **A3** | contour du monde sans frontières, une seule couleur | Wikimedia Commons, « BlankMap-World-noborders.svg » ou équivalent | domaine public : à vérifier sur la page du fichier | — | supprimer S5 (on garde la pile de pages qui s'envole) |

### Sons (fichiers existants dans `clipping-system/assets/sfx`)

Papier qui glisse : `ui_swipe_in.wav` (−24 dB) · frappe : `typewriter_keys.wav` (−26 dB, coupé à la durée de la frappe) · surligneur et feutre : `ui_tick_b.wav` (−28 dB) · tampon : `hit_punch_medium.wav` (−18 dB) · pulsations de la carte : `ui_tick_a.wav` (−28 dB) · coup de mise au point : `whoosh_reverse.wav` (−26 dB) · point final : `tink_glass.wav` (−24 dB). Tous au moins 9 dB sous la voix locale.

### Décisions à valider avant le montage

- **D-S03-1** : montrer l'ancienne employée (A1) alors qu'AJ ne la nomme pas ? Ma recommandation : oui, sans son nom, en plan large, 2,6 s ; c'est exact et c'est la personne dont il parle. Sinon, repli dessiné.
- **D-S03-2** : barrer en rouge la phrase « we didn't know » quand leur propre recherche apparaît (S9). Recommandation : oui, avec un trait fin ; c'est l'argument d'AJ, pas une moquerie.

---

## Séquences

### S1 · 0,05 → 2,75 s · Accroche

| Champ | Contenu |
|---|---|
| 1. Timestamp | 0,05-2,75 s ; source 2706,8-2709,5 s ; their 0,91 · own 1,17 · material 1,35 · court 2,47 |
| 2. Paroles | « you're literally reading their own material to them in court » |
| 3. Objectif narratif | Poser le paradoxe dès la première seconde : l'entreprise est confrontée à ses propres écrits. |
| 4. Émotion | stupeur calme |
| 5. Visuel principal | **Dossier** : une page déjà posée à l'image 0 ; AJ détouré en couleur en bas à droite. |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P1 page** 860 × 1100 px, crème `#F4F1EA`, ombre douce ; 9 barres grises de texte (hauteur 14 px, gris `#C9C3B6`, longueurs variées 520 à 760 px) au-dessus et en dessous ; trois lignes tapées en Bahnschrift gras condensé 72 px encre : « YOU'RE LITERALLY READING » / « THEIR OWN MATERIAL » / « TO THEM IN COURT ». **P2 surligneur** jaune derrière « THEIR OWN MATERIAL ». **P3 tampon** « IN COURT » 56 px, rouge, cadre 6 px, −3°, en bas à droite de la page. |
| 9. Référence | R69 Vox (surligneur, cadence 12 i/s) ; R33 Ref 1 (montrer littéralement) ; ouverture v7 du clip 3 (lignes qui s'empilent) |
| 10. Caméra | poussée lente de 4 % sur la page, de 0,05 à 2,75 s, linéaire |
| 11. Transitions | entrée : aucune (la page est là à l'image 0) ; sortie : **la feuille sort vers le bas** à 2,72 s (300 ms, `cubic-bezier(.55,0,1,.45)`), révélant le studio |
| 12. Sons | 0,21 `typewriter_keys` (jusqu'à 2,4) ; 1,35 `ui_tick_b` ; 2,47 `hit_punch_medium` |
| 13. Timing | ligne 1 tapée de 0,05 à 0,85 (35 ms par lettre) · ligne 2 dès 0,91 · surligneur de 1,35 à 1,63 (280 ms, en 4 marches de 70 ms) · ligne 3 dès 1,91 · tampon à 2,47 (200 ms, puis secousse de 6 px sur 4 images) |
| 14. Composition | page x 110-970, y 180-1280 ; lignes tapées à x 170, lignes de base y 560, 650, 740 ; AJ détouré mis à l'échelle 0,55, ancré en bas à droite (x 560-1080, y 1150-1920) ; **sous-titres masqués** (la page porte la phrase) |
| 15. Justification | Le clip parle de documents : on ouvre sur un document. Le visage reste présent (détouré) pour la confiance. Le surligneur dit « c'est écrit » avant même qu'on comprenne l'histoire : c'est la question qui retient (de quels documents parle-t-il ?). |

### S2 · 2,87 → 5,69 s · Mise en place (quand)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 2,87-4,85 s, puis l'image tenue jusqu'à 5,69 ; source 2667,7-2670,5 s ; light 4,09 · 2021 4,77 |
| 2. Paroles | « a lot of this came to light because in 2021 » |
| 3. Objectif narratif | Dater l'origine de l'histoire. |
| 4. Émotion | curiosité |
| 5. Visuel principal | **Studio** (plan moyen) ; frise dans le bandeau au-dessus de la tête. |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **Fuite de lumière** de 2 images à « light » (aplat crème `#FFF4DC` à 35 %, de gauche à droite). **P8 frise** : filet crème 3 px de x 120 à 960, y 300 ; 9 graduations grises sans chiffres ; curseur rouge Ø 26 px qui glisse jusqu'au 7e repère ; au-dessus, « 2021 » en Bahnschrift 150 px crème, qui monte de sa hauteur. |
| 9. Référence | R36 Ref 4 (fuite de lumière) ; R47 (frise avec curseur) |
| 10. Caméra | carte v7 inchangée (plan moyen) |
| 11. Transitions | entrée : la feuille sort (S1) ; sortie : **mise au point** à 5,55 (flou 0 → 10 px en 200 ms) vers l'archive |
| 12. Sons | 4,09 `whoosh_reverse` ; 4,77 `ui_tick_a` |
| 13. Timing | fuite à 4,09 (66 ms) · frise tracée à 4,55 (320 ms) · curseur à 4,77 (420 ms, `cubic-bezier(.77,0,.175,1)`) · « 2021 » à 4,77 (260 ms) · tenue jusqu'à 5,69 |
| 14. Composition | frise et année entièrement au-dessus de la tête (y < 330) ; sous-titres affichés |
| 15. Justification | « Came to light » se prend au mot (une lumière), ce qui est léger et juste. L'année est le seul fait de la phrase : on la montre. La tenue de 0,84 s déjà présente dans le montage devient une respiration avant la pièce suivante. |

### S3 · 5,69 → 8,29 s · Mise en place (qui)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 5,69-8,29 s ; source 2671,1-2679,0 s ; employee 6,61 · woman 7,39 · left 7,85 |
| 2. Paroles | « an actual facebook employee » / « the woman left » |
| 3. Objectif narratif | Montrer que la source est une personne réelle, de l'intérieur. |
| 4. Émotion | gravité |
| 5. Visuel principal | **Réel** : archive A1 plein cadre. |
| 6. Image illustrative | A1 (audition du Sénat, 2021) |
| 7. Source ou recherche | voir l'en-tête ; recadrer en 9:16 centré sur la témoin ; étalonnage −15 % de saturation |
| 8. Motion graphic | **P12** : étiquette en bas à gauche, filet crème 2 px + « FACEBOOK EMPLOYEE » en Bahnschrift 48 px crème, puis « 2021 » en Consolas 40 px gris dessous. **Repli** (si A1 refusée) : Dossier, badge d'employée dessiné (carte crème 420 × 600 px, coins 24 px, rectangle gris de photo avec contour de tête et d'épaules au trait, « EMPLOYEE » en Bahnschrift 56 px), suspendu à un cordon ; il se balance (−8° → 0°, amorti, 600 ms) puis sort par la droite à « left » |
| 9. Référence | R27 (poussée lente sur archive) ; R10 (bloc de nom Vox) |
| 10. Caméra | poussée de 5 % sur 2,6 s |
| 11. Transitions | entrée : mise au point (fin du flou à 5,75) ; sortie : **glissement de feuille** à 8,29 (une page entre par la droite et couvre l'archive) |
| 12. Sons | 6,61 `ui_tick_a` (étiquette) |
| 13. Timing | étiquette à 6,57 (filet 320 ms, texte 260 ms) · « 2021 » à 6,9 |
| 14. Composition | étiquette x 72, y 1540-1640 (hors zone des boutons de l'appli à droite) ; sous-titres masqués pendant l'étiquette, affichés ensuite (« the woman left ») |
| 15. Justification | « Une employée » ne pèse rien en texte ; un visage réel, à l'endroit où elle a témoigné, rend l'histoire vraie. On ne la nomme pas, parce qu'AJ ne la nomme pas. |

### S4 · 8,29 → 11,33 s · Mise en place (quoi)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 8,29-11,33 s ; source 2679,0-2682,6 s ; took 8,71 · internal 9,23 · documents 9,55 · internal 10,21 · research 10,57 · facebook 10,95 |
| 2. Paroles | « and she took the internal documents and the internal research of facebook » |
| 3. Objectif narratif | Identifier les pièces : des documents et des recherches internes. |
| 4. Émotion | tension |
| 5. Visuel principal | **Dossier** : trois pages qui arrivent l'une sur l'autre ; AJ détouré en bas à droite. |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P1 ×3** : pages 760 × 980 px, rotations −3°, +1°, +4°, décalées de 18 px ; chacune porte un onglet en haut à gauche (120 × 44 px, gris `#D9D4C8`). Onglet de la page 2 : « INTERNAL DOCUMENTS » ; onglet de la page 3 : « INTERNAL RESEARCH » (Bahnschrift 40 px encre, tapés). |
| 9. Référence | Raw Law famille A (monde papier) ; R69 |
| 10. Caméra | aucune (les pages bougent) |
| 11. Transitions | entrée : glissement de feuille ; sortie : les pages s'envolent (S5) |
| 12. Sons | 8,71 `ui_swipe_in` · 9,23 `ui_swipe_in` (−27 dB) · 10,21 `ui_swipe_in` (−27 dB) |
| 13. Timing | page 1 à 8,29 (380 ms) · page 2 à 8,71 · onglet 2 tapé à 9,23 · page 3 à 10,05 · onglet 3 tapé à 10,21 |
| 14. Composition | pile centrée sur x 470, y 300-1280 ; AJ détouré comme en S1 ; sous-titres masqués pour « internal documents » et « internal research », affichés pour le reste |
| 15. Justification | Le spectateur voit la quantité (une pile) et la nature (des onglets) de ce qu'elle a emporté. Les onglets ne portent que les mots dits. |

### S5 · 11,45 → 13,07 s · Mise en place (portée)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 11,45-12,95 s (+ 0,12 s) ; source 2683,6-2685,0 s ; launched 12,25 · world 12,75 |
| 2. Paroles | « and basically launched it to the world » |
| 3. Objectif narratif | La fuite devient publique, mondiale. |
| 4. Émotion | ampleur |
| 5. Visuel principal | **Réel graphique** : la pile s'envole, le contour du monde apparaît. |
| 6. Image illustrative | A3 (contour du monde) |
| 7. Source ou recherche | voir l'en-tête ; trait crème 2 px sur noir, rendu en image (`<img>` HTML, pas de SVG animé) |
| 8. Motion graphic | les trois pages montent et sortent par le haut (décalage 80 ms, 420 ms chacune) ; **P7** contour du monde en fondu (300 ms) ; 6 anneaux crème qui s'élargissent sur des continents différents (Ø 20 → 60 px, 400 ms, décalés de 90 ms) ; le dernier anneau devient un point rouge |
| 9. Référence | R38 (un point relie les scènes) ; R10 |
| 10. Caméra | légère poussée de 3 % sur la carte |
| 11. Transitions | entrée : envol des pages ; sortie : **iris depuis le point rouge** à 12,95 (le point s'ouvre jusqu'au plein cadre, 400 ms) sur le studio |
| 12. Sons | 12,25 `whoosh_soft` ; 12,75 trois `ui_tick_a` espacés de 90 ms (−30 dB) |
| 13. Timing | envol à 12,25 · carte à 12,4 · anneaux de 12,6 à 13,05 · iris à 12,95 |
| 14. Composition | carte centrée, largeur 940 px, y 520-1000 ; sous-titres affichés |
| 15. Justification | « To the world » est une portée, pas une image d'actualité : une carte sobre suffit et ne fabrique aucun fait (aucun pays, aucun chiffre). |

### S6 · 13,07 → 15,37 s · Montée (le tribunal)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 13,07-15,37 s ; source 2688,3-2690,5 s ; court 13,89 · saying 14,87 |
| 2. Paroles | « and so basically in court we're going in there and they're saying » |
| 3. Objectif narratif | Passer au procès, aujourd'hui. |
| 4. Émotion | détermination |
| 5. Visuel principal | **Studio** (gros plan) 13,07-13,75 ; **Réel** salle d'audience 13,75-14,98 ; studio 14,98-15,37 |
| 6. Image illustrative | A2 (salle d'audience vide, générique) |
| 7. Source ou recherche | voir l'en-tête ; aucune étiquette de lieu (c'est une salle générique, pas celle du procès) |
| 8. Motion graphic | aucun : l'image suffit |
| 9. Référence | R12 (alternance personne / image) |
| 10. Caméra | studio : carte v7 (gros plan) ; archive : travelling de l'image source + poussée 3 % |
| 11. Transitions | entrée : iris (S5) ; vers la salle : coupe sur « court » (13,75) ; retour : coupe sur « saying » (14,98) |
| 12. Sons | aucun |
| 13. Timing | salle de 13,75 à 14,98 (1,23 s) |
| 14. Composition | plein cadre ; sous-titres affichés |
| 15. Justification | Un seul plan, court, pour faire entrer le spectateur dans la salle ; on revient vite au témoin, qui raconte ce qu'on y dit. |

### S7 · 15,37 → 17,23 s · Montée (le démenti)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 15,37-17,17 s ; source 2690,5-2692,4 s ; we 15,49 · know 15,75 · not 16,31 · purpose 16,81 |
| 2. Paroles | « oh we didn't know, we're not doing this on purpose » |
| 3. Objectif narratif | Faire entendre la défense des entreprises, pour qu'elle soit démentie ensuite. |
| 4. Émotion | ironie froide |
| 5. Visuel principal | **P11 image figée** d'AJ (image de 15,37), désaturée de 40 %, assombrie de 20 % |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | parole rapportée en Georgia gras italique crème : « we didn't know » 84 px (à 15,49), « we're not doing this on purpose » 64 px (à 16,13), centrées en haut ; trait de feutre rouge 6 px sous « on purpose » à 16,81 (350 ms, tracé irrégulier de ±2 px) |
| 9. Référence | Raw Law famille E (image figée + feutre) ; R45, R53 (voix rapportée en serif italique) ; trait : `doodle_boil` (`pro.doodle_line`, recoloré en rouge signal) |
| 10. Caméra | figée |
| 11. Transitions | entrée : coupe (gel net à 15,37) ; sortie : coupe, l'image repart à 17,23 |
| 12. Sons | 15,37 arrêt net (ducking de l'ambiance) ; 16,81 `ui_tick_b` |
| 13. Timing | serif en fondu flou (300 ms) ; trait à 16,81 |
| 14. Composition | lignes à y 260 et 350, x centré ; sous-titres masqués |
| 15. Justification | L'image figée signale « retenez cette phrase » : c'est elle que les documents vont contredire. La voix rapportée en italique distingue leurs mots de ceux d'AJ. |

### S8 et S9 · 17,23 → 23,43 s · Montée (la preuve)

| Champ | Contenu |
|---|---|
| 1. Timestamp | 17,23-23,43 s ; source 2692,5-2699,7 s ; their 17,79 · research 18,37 · studies 18,75 · children 19,83 · addicted 20,39 · body 21,87 · dysmorphia 22,13 · women 23,17 |
| 2. Paroles | « and they have their own research studies saying that / children were being addicted and that this was causing body dysmorphia in young women » |
| 3. Objectif narratif | Montrer que la preuve vient d'eux. |
| 4. Émotion | gravité, sans choc (passage sensible) |
| 5. Visuel principal | **Dossier** de 17,47 à 23,43 (5,96 s) : la page « INTERNAL RESEARCH » revient ; AJ détouré en bas à droite |
| 6. Image illustrative | aucune (passage sensible : ni corps ni enfant) |
| 7. Source ou recherche | — |
| 8. Motion graphic | **P1** : la page 3 de S4 revient (même onglet « INTERNAL RESEARCH ») ; titre tapé « RESEARCH STUDIES » 72 px ; deux lignes tapées en Bahnschrift 60 px encre : « CHILDREN WERE BEING ADDICTED » et « BODY DYSMORPHIA IN YOUNG WOMEN » ; **P2 surligneur** derrière chacune au moment du mot-clé ; à 23,30, la phrase « we didn't know » de S7 entre en petit (Georgia italique 40 px, en haut à gauche de la page) et un trait rouge fin (4 px) la barre |
| 9. Référence | R69 ; rappel de S7 (Raw Law : rappel d'un élément d'ouverture) |
| 10. Caméra | aucune (page immobile, par respect) |
| 11. Transitions | entrée : glissement de feuille à 17,47 ; sortie : coupe sur le studio à 23,55 |
| 12. Sons | 17,47 `ui_swipe_in` ; 20,39 et 22,13 `ui_tick_b` (−30 dB) ; aucun autre |
| 13. Timing | titre à 18,30 · ligne 1 tapée à 19,80 · surligneur à 20,39 (280 ms) · ligne 2 tapée à 21,80 · surligneur à 22,13 · « we didn't know » à 23,20 · trait à 23,30 (300 ms) |
| 14. Composition | page x 110-970, y 180-1280 ; lignes à y 520, 640, 760 ; sous-titres masqués |
| 15. Justification | La phrase la plus grave est portée par le document lui-même, sans image qui choque : c'est ce qui la rend accablante et ce qui respecte les personnes concernées. Le trait sur « we didn't know » fait le lien que l'histoire demande, sans commentaire. |

### S10 · 23,55 → 27,87 s · Pause puis révélation

| Champ | Contenu |
|---|---|
| 1. Timestamp | 23,55-27,87 s ; source 2705,7-2710,7 s ; like 24,11 · material 25,69 · court 26,81 · proof 27,33 · it 27,81 |
| 2. Paroles | « and I'm like, you're literally reading their own material to them in court, as proof they did it » |
| 3. Objectif narratif | La phrase d'ouverture revient, cette fois avec sa conclusion : c'est une preuve. |
| 4. Émotion | évidence |
| 5. Visuel principal | **Studio** (gros plan, `punch`) |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | de 23,55 à 24,39 : **rien** (la pause visuelle) ; à 25,69 : une bande de papier 700 × 130 px descend dans le bandeau avec « THEIR OWN MATERIAL » surligné (rappel de S1) ; à 27,33 : **P3 tampon** « PROOF » rouge, 72 px, −4°, sur la bande |
| 9. Référence | R44 (le vide est une décision) ; Raw Law (tampon) |
| 10. Caméra | `punch` à 23,55 (carte v7) |
| 11. Transitions | entrée : coupe ; sortie : coupe |
| 12. Sons | 25,69 `ui_swipe_in` (−28 dB) ; 27,33 `hit_punch_medium` ; aucun son de 23,55 à 25,6 |
| 13. Timing | bande à 25,69 (380 ms) · tampon à 27,33 (200 ms + secousse 4 images + éclair crème de 2 images à 25 %) |
| 14. Composition | bande x 190-890, y 140-270 ; sous-titres affichés |
| 15. Justification | La phrase-clé se dit au visage : c'est là qu'on croit AJ. La bande de papier relie la fin au début sans rien ajouter. PROOF est un mot qu'il dit. |

### S11 · 27,99 → 32,73 s · Clôture

| Champ | Contenu |
|---|---|
| 1. Timestamp | 27,99-31,61 s puis la queue jusqu'à 32,73 ; source 2781,1-2784,8 s ; clear 29,23 · nothing 31,09 · it 31,53 |
| 2. Paroles | « they got the result, it was very clear what it was doing, and they decided to do nothing about it » |
| 3. Objectif narratif | Le verdict moral : ils savaient et n'ont rien fait. |
| 4. Émotion | gravité, puis silence |
| 5. Visuel principal | **Studio** jusqu'à 31,09, puis **Dossier** : la page de S1, vidée |
| 6. Image illustrative | aucune |
| 7. Source ou recherche | — |
| 8. Motion graphic | à 28,60, la bande PROOF sort par le haut (300 ms) : cadre propre pour la conclusion ; à 31,09, la page de S1 revient plein cadre (glissement), **ses barres de texte s'effacent une à une** (40 ms d'écart, 400 ms en tout) jusqu'à la page vide ; à 31,68, un point rouge Ø 30 px se pose au centre (le point final) ; AJ détouré présent |
| 9. Référence | R59 (fin en un seul signe) ; rappel de l'ouverture (Raw Law) |
| 10. Caméra | `poussee` lente au studio ; page immobile |
| 11. Transitions | entrée de la page : glissement de feuille à 31,09 ; fin : coupe nette à 32,73 |
| 12. Sons | 31,09 `ui_swipe_in` ; 31,68 `tink_glass` |
| 13. Timing | effacement des barres de 31,20 à 31,60 ; point à 31,68 (220 ms) ; tenue jusqu'à 32,73 |
| 14. Composition | page comme S1 ; sous-titres affichés jusqu'à « it » |
| 15. Justification | « Do nothing » se montre par une page qui se vide : c'est l'image signature du clip, et elle répond à la page pleine du début (la boucle donne envie de revoir). |

---

## Contrôle propre à ce clip

- Visage plein (studio) : 2,87-5,55 · 13,07-13,75 · 14,98-15,37 · 17,23-17,47 · 23,55-31,09 ≈ 11,5 s (35 %) ; visage présent (studio, image figée, détouré) ≈ 27,3 s (83 %).
- Sans AJ à l'image : 5,69-8,29 (2,6 s), 11,45-13,07 (1,6 s), 13,75-14,98 (1,2 s) : chacun ≤ 3,5 s, cumul 5,4 s.
- Transitions : 4 types. Rouge : jamais deux éléments rouges à la fois (vérifier S8-S9 : surligneur jaune, trait rouge seul).
