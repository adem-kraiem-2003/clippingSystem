# Clips 2, 3 et 4 : « Le bouton like », « Les documents internes », « Les trois cadrans » (Social Media Justice)

11 nov. 2026, soir. Tu as écrit « commencer le code des clips 2, 3 et 4 » après les plans réécrits sur la version 6 du clip 1. Les trois clips sont construits, rendus et contrôlés. **Rien n'est noté ni validé** : tu n'as pas encore noté la version 6 du clip 1, aucune oreille humaine n'a écouté ces rendus, et les organisateurs n'ont pas répondu (IA, promotion payante, logos). Les clips 5 à 10 ne sont pas commencés.

## 0. En bref

| | Clip 2 | Clip 3 | Clip 4 |
|---|---|---|---|
| Sujet | le « like » devait donner de la joie ; c'est son absence qui marque | leurs propres études, lues au tribunal | trois cadrans, aucun pour la santé des enfants |
| Fichier | `finals/s02_master.mp4` | `finals/s03_master.mp4` | `finals/s04_master.mp4` |
| Durée | 26,74 s (dont 1,0 s d'image tenue) | 32,73 s (dont 1,0 s) | 26,79 s (dont 1,0 s) |
| Ouverture | AJ serré, un pouce animé tombe sur « like button » | **page de texte dès la première image** (la phrase, sans personne) | AJ serré, deux pastilles dont une en pointillés |
| Feuilles de papier | 1 : 2,29 → 7,25 s (18,5 %) | 3 : 0 → 3,05 s, 6,97 → 11,63 s, 19,67 → 23,73 s (36 %) | 1 : 6,11 → 12,63 s (24 %) |
| Animations Noto | 8 | 2 (la balance, deux fois) | 6 |
| Fin | « BROKEN PART » en rouge tenu sur l'image finale, cœur brisé | « NOTHING » en rouge tenu | Michael plein cadre, « BACK END » tenu, cœur rouge |
| Sons | 9 | 9 | 9 |
| Rythme (contrôle anti-ennui) | réussi : 26 plans, 11 grands changements, 101 événements/min | réussi : 29 plans, 32, 95 /min | réussi : 21 plans, 16, 90 /min |
| Volume | −14,3 LUFS, crête réelle −2,8 dB | −14,4 LUFS, −2,9 dB | −14,7 LUFS, −2,9 dB |
| Sous-titres contre l'audio final (Whisper) | ressemblance 0,986, 2 écarts | **1,000, aucun écart** | 0,996, 1 écart |

## 1. Fichiers

| Quoi | Où |
|---|---|
| Vidéos finales (1080×1920, 30 i/s, AAC 48 kHz) | `finals/s02_master.mp4` (45 Mo), `s03_master.mp4` (44 Mo), `s04_master.mp4` (42 Mo) |
| Aperçus 720p | `preview/s02.mp4`, `s03.mp4`, `s04.mp4` |
| Images de couverture (images réelles de la vidéo) | `finals/s02_couverture.png` (6,9 s), `s03_couverture.png` (21,6 s) et `s03_couverture_b.png` (23,2 s, page complète), `s04_couverture.png` (12,0 s) |
| Planches denses (1 image par seconde ; l'étiquette de chaque case est en retard de 0,5 s sur l'image réelle) | `review/s02_master_dense_0-14.jpg`, `_14-28.jpg` ; `review/s03_master_dense_0-17.jpg`, `_17-33.jpg` ; `review/s04_master_dense_0-14.jpg`, `_14-28.jpg` |
| Découpage exact | `review/s02_decoupage.md`, `s03_decoupage.md`, `s04_decoupage.md` (dans la colonne « mots gardés », les mots de l'ouverture à froid sont affichés deux fois : la vidéo ne les répète pas dans la même phrase) |
| Sons | `review/sfx/s02.txt`, `s03.txt`, `s04.txt` |
| Vérification de la transcription | `review/verif_s02.log`, `verif_s03.log`, `verif_s04.log` (`verif_s04_v1.log` pour le premier rendu) |
| Cartes | `cartes/s02.yaml`, `s03.yaml`, `s04.yaml` (copies : `.v1` première version, `.v3_rythme_cadres` après le découpage des lignes) |
| Module graphique | `tools/signal_smj.py` (copie : `.v6_avant_clips_2_3_4`) ; `tools/style_rl.py` (copie : `.v1_avant_cadre_apres`) |
| Scripts de la session | `scripts_session/` : `mots_alignes.py`, `energie_trous.py`, `silences_voix.py`, `temps_montes.py`, `inventaire_page.py`, `controles_master.py`, `base_2_3_4.sh`, `enchainer_*.sh` |
| Animations, registre, attribution | `assets/ouvert/noto/` (26 fichiers dont 8 ajoutés ce soir), `assets/ouvert/REGISTRE.md` (copie `.v6_avant_clips_2_3_4`), `clips/s0N/attribution.txt` |
| Anciens rendus gardés | `finals/s02_v1_premier_rendu.mp4`, `s02_v2_pouces_complets.mp4`, `s04_v1_voix_michael_faible.mp4` (et leurs aperçus) |

## 2. Ce que j'ai ajouté au moteur

Tout est dans `tools/signal_smj.py` et réutilise le volet de 380 ms, la police Bahnschrift, le point rouge et le lecteur Noto de la version 6. Aucun dessin d'illustration. Les clés de carte sont optionnelles : le clip 1 se rend comme avant (je ne l'ai pas rendu de nouveau, donc je ne peux pas le prouver image par image).

| Ajout | Sert à |
|---|---|
| **Feuille « page »** (`page`, plan A2) : lignes de texte composées en grand, chacune à son premier mot, taille la plus grande qui tient entre 330 et 1 130 px, coupes de ligne imposées par `/`, **un seul mot rouge à la fois** qui passe d'une ligne à la suivante, point rouge final posé sur la ligne de base comme un point de fin de phrase, étiquette grise facultative | clip 3 (trois pages) |
| **Feuille déjà là à la première image** (`premiere`, plan A1) | clip 3 : la page d'ouverture |
| **Lignes de liste** : `n` (n-ième occurrence du mot), `boite: pointille` (cadre en traits), icônes réduites quand elles se toucheraient (A5) | clip 4 |
| **Pastille en pointillés** (`pointille`, un morceau de A8) | clip 4 |
| `carte.depuis` (la feuille s'ouvre sur l'étiquette, le grand mot entre à son mot) et `taille` par animation | clip 2 |
| Animations sur l'image : `duree` (secondes) et `reste` (jusqu'à la dernière image) | clips 2, 3, 4 |
| `cartouche.a` : instant exact du nom d'AJ ; le module refuse un instant qui tombe sur une feuille | clips 2, 3, 4 (l'ancien `apres` l'avait posé sur une feuille dans le clip 3) |
| `sons` (un son sur un mot) et `sons_animations` (un tic par animation) | les trois clips |
| `niveler` : gain, filtre passe-haut et réduction de bruit sur une plage de la voix | clip 4 (Michael) |
| `texte_final_tenu`, `reste_texte` : le dernier sous-titre (ou « 2021 ») reste plus longtemps | les trois clips |
| `cadre_apres` (dans `style_rl.py`) : prolonge le cadre imposé d'une ligne sur une parole que l'alignement ne voit pas | clip 3 (« 2021 ») |
| Sous-titres automatiques (lignes sans `texte:`) : un groupe s'efface quand le suivant commence et une coupe de montage ne l'écourte plus | corrige un défaut que le clip 1 ne montrait pas (toutes ses lignes avaient des lignes explicites) |
| Rapport de rythme : une ligne qui arrive sur une feuille, un mot en gros qui arrive et le basculement d'une feuille comptent comme des changements | contrôle anti-ennui |

