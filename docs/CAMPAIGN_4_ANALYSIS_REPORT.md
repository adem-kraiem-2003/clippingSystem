# Campagne 4 — rawlaw-shorts : analyse du rendu actuel

**Date :** 7 nov. 2026. **Portée :** 18 masters de `hyperframes-clipping/rawlaw-shorts/finals/` (rendus fiche f01-f10 sans f05, cinq variantes a14, variantes intermédiaires), logs de rendu, compositions, docs de production.
**Cadre :** lecture seule. Ceci est une analyse ; toute implémentation attend ton feu vert.
**Note antérieure connexe :** `a14m` a été noté 8/10 le 6 nov. (repères cités en §9).

## 1. Inventaire

Compteurs tirés des compositions (`clips/<id>/index.html`) et des logs (`logs/<id>.log`).

| Master | Durée | Objet | Calques | SFX | Échec rendu | Note DA |
|---|---:|---|---:|---:|---|---:|
| a14 | 37,4 | Prototype brut (carte citation, sous-titres nus) | 54 | 0 | — | 6/10 |
| a14z | 37,4 | Prototype Z1 (cadrage, sans monde papier) | 56 | 0 | — | 6,5/10 |
| a14r | 30,7 | v2 sans monde papier, HUD DOUBLE CHIN/BIG HEAD | 56 | 7 | — | 8/10 |
| a14s | 30,7 | v2 référence `STYLE_MIXTE` (ellipse verte, chrome axios) | 53 | 7 | — | 8/10 |
| a14s_v1_note85 | 30,7 | variante a14s avant corrections | 53 | 7 | — | 7,5/10 |
| a14m | 30,7 | v2 hero (monde papier, chrome MONEY, 13 SFX) | 54 | 14 | — | 8/10 |
| f01 | 29,4 | fiche 01 « credibility » | 38 | 13 | — | 7,5/10 |
| f02 | 29,3 | fiche 02 « opposite of a mill » | 34 | 11 | — | 7,5/10 |
| f03 | 48,8 | fiche 03 « left turns » (la plus longue) | 61 | 25 | zone 17,04-21,44 s | 6,5/10 |
| f04 | 36,4 | fiche 04 « sloth/lion » | 49 | 17 | — | 7/10 |
| f04_v1_mixte | 36,4 | variante intermédiaire | 49 | 17 | — | 6,5/10 |
| f06 | 43,9 | fiche 06 « Grant Hill / practiced luck » | 45 | 19 | — | 7,5/10 |
| f07 | 25,9 | fiche 07 « hate the player » (la plus courte) | 31 | 12 | — | 7/10 |
| f08 | 40,7 | fiche 08 « circle the bank drive-in » | 51 | 16 | — | 6,5/10 |
| f09 | 36,7 | fiche 09 « jar of M&M's » | 41 | 22 | — | 7/10 |
| f10 | 41,7 | fiche 10 « cubes de sucre » | 42 | 17 | — | 7/10 |
| f01/f02_v1_mixte | — | variantes intermédiaires | — | — | — | 5,5/10 |

- 18 masters rendus ; `PUBLICATION_RAWLAW.md` contient les textes pour les 11 rendus de fiches (a14 + f01-f10) — choisir la variante a14 avant publication.
- Chaque `clips/<id>/renders/` ne contient actuellement que le rendu `v1`.
- Fiche 05 abandonnée ; fiches 11-16 pas encore montées.

## 2. Direction artistique (« style mixte »)

- **Réf 1** (`fx_rl.py`) : monde papier crème, palette `CREAM/GOLD/RED/GREEN`, dessins maison (parking, iceberg, banque, jar, cubes de sucre, paresseux, chemin lumineux).
- **Réf 2** (`hybrid_rl.py`, `chrome_word` l.215) : mot chromé + trait de lumière pour le titre du moment (MONEY, HOW LONG, MILL, GAME, CIRCLE, ANTS, PRACTICED, THICK, HATE, REPUTATION, CHANCE).
- **Dosage validé** (`STYLE_MIXTE.md`) : au minimum 2 éléments de chaque référence par clip, au plus 2 appels du même élément ; panneau strié ≤ 4,5 s ; accent or pour les mots forts, cyan dans le verre et les schémas.
- **HUD** : cadres DOUBLE CHIN, BIG HEAD, FAT FACE, HUGE SCAN quand le corps ou le visage est mentionné.
- **Typographie** : sous-titres mot à mot (`MAX_PAUSE 0,2 s`) ; `a14s_v1_note85` avait un chrome italique serif, remplacé dans le master par le chrome axios majuscules.
- La référence du style est **a14s_master (8/10)** — c'est elle que toutes les fiches doivent égaliser.