**Je n'ai pas eu besoin de l'ajout A7** (caméra de l'hôte par plage) : le master change lui-même de caméra quand Michael parle (groupe 1 de `review/shots.json`), il suffit de marquer la plage `hote`.

## 3. Clip 2 : « Le bouton like » (`s02`)

**Découpage.** Source 34:22,7 → 34:57,2 (2062,74 → 2097,15 s), 20 morceaux, **pause la plus longue entre deux mots : 0,20 s**. Retiré : le premier « he was like » (0,58 s), le premier « to » de « to to do » (0,70 s), un « um » (1,38 s), « and so » (1,68 s), et les pauses ramenées à 0,2 s. Aucun mot n'est réordonné.

| Temps | Mots | Image | Graphismes, animations, sons |
|---|---|---|---|
| 0 – 1,84 | i was talking to the guy that invented the like button | AJ serré, `punch` | **pouce levé** 1,33 – 2,28 s ; « like » en rouge ; tic 1,36 s |
| 1,89 – 2,28 | and he was like | AJ moyen | |
| **2,29 – 7,25** | we meant for this to be joy like and happiness / he's like but we realized that the lack of likes | **feuille** | étiquette « we meant » ; **JOY** (encre) à « joy » 3,41 s avec le **cœur rouge** qui bat (boucle) ; à « lack » (6,35 s) **JOY → LACK** (rouge, fondu flou 200 ms), l'étiquette passe à « the » et le cœur devient le **cœur brisé** ; glissement de papier 2,13 s, tic 3,40 s, tic grave 6,34 s |
| 7,07 – 10,26 | actually made people feel stronger than having the likes | AJ serré, poussée | cartouche « Anthony Johnson · Lawyer » 7,6 – 9,8 s ; **STRONGER** en gros ; **biceps** 8,73 – 10,39 s ; tic 8,76 s |
| 10,31 – 14,26 | so it was actually a tool to do like thumbs down is really what it is for not having the thumbs up | AJ moyen, `humour` | **pouce baissé** 11,81 – 12,91 s ; **pouce levé** 13,79 – 14,89 s ; tics 11,84 s et 13,82 s |
| 14,31 – 17,52 | and then they also realized that the advertising model wanted certainty on behavior | AJ serré, poussée | **CERTAINTY** en gros |
| 17,57 – 20,7 | and negative certainty and negative click like headlines or whatever | AJ moyen, poussée douce | « negative » en rouge (deux fois) |
| 20,8 – 22,18 | clickbait actually works better | AJ serré | **canne à pêche** 20,79 – 22,31 s |
| 22,23 – 23,59 | it optimizes for that psychology | AJ moyen | rien (respiration avant la chute) |
| 23,71 – 25,74 (+ 1,0 s) | so i think the advertising model is the broken part | AJ serré, `punch` 3 | **cœur brisé** 25,03 s jusqu'à la dernière image ; **BROKEN PART** en gros rouge, tenu sur l'image finale ; coup sourd 25,07 s, note de fin 26,14 s |

Plans de caméra : 9 cadrages qui alternent serré / moyen (26 blocs avec les paliers de zoom). **Sons** (9, tous entre 6,0 et 15,6 dB sous la voix locale) : 1,36 ; 2,13 (papier) ; 3,40 ; 6,34 ; 8,76 ; 11,84 ; 13,82 ; 24,78 (coup sourd) ; 26,13 (fin). Aucun son entre 14 et 24,7 s : la canne à pêche (20,8 s) n'a pas de tic (neuf sons au plus, le coup sourd de « broken » a pris sa place).

**Titre YouTube** : `"The advertising model is the broken part" #SocialMediaJustice`. Autre titre (si « stronger » est confirmé) : `The Like Button: Joy, Then Negative Clickbait #SocialMediaJustice`.
**Première ligne TikTok / Instagram** : `"I think the advertising model is the broken part." Anthony Johnson on the like button.`
**Description YouTube** :
```
Anthony Johnson recounts what the inventor of the like button told him about likes and their absence, and says the advertising model wants certainty on behavior, so negative headlines and clickbait work better.

Learn more: https://socialmediajusticereview.com/
Source: Mindful Podcast interview with Anthony Johnson.
Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

#SocialMediaJustice #SocialMediaAddiction #BigTech
```
**Tags** (non mesurés avec vidIQ, crédits épuisés jusqu'au 1er déc.) : social media addiction, like button, social media algorithm, clickbait, advertising model, big tech, social media justice. À faire noter avant publication.
**Légende TikTok / Instagram** : la première ligne, la phrase de la description (« He recounts… »), « More at the link in bio. », la ligne d'attribution, puis `#SocialMediaJustice #SocialMediaAddiction #BigTech`.
**Couverture** : `finals/s02_couverture.png` (6,9 s) : « THE LACK » en rouge, le cœur brisé, « likes » en sous-titre.

**Faits.** AJ dit avoir parlé à « the guy that invented the like button » : je ne peux pas le confirmer, personne n'est nommé, la description le présente comme son récit. « The advertising model wants certainty on behavior » est son opinion, attribuée à lui.
**Transcription.** Deuxième transcription du son final contre les sous-titres : 108 mots affichés, 107 entendus, ressemblance 0,986, deux écarts : (1) « and » de « joy like and happiness » (4,0 s) que Whisper n'entend pas (le mot est dans la source) ; (2) « is » contre « it's » à 12,5 s (« thumbs down **is** really what it is » ; Whisper du son final entend « it's », la transcription d'origine « is » et la grammaire donnent « is »).

## 4. Clip 3 : « Les documents internes » (`s03`)

**Découpage.** Source 44:27,7 → 46:24,8 (2667,68 → 2784,80 s) et ouverture à froid 45:06,8 → 45:09,7, 22 morceaux. **Retiré** : le passage « there's a movie about this… aaron sorkin… and the » (5,96 s), « and gave it up to the world um » (2,16 s), la phrase cassée et trop dure pour un jeune public (« causing them to hate themselves… depression and anxiety », 5,57 s), tout l'échange avec l'hôte (70,3 s ; la dernière phrase vient 70 s plus loin, même idée, dite par AJ). **Une seule pause de plus de 0,2 s : 0,84 s sur « 2021 »**, gardée exprès : l'alignement lui donne 0,08 s alors que la voix dit « twenty twenty-one » pendant 0,7 s (niveau sonore mesuré dans le trou), et une coupe à 0,2 s l'aurait tranché.

| Temps | Mots | Image | Graphismes, animations, sons |
|---|---|---|---|
| **0 – 2,75** (feuille 0 – 3,05) | you're literally reading their own material to them in court | **page, présente dès la première image** | **YOU'RE LITERALLY / READING / THEIR OWN / MATERIAL / TO THEM IN COURT** : chaque ligne à son mot ; « MATERIAL » en rouge, qui repasse à l'encre quand le **point rouge** se pose après « COURT » ; glissement de papier 0,00 s |
| 2,87 – 4,85 | a lot of this came to light because in 2021 | AJ serré | cartouche 3,10 – 5,30 s ; **2021** en gros ; coup sourd 4,77 s |
| 5,69 – 7,01 | an actual facebook employee | AJ moyen | |
| **6,97 – 11,63** | the woman left and she took the internal documents and the internal research of facebook | **page** | THE WOMAN LEFT / SHE TOOK / THE INTERNAL / **DOCUMENTS** (rouge) / THE INTERNAL / **RESEARCH** (le rouge passe) / OF FACEBOOK ; glissement 6,53 s, aucun son sur les lignes |
| 11,45 – 12,95 | and basically launched it to the world | AJ moyen | |
| 13,07 – 15,49 | and so basically in court we're going in there and they're saying oh | AJ serré | **balance** 13,85 – 15,35 s ; tic 13,88 s |
| 15,49 – 17,17 | we didn't know we're not doing this on purpose | AJ moyen | **pastilles** « WE DIDN'T KNOW » (15,59 s) et « NOT ON PURPOSE » (16,73 s), tics |
| 17,23 – 19,71 | and they have their own research studies saying that | AJ serré | |
| **19,67 – 23,73** | children were being addicted and that this was causing body dysmorphia in young women | **page** | étiquette « THEIR OWN RESEARCH STUDIES » ; CHILDREN WERE / BEING **ADDICTED** (rouge) ; puis BODY / **DYSMORPHIA** (le rouge passe) / IN YOUNG WOMEN ; **aucune animation**, un seul son (glissement 19,60 s) |
| 23,55 – 27,09 | and i'm like you're literally reading their own material to them in court | AJ moyen | **balance** 26,77 – 28,37 s (le rappel de l'ouverture) |
| 27,21 – 27,87 | as proof they did it | AJ serré, `punch` 3 | « proof » en rouge ; coup sourd 27,33 s |
| 27,99 – 30,07 | they got the result it was very clear what it was doing | AJ moyen | |
| 30,21 – 31,61 (+ 1,0 s) | and they decided to do nothing about it | AJ serré, poussée | **NOTHING** en gros rouge, tenu sur l'image finale ; note de fin 32,13 s |

**Sons** (9, de 8,6 à 16,6 dB sous la voix locale, sauf le coup sourd de « 2021 » à 6,0) : 0,00 ; 4,48 ; 6,53 ; 13,88 ; 15,59 ; 16,72 ; 19,60 ; 27,32 ; 32,12. Les pages 2 et 3 n'ont pas de son sur leurs lignes : on lit.

**Titre YouTube** : `"Reading their own material to them in court" #SocialMediaJustice`. Autre titre : `They Read Facebook's Own Research Back to Them in Court #SocialMediaJustice`.
**Première ligne TikTok / Instagram** : `"You're literally reading their own material to them in court."`
**Description YouTube** :
```
Anthony Johnson says a former Facebook employee made internal documents and research public in 2021, and that in court the company's own studies are read back to it.

Learn more: https://socialmediajusticereview.com/
Source: Mindful Podcast interview with Anthony Johnson.
Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

#SocialMediaJustice #SocialMediaAddiction #BigTech
```
**Tags** (non mesurés) : facebook internal research, social media addiction, big tech lawsuit, whistleblower, internal documents, social media justice.
**Couverture** : `finals/s03_couverture.png` (21,6 s : « CHILDREN WERE BEING ADDICTED », « ADDICTED » en rouge, aucun visage, ton sobre ; la moitié basse de la page est vide) ou `s03_couverture_b.png` (23,2 s : les deux lignes, « DYSMORPHIA » en rouge).

**Faits.** Vérifié aujourd'hui : « The Facebook Files », série du Wall Street Journal publiée à partir de mi-septembre 2021, fondée sur des documents internes fournis par une ancienne employée de Facebook, Frances Haugen, qui s'est ensuite identifiée ; ces documents comprenaient des recherches internes sur Instagram et les adolescents, et Facebook a répondu que les articles déformaient le sens de ses recherches (sources : [Facebook Files](https://en.wikipedia.com/wiki/Facebook_Files), [Business & Human Rights Resource Centre](https://www.business-humanrights.org/fr/dernières-actualités/facebook-files-investigation-uncovers-company-research-identifying-platforms-harms-and-left-unfixed-incl-co-comments/)). La femme n'est pas nommée à l'écran (AJ ne la nomme pas). « Children were being addicted » et « body dysmorphia in young women » sont **la description d'AJ** de ces études, pas des citations des documents ; la description écrit « says ».
**Transcription.** 129 mots affichés, 129 entendus, **ressemblance 1,000, aucun écart** (y compris « 2021 » et les raccords).

## 5. Clip 4 : « Les trois cadrans » (`s04`)

**Découpage.** Source 8:33,7 → 9:31,7 (513,74 → 571,68 s) et ouverture à froid 8:42,6 → 8:45,4, 12 morceaux, **pause la plus longue : 0,20 s**. Retiré : « or get more users or make more money like those are the dials and so » (4,42 s), tout le passage sur la publicité et les élections (20,84 s), la pause et « and return on investments… » (5,56 s).

| Temps | Mots | Image | Graphismes, animations, sons |
|---|---|---|---|
| 0 – 2,83 | what you don't notice is a dial that says be healthy for your kids | AJ serré, fixe | **pastille** « A DIAL THAT SAYS » (0,95 s) puis **pastille en pointillés** « HEALTHY FOR YOUR KIDS » (1,75 s) : le cadran qui manque ; **HEALTHY FOR YOUR KIDS** en gros dans les sous-titres ; tic 0,99 s |
| 2,95 – 6,13 | i remember there's a point in the movie where he talks about zuck wanting three dials | AJ moyen | cartouche 3,05 – 5,25 s ; **THREE DIALS** en gros |
| **6,11 – 12,63** (tenue 6,2 s) | and it was make more money get more users and more time on site / and what you don't notice is a dial that says be healthy for your kids | **feuille (liste)** | étiquette « AND IT WAS » ; **MORE MONEY** + billets (6,87 s) ; **MORE USERS** + yeux (7,57 s) ; **MORE TIME ON SITE** + sablier (8,37 s) ; le point rouge suit la ligne en cours ; **HEALTHY FOR YOUR KIDS** dans le même cadre en pointillés + **point d'interrogation** (11,25 s) ; glissement 5,95 s, un tic par ligne |
| 12,45 – 13,29 | so you're sitting there and you're | AJ moyen | |
| 13,29 – 17,11 | cranking their revenue number you're cranking the time on site like get them addicted keep them on the site | AJ serré, `punch` | « addicted » en rouge (16,07 s) |
| 17,23 – 19,61 | they don't do it because it doesn't make you more money to do that | AJ moyen, poussée | |
| 19,73 – 20,71 | and so in the end it's about money | AJ serré, `punch` 3 | **MONEY** en gros ; **billets** 20,47 – 21,47 s ; coup sourd 20,23 s |
| 20,83 – 23,59 | ironically a lot of these executives don't let their kids | **Michael** (caméra 1 du master), plan moyen, poussée | **cœur rouge** à « kids » (23,31 s) jusqu'à la dernière image ; « their kids » en rouge ; tic 23,34 s |
| 23,59 – 25,13 | on social media because they know what's happening | Michael serré, `punch` 2 | |
| 25,13 – 25,69 (+ 1,0 s) | on the back end | Michael serré, `punch` 3 | **BACK END** en gros, tenu sur l'image finale avec le cœur ; note de fin 26,19 s |

**Sons** (9, de 6,0 à 16,5 dB sous la voix locale) : 0,98 ; 5,95 ; 6,91 ; 7,60 ; 8,40 ; 11,29 ; 20,22 ; 23,34 ; 26,18. **Silence de sons de 11,3 à 20,2 s**, comme le plan le voulait.

**Voix de Michael.** Dans la source il est enregistré environ **13 dB plus bas qu'AJ** (niveau moyen de parole −46 dB contre −33 dB) : sans correction, la dernière phrase du clip, la chute, aurait été 9 dB plus faible que le reste après le réglage de volume (premier rendu, gardé : `finals/s04_v1_voix_michael_faible.mp4`). Sa plage (20,78 → fin) est maintenant remontée de 12 dB, avec un filtre passe-haut à 70 Hz, une réduction de bruit et un limiteur : écart AJ / Michael de **1,1 dB** dans le master. Un enregistrement faible remonté de 12 dB garde son souffle : à écouter (§7).

**Titre YouTube** : `The Dial That Says "Be Healthy for Your Kids" #SocialMediaJustice`. Autre titre : `Three Dials, and None Says "Healthy for Your Kids" #SocialMediaJustice`.
**Première ligne TikTok / Instagram** : `Money, users, time on site. The dial that's missing: "healthy for your kids."`
**Description YouTube** :
```
Anthony Johnson recalls a scene in the documentary The Social Dilemma where three dials drive the goals: more money, more users, more time on site. He says there is no dial that says "be healthy for your kids."

Learn more: https://socialmediajusticereview.com/
Source: Mindful Podcast interview with Anthony Johnson.
Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

#SocialMediaJustice #SocialMediaAddiction #BigTech
```
**Tags** (non mesurés) : the social dilemma, social media addiction, time on site, engagement, big tech, social media justice.
**Couverture** : `finals/s04_couverture.png` (12,0 s) : la liste de quatre, la dernière en pointillés avec son point d'interrogation.

**Faits.** « The movie » est le documentaire *The Social Dilemma*, cité par l'hôte juste avant l'extrait ; la scène des trois cadrans est **la paraphrase d'AJ** (« Zuck wanting three dials ») : le titre ne l'affirme pas comme un fait sur une personne, **je n'ai pas vérifié la scène dans le film**. La phrase de la fin (« a lot of these executives don't let their kids on social media ») est une affirmation générale, sans source dans la vidéo, dite par l'hôte : elle reste dans sa bouche, hors titre et hors description.
**Transcription** (rendu final, voix de Michael remontée) : 128 mots affichés, 129 entendus, ressemblance 0,996, **un seul écart** : un « or » entendu à 14,4 s, entre « number » et « you're » (le premier rendu avait aussi un « i » de « i remember » non entendu, `review/verif_s04_v1.log`).

## 6. Contrôles mesurés

| Contrôle | Clip 2 | Clip 3 | Clip 4 |
|---|---|---|---|
| Format | H.264 1080×1920, 30 i/s, AAC 48 kHz stéréo | idem | idem |
| Décodage complet | aucune erreur | aucune erreur | aucune erreur |
| Images noires | aucune | aucune | aucune |
| Images figées (> 1,2 s) | aucune | 20,5 s pendant 1,3 s et 22,2 s pendant 1,2 s : la page 3 entre deux lignes | 8,5 s pendant 2,7 s : la liste (seules les icônes bougent) |
| Volume | −14,3 LUFS, crête −2,8 dB | −14,4 LUFS, −2,9 dB | −14,7 LUFS, −2,9 dB |
| Rythme | réussi (11 grands changements, 101 évén./min) | réussi (32, 95 /min) | réussi (16, 90 /min) |
| Mots affichés | tous prononcés (contrôle de la carte) | idem, pages comprises | idem |
| Sous-titres | 31 couches, plus courte 0,15 s, aucun chevauchement | 29, 0,12 s, aucun | 26, 0,24 s, aucun |
| Silences réels dans la voix montée | seulement la queue tenue | 0,34 s à 23,58 s (voir §7) et la queue | pauses de la parole d'AJ et de Michael (0,3 à 0,5 s, au rythme de leur voix) |
| Sons | 9, tous ≥ 6,0 dB sous la voix | 9 | 9 |
| Attribution | `clips/s02/attribution.txt` | `s03` | `s04` |

Défauts attrapés et corrigés pendant la construction : sous-titres automatiques qui se chevauchaient puis qui disparaissaient quand une coupe de montage tombait au milieu d'un groupe (clip 2, 4,4 s) ; cartouche posé sur une feuille (clip 3, 7,5 s) ; « 2021 » tranché par l'alignement ; « and i'm like » retiré par erreur de ma carte ; icônes de liste qui se touchaient ; pouces coupés avant la fin de leur mouvement ; voix de Michael trop faible ; contrôle de rythme (changement de plan toutes les 4 s, un événement dans les 2 dernières secondes).

## 7. À écouter (je ne peux pas)

**Clip 2**
1. 8,8 – 9,2 s : « feel **stronger** » ou « stranger » (le biceps et l'autre titre en dépendent).
2. 12,2 – 12,6 s : « thumbs down **is** really what it is » ou « it's ».
3. 1,8 – 2,1 s : le raccord « button » → « and he was like » (le premier « he was like » est retiré).
4. 10,4 – 11,4 s : « a tool to do » (le premier « to » est retiré, la pause de 0,56 s aussi).
5. 25,6 – 25,8 s : la fin de « part » (coupée avant le « um ») et le coup sourd à 25,07 s.
6. Le cœur seul pendant 3 s (3,4 – 6,3 s), sans silence de voix : le plan en voulait un de 0,5 s, il n'existe pas dans la source.

**Clip 3**
1. 4,7 – 5,6 s : « twenty twenty-one » entier, puis le raccord vers « an actual facebook employee ».
2. 7,0 s : « employee » → « the woman left » (le passage sur le film est retiré).
3. 12,95 – 13,1 s : « the world » → « and so basically in court ».
4. **23,4 – 24,2 s : « women » → 0,34 s de silence → « i'm like »** (le « and » long avant « i'm like » ; je l'ai laissé : c'est un temps après la page, mais c'est plus que les 0,2 s de ta règle).
5. 27,9 – 28,0 s : le saut de 70 s (« it » → « they got the result »).
6. La voix qu'AJ prend pour imiter la défense (« oh we didn't know, we're not doing this on purpose ») : les pastilles ne portent pas de guillemets.
7. Coup sourd à 4,77 s et à 27,33 s.

**Clip 4**
1. 0,0 – 0,1 s : le tout début de la phrase d'AJ, au raccord avec la fin de « reference » (l'hôte) : environ 50 ms de ce mot peuvent rester ; le « i » de « i remember » (2,9 s) est très court (60 ms dans l'alignement).
2. 7,1 – 7,5 s : entre « make more money » et « get more users », 0,3 s de voix non alignée a été coupée (souffle ou « or ») ; et à 14,4 s Whisper entend un « or » entre « number » et « you're » alors que la carte n'en affiche pas.
3. 9,1 – 9,3 s, 12,3 – 12,5 s, 17,1 – 17,25 s, 19,6 – 19,75 s : les raccords après les passages retirés.
4. **20,7 – 20,85 s et la fin : la voix de Michael remontée de 12 dB** : son niveau est celui d'AJ, mais son souffle aussi. Dis-moi s'il est audible.
5. **Qui dit « ironically… » : Michael (à l'image) ou Danny ?** La caméra du master est celle de Michael, la plage est marquée « hôte ».
6. Coup sourd 20,2 s, tic 23,3 s, note de fin 26,2 s.

## 8. Écarts avec les plans 02, 03 et 04 (et pourquoi)

**Plan 02.** (1) Pas de pause tenue au pivot : l'alignement n'y montre aucun silence. (2) Fin de la source à 2097,15 s au lieu de 2097,08 s : « part » entier, avant le « um ». (3) La feuille se ferme à 6,95 s au lieu de 7,4 s (pauses resserrées) ; tenue 4,7 s. (4) Cœur brisé agrandi à 456 px : les fichiers Noto du cœur (800 px) et du cœur brisé (1 024 px) n'ont pas le même cadre, il était 8 % plus petit. (5) Lignes 6 et 7 coupées pour le rythme (« clickbait » en plan serré, « it optimizes » en plan moyen). (6) Pouces de 0,95 s et 1,1 s au lieu de s'arrêter au mot suivant, pour finir leur mouvement. (7) « BROKEN PART » en gros rouge, tenu sur l'image finale. (8) Un coup sourd sur « broken » à la place du tic de la canne à pêche (neuf sons au plus). (9) Cartouche à 7,6 s exactement.

**Plan 03.** (1) « 2021 » : voir §4. (2) Retrait [2700,08 – 2705,65] au lieu de [… – 2706,30] : le plan retirait le « and i'm like » qu'il voulait garder. (3) Fin de la source à 2784,80 s : « it » entier. (4) **La feuille 3 s'ouvre à « children » (19,67 s) et non à « their » (17,94 s)** : sinon 2,3 s de page quasi vide avec une étiquette grise ; tenue 3,8 s au lieu de 6,0 s, part des feuilles 36 % au lieu de 44 % ; l'étiquette est gardée. (5) Coupes de ligne imposées dans les pages (« their own / material », « the internal / documents »…) : les mots rouges ont leur ligne. (6) Le point rouge final est posé comme un point de fin de phrase, sur la ligne de base. (7) Les lignes « the internal… » entrent sur « the » (2e et 3e) et non sur « internal ». (8) « NOT ON PURPOSE » à « on » (plan : « purpose »). (9) **Balance de 1,5 s** (4,4 s en plan) pour ne pas passer sous les pastilles, dans la bande du haut ; seconde balance de 1,6 s. (10) « as proof they did it » est une ligne à part : le `punch` tombe sur « as proof ». (11) Plusieurs lignes coupées pour des changements de plan au moins toutes les 4 s. (12) Cartouche à 3,1 s.

**Plan 04.** (1) Pas d'ajout A7 (§2). (2) Fin de la source à 571,68 s : « end, » entier. (3) **Voix de Michael remontée de 12 dB.** (4) Icônes de liste de 151 px (230 px dans le clip 1) : sinon les icônes de quatre lignes se touchent. (5) Tenue de la feuille 6,2 s : dérogation de 0,2 s à la règle des 6 s (le plan prévoyait 6,4 s). (6) Le cœur reste sur l'image tenue. (7) Michael en trois plans (moyen, serré, serré avec un dernier `punch` sur « on the back end ») ; les mots finaux en gros restent à l'écran. (8) Billets de « money » : 1,0 s, ils débordent de 0,2 s sur la coupe vers Michael. (9) Alternance serré / moyen plus marquée que dans le plan. (10) Cartouche à 3,05 s.

## 9. Risques et décisions

1. **Logos sur les micros : toujours le risque le plus concret, à trancher avant toute publication.** Le brief dit « no logos of any kind ». Le micro d'AJ porte « SHURE » et, sur son capuchon, l'emblème « MEDIA POUCH » (kangourou) ; celui de Michael porte « SHURE » (visible sur le plan serré final du clip 4). Dans ces trois clips, un visage et son micro sont à l'image 82 % (clip 2), 64 % (clip 3) et 76 % (clip 4) du temps ; le reste, ce sont les feuilles. Remède prêt si tu le veux : un flou doux fixe sur les micros, par caméra (caméras fixes), ~10 minutes de calcul et de rendu par clip, ce n'est pas de l'IA. Je ne l'applique pas sans ton accord.
2. **Contenu « AI-generated »** : rien n'est généré ici. Silhouettes, pages, listes : dessinés en code ; animations : celles de Noto jouées telles quelles ; sous-titres : alignement vocal puis relecture ; la voix de Michael a subi un filtre et une réduction de bruit classiques (pas de modèle génératif). La question aux organisateurs reste posée.
3. **Promotion payante** : toujours pas de réponse, aucune mention dans les clips ; la ligne d'attribution CC BY est dans chaque description.
4. **Clip 3** : « children were being addicted » et « body dysmorphia » sont des affirmations d'AJ ; Facebook conteste le sens de ses recherches (§4). La page 3 est sobre : ni animation, ni musique, un seul son.
5. **Clip 4** : la scène des trois cadrans n'est pas vérifiée dans *The Social Dilemma* (paraphrase d'AJ, présentée comme telle).
6. **Dérogations** : feuille de 6,2 s (clip 4), plusieurs pauses de 0,2 s, un silence de 0,34 s (clip 3) : voir §7.

## 10. Ce que je n'ai pas fait

Aucun compte créé, rien publié ni soumis. Téléchargements : les huit fichiers Noto des clips 2, 3 et 4 (balance, cœurs, pouces, biceps, canne à pêche, point d'interrogation), vérifiés (JSON valide, aucune expression, aucun lien externe) et enregistrés avec leur empreinte ; **les neuf autres fichiers du lot (clips 5 à 10) ne sont pas téléchargés**. Clips 5 à 10 non commencés. Tags non mesurés par vidIQ. Clip 1 non rendu de nouveau. Aucune oreille humaine n'a écouté ces rendus, et je ne donne pas de note : l'oreille, le rythme ressenti et l'effet sur un jeune spectateur sont les parties que je ne peux pas juger.