## 3. Rythme et montage

**Événements/minute (logs de rendu) :** a14m 99,7 · f01 85,8 · f02 96,3 · f03 99,6 · f04 93,9 · f06 98,4 · f07 83,2 · f08 85,6 · f09 101,4 · f10 80,7. La bande est saine (80-101), la seule exception étant f03 : **une zone de 17,04 à 21,44 s sans « grand changement »** (échec enregistré au log).
Pas de log pour a14/a14z/a14r/a14s — rythmes seulement estimés à la lecture des planches.

**Fenêtres sans SFX (comptées dans les compositions) :**

| Master | Début → Fin | Durée | Zone concernée |
|---|---|---:|---|
| a14, a14z | 0 → 37 | 37 s | aucun SFX (voix seule) |
| a14r, a14s | 2,2 → 13,6 | **11,4 s** | début du clip sans accent audio |
| a14r, a14s | 13,6 → 22,3 | 8,7 s | centre |
| a14m | 0 → 6,9 | 6,9 s | intro pilotée par la voix |
| f01 | 2,0 → 7,4 | 5,4 s | accroche « Oh yeah » |
| f02 | 1,2 → 12,2 | **11,0 s** | question hôte + réponse 1 |
| f04 | 26,9 → 34,1 | 7,2 s | fin (réalisme papier) |
| f06 | 17,5 → 23,8 | 6,3 s | milieu « boom boom » |
| f07 | 1,7 → 9,4 | **7,7 s** | hook sans accent |
| f08 | 21,6 → 31,4 | **9,8 s** | boucle « circle drive » |
| f10 | 22,7 → 29,2 | 6,5 s | entre arc « ants » et assiette |

Cible de correction : au plus une fenêtre de 4 s sans accent (sonore ou visuel).

## 4. Zooms et caméra

- `camera_lhm.py` est réutilisé **sans modification** ; courbe `ZOOM_STEPS 1,0 → 1,07 → 1,14`, `MAX_HOLD 3,6` s ; cadres `solo_cu 1,70`, `john_full 1,50`, `split_top 1,25`, `split_bottom 1,30/1,45` (`framing_rl.py`).
- **Mesure taille du visage** (haar, 12 échantillons/master ; fiabilité moyenne — visages de profil ou graphiques contribuent à l'erreur ; lignes avec n < 6 : peu fiables) :

| Master | n dét. | Médiane | min-max |
|---|---:|---:|---|
| a14 | 11 | 11,5 % | 7,3-25,6 |
| a14z | 10 | 17,4 % | 3,1-33,3 (médiane officielle YuNet 21,7 %) |
| a14m | 8 | 18,6 % | 4,1-25,7 |
| a14r | 6 | 20,8 % | 4,2-36,4 |
| a14s | 6 | 18,7 % | 3,9-35,3 |
| f02 | 9 | 14,5 % | 3,8-24,1 |
| f06 | 8 | 23,1 % | 6,9-32,6 |
| f07 | 6 | 20,7 % | 7,6-28,0 |
| f03/f04/f09/f10 | 4-5 | 16,5-29,1 % | mesure peu fiable |
| f08 | 6 | 3,9 % (bruit) | mesure à écarter |

- La correction Z1 a fait passer a14 de 11,5 % à 21,7 % (YuNet officiel, rapport du 5 nov.). Les f-series stationnent entre 21 et 29 % excepté f02 (14,5 %) et f03 (16,5 %) — la cible suivante sur ces deux masters est **25-29 %** sur les fenêtres serrées (hook/plan solo).


## 5. Animations

- **La carte mot à mot du clip** (`montage_rl.py`) pilote l'ensemble — base solide, c'est elle qui porte le rythme.
- Recettes les plus visibles à l'image : `chrome_word` (10+), `arc` (6+), monde papier dessiné, HUD, carte de verre.
- **La bibliothèque des 16 animations** (`config/motions.yaml` + `src/clipper/motions/`, famille Clipper/Juvon) est vérifiée mais **ne participe pas au style actuel de la campagne 4** : l'audit du 5 nov. notait 6/10 aux maquettes du 24 oct., et ses gabarits (glass_type, headline_wipe, doodle_boil…) n'ont pas été intégrés aux masters f-series.
- Les dessins papier restent la signature du style mixte (voir section 2).

## 6. Son

- **Règle** : « aucun son ajouté » — corrigée au rapport du 5 nov. : les 12 recettes `lhm2_*` sont CC0, utilisables en promotion payante.
- Densité : 10 à 25 SFX par clip, volumes étagés 0,13-1,00.
- **LUFS master : -14,2 à -14,5** (cible ± -14) sur 17/18, f03 en marge au log (échec **visuel** 17-21 s, pas sonore).
- Signature de fin existante sur 2 rendus : `word_plate_0` (v 1,0) puis `end_tink` (f01 26,7-29,1 s ; f07 23,1-25,0 s) — voir §10 A5.
- a14/a14z : aucun SFX (prototypes avant v2).

## 7. Docs et skills

| Doc | Ce qu'il gouverne | État |
|---|---|---|
| `FICHES_RAWLAW.md` | 16 fiches (coupe, accroche, hôte, gros mots, motions) ; f05 abandonnée, f11-f16 non montées | conforme |
| `CLIP_PLAN_RAWLAW.md` | remplacé le 5 nov. ; sert pour les moments ajoutés (cirque, Marie de Pittsburgh, brown fat) | archivé |
| `AUDIT_V2.md` | 12 corrections appliquées le 6 nov. (HOW LONG, ellipse verte, dessins…) | appliqué |
| `PUBLICATION_RAWLAW.md` | textes des 11 rendus, lint READY sur a14 et f02 ; interdits : « 35 years », montants, gros mots | conforme |
| `motion-library/RAPPORT_2026-11-05.md` | audits, propositions N1-N5, Z1 testé sur a14z | appliqué partiellement |
| `motion-library/STYLE_MIXTE.md` + `STYLE_REF1/REF2` + `CATALOGUE_REFERENCES.md` | règle de dosage + 32 références | en usage |
| Skills `choisir-motion` / `clipping-playbook` | « jamais ennuyeux », carte mot à mot, choix du style de montage | en usage |

Contrainte d'outillage : `clips/<id>/index.html` est généré par `build_rl.py` — toute modification graphique passe par la carte du clip, jamais à la main.

## 8. Réalisations validées (forces)

1. **Un langage homogène** : chrome words, monde papier, HUD fonctionnent à l'identique sur 11 rendus ; la série est immédiatement reconnaissable.
2. **Un pipeline reproductible** : carte YAML mot à mot → génération → audit v2 → rendu → master ; les mêmes corrections s'appliquent partout en une passe.
3. **Synchronisation sonore** : 205 SFX placés à ±0,05 s (vérifiés dans `events.json`/compositions), volumes étagés.
4. **Cadrage en progrès** : a14 11,5 % → a14z 21,7 % (YuNet officiel) ; f-series majoritairement 21-29 %. La grammaire Z1 est appliquée au-delà du prototype.
5. **Lisibilité conformité** : gros mots restés hors légendes ; chiffres bloqués tant que non confirmés à l'écoute ; lint fait.

## 9. Problèmes précis (mesurés ou observés, avec fenêtres)

| # | Master | Problème | Fenêtre | Évidence |
|---|---|---|---|---|
| 1 | a14, a14z | Sous-titres nus, 0 SFX, visage faible | tout le clip | planches + compositions |
| 2 | a14r, a14s | début muet 11,4 s | 2,2-13,6 s | compositions (audio) |
| 3 | f02 | 11,0 s sans accent sur la question hôte | 1,2-12,2 s | compositions (audio) |
| 4 | f03 | aucun « grand changement » | 17,04-21,44 s | log (échec) |
| 5 | f04 | fin sans accent 7,2 s | 26,9-34,1 s | compositions (audio) |
| 6 | f06 | creux 6,3 s (« boom boom ») | 17,5-23,8 s | compositions (audio) |
| 7 | f07 | hook sans accent 7,7 s | 1,7-9,4 s | compositions (audio) |
| 8 | f08 | boucle drive-in sans accent 9,8 s | 21,6-31,4 s | compositions (audio) |
| 9 | f10 | creux 6,5 s (arc ants → assiette) | 22,7-29,2 s | compositions (audio) |
| 10 | a14m | chrome MONEY 0,55 s (24,32-24,87) puis beat muet 1,28 s (24,81-26,09) — l'effet demandé « à 23 s » existe déjà à 24,37-24,81 s (mot « Money. ») | 24,3-26,1 s | note du 6 nov. + compositions |
| 11 | f02, f03 | visage large (14,5 % / 16,5 %) vs série 21-29 % | hook (f02 3-14 s ; f03 4-19 s) | mesure visage (§4) |
| 12 | f03, f08 | formats longs (48,8 / 40,7 s) — histoires complètes, pas bloquant | — | durées finales |

### Le point a14m « money » (rappel)
La demande du 6 nov. : « effet money à 23 s ». La fenêtre réelle : **24,37-24,81 s** (« Money. »). Un chrome MONEY existe déjà (24,32-24,87) avec un `lhm2_till.wav` à 24,27 s, durée 0,55 s, puis beat muet jusqu'à 26,09. Trois options, aucune implémentée : **A** renforcer l'existant (prolonger le chrome à 1,2-1,5 s, resserrer le beat muet) ; **B** ajouter une pluie de billets 23,0-24,3 s ; **C** laisser tel quel. Je recommande A — B ferait doublon avec le remplissage vert du sac 26,04-28,4 s.

## 10. Améliorations recommandées (aucune implémentée)

**A1. « Un accent toutes les 4 s » (P1)**
- **Problème** : 9 masters sur 18 ont une fenêtre muette ≥ 6 s ; f03 porte le seul échec du log (17,04-21,44 s).
- **Exemple** : f08 21,6-31,4 s — la boucle drive-in reste à l'écran sans SFX ni événement graphique pendant 9,8 s.
- **Solution** : ajouter 2-3 accents existants (arc, HUD, chip, wipe) placés sur des mots dits, plus 3-5 SFX `lhm2_*` à faible volume ; respecter la règle du panneau (≤ 4,5 s).
- **Bénéfice** : rétention en milieu de clip ; c'est la règle du skill « choisir-motion » (« jamais ennuyeux »).
- **Fichiers** : cartes des clips concernés, `montage_rl.py`, `fx_rl.py`, `hybrid_rl.py`.
- **Difficulté** : moyenne.

**A2. Remonter les visages de f02 et f03 (P1-P2)**
- **Problème** : f02 médian 14,5 %, f03 16,5 %, contre 21-29 % sur le reste de la série f.
- **Exemple** : hook f02 2-14 s — la question de l'hôte est rendue très large alors que les plans serrés existent dans la grammaire (solo_cu 1,70).
- **Solution** : appliquer la grammaire Z1 sur les réponses de f02 ; plan serré alterné dans f03 ; sans modifier `camera_lhm.py` (protégé).
- **Bénéfice** : rapport de cadre 1,6-2,4 entre plans serrés et larges — la valeur mesurée chez Diary of a CEO (rapport du 5 nov.).
- **Fichiers** : cartes f02/f03, `framing_rl.py` (valeurs), contrôle `check_zones_rl.py`.
- **Difficulté** : petite.

**A3. Choisir la variante a14 avant publication (P1)**
- **Problème** : a14 et a14z (37,4 s) restent des prototypes (sous-titres nus, 0 SFX, visage 11,5 %) alors que `PUBLICATION_RAWLAW.md` liste 5 variantes et demande de « choisir la variante avant de publier ».
- **Exemple** : a14r/a14s perdent l'accent sur 2,2-13,6 s ; a14/a14z n'ont ni chrome ni monde papier.
- **Solution** : publier uniquement a14m, a14r ou a14s ; compléter d'abord leur début muet (A1/A6) et valider a14m (§9, option A).
- **Bénéfice** : cohérence de marque sur les rendus publiés ; évite de publier un prototype.
- **Fichiers** : aucun — décision utilisateur.
- **Difficulté** : faible.

**A4. Prolonger les chrome words à 1,2-1,5 s (P2)**
- **Problème** : le chrome MONEY d'a14m dure 0,55 s (24,32-24,87) — le mot claque et disparaît avant d'être lu ; f06 PRACTICED et f10 ANTS sont aussi très courts.
- **Exemple** : f01 REPUTATION (26,7-29,1 s, environ 2,4 s avec word_plate) reste lisible là où MONEY ne l'est presque pas.
- **Solution** : passer la durée par défaut de `chrome_word` à 1,2-1,5 s et resserrer le beat muet dans la même passe (§9).
- **Bénéfice** : les mots chromés deviennent exploitables sur les prochains rendus (f11-f16), pas seulement a14m.
- **Fichiers** : carte a14m + `hybrid_rl.chrome_word` (paramétrage).
- **Difficulté** : petite.

**A5. Généraliser la signature de fin (P2)**
- **Problème** : 2 rendus seulement (f01, f07) terminent sur la séquence `word_plate_0` → `end_tink` ; les autres se coupent sans résolution sonore.
- **Exemple** : f10 finit à 41,7 s sur une couche graphique, dernier accent sonore à 36,1 s.
- **Solution** : word_plate (volume 1,0 sur le dernier mot fort) puis end_tink sur les crédits, calés à ±0,05 s sur les mots dits ; à appliquer aux 11 rendus.
- **Bénéfice** : une fin reconnaissable et stable sur la série, comme sur f01 et f07.
- **Fichiers** : cartes des 11 masters ; convention d'appel dans `montage_rl.py`.
- **Difficulté** : petite.

**A6. Combler les fenêtres vides de début (P2)**
- **Problème** : 5 des 9 zones en §3 sont en début de clip (a14r/s 2,2-13,6 s ; f02 1,2-12,2 s ; f07 1,7-9,4 s ; f01 2,0-7,4 s ; a14m 0-6,9 s) — la zone qui décide de la rétention.
- **Exemple** : f07, clip de 26 s, reste sans accent pendant ses 7,7 premières secondes.
- **Solution** : même recette que A1 ciblée sur le hook : `sub_hit_0` + chrome ou HUD entre 0,5 et 2,0 s, sans recouvrir le sous-titre.
- **Bénéfice** : gain direct sur le moment où l'utilisateur décide de rester.
- **Fichiers** : cartes f01/f02/f07/a14m/a14r/a14s.
- **Difficulté** : petite.

## 11. Nouvelles idées (conceptuelles, pas implémentées)

1. **Pluie de billets discrète** (a14m 23,0-24,3 s) : 6-8 billets dessinés qui tombent avant le chrome MONEY ; à espacer du remplissage vert du sac 26,04-28,4 s pour éviter le doublon. Son : un seul tick, ou rien.
2. **Recette « carte de verre + chiffre »** : la carte f02 (100-150) fonctionne bien ; à documenter comme gabarit maison pour f11-f16, toujours avec le mot dit exact.
3. **Chemin lumineux à deux branches** : pour fiche 12 (« find people smarter ») et fiche 13 (« Google-law firm »), dans le même langage que les chemins de f03/f04.
4. **Sons de fin intelligents** : quand le dernier mot fort est un mot chromé (MONEY, CIRCLE, CERTAINTY), décaler le word_plate devant le chrome de fin plutôt que sur les crédits.
5. **Monde papier, couleurs maîtrisées** : certains chemins lumineux f03/f04 sont surchargés d'or ; à recentrer sur la palette CREAM de la Réf 1.

## 12. Plan priorisé

**P1 — avant publication des 11 rendus**
1. Combler les fenêtres ≥ 6 s (A1 + A6) : f08 21,6-31,4 s, f02 1,2-12,2 s, f07 1,7-9,4 s, f03 17,04-21,44 s, f06 17,5-23,8 s, f10 22,7-29,2 s, f04 26,9-34,1 s, a14r/s 2,2-13,6 s.
2. Trancher la variante a14 (A3) : a14m, a14r ou a14s — puis corriger la variante choisie (option A de §9 pour a14m).
3. f03 en profondeur (A1 + A2) : combler la zone 17-21,44 s et resserrer le hook 4-19 s.

**P2 — seconde passe qualité**
4. Chrome words ≥ 1,2 s (A4) : MONEY (a14m), PRACTICED (f06), ANTS (f10).
5. Cadres serrés f02 (A2), sans toucher à `camera_lhm.py`.
6. Signature de fin word_plate + end_tink (A5) sur les 11 rendus.

**P3 — idées, après validation à l'œil**
7. Tester sur un vrai rendu la durée requise de chrome word (1,2-1,5 s), pas seulement sur maquette.
8. Préparer le lot f11-f16 : fiches 12 et 13 avec chemin lumineux deux branches, carte de verre numérotée, cadrage serré dès la carte (les trois leçons de §10).

À chaque étape : planches avant/après et ton avis, aucune modification sans accord.

## 13. Limites de l'analyse

- **Pas d'écoute continue** : l'audio a été analysé via `events.json`/`state.json` et les compositions ; seul a14m a fait l'objet d'une écoute indirecte (notes du 6 nov.).
- **Détection de visage par haar** (modèle YuNet absent du disque) : visages de profil omis, graphiques parfois détectés à tort ; les lignes avec moins de 6 détections sont peu fiables, f08 est à écarter.
- **Support visuel** : lecture des planches-contact (4×4, une tuile ≈ durée/16) — pas de visualisation continue des 18 masters ; les fenêtres horaires viennent des fichiers, plus fiables que l'œil sur un plan précis.
- **Noms de fichiers et versions** : certaines variantes (a14s_v1_note85, v1_mixte) datent d'états intermédiaires ; les analyses s'y réfèrent quand la variante n'a pas de master équivalent.
- **Périmètre** : fiche 05 abandonnée, fiches 11-16 non montées — l'analyse de ce lot reste à faire au moment du montage.
- **Un seul log de rendu disponible pour la série a14** (a14m) ; les rythmes des autres variantes sont estimés.
- Aucun fichier de campagne n'a été modifié pendant l'analyse ; les 18 masters restent intacts.
