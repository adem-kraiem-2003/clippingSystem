# Recommandations finales : Style 2 « Le Dossier »

Phase 7, pour validation humaine. Rien n'a été monté, rendu ni modifié : seuls des fichiers Markdown neufs ont été écrits, dans ce dossier.

## 1. En cinq lignes

1. Le Style 1 montre **qui parle** et **ce qu'il dit**. Il ne montre jamais **ce dont il parle**. C'est la cause commune de tes sept problèmes (`AUDIT_CURRENT_STYLE.md` §5).
2. Le Style 2 fait de chaque clip **un dossier qu'on ouvre**. AJ reste le témoin (visage pour les phrases-clés, détouré à côté des pièces). Entre-temps, le clip montre les pièces : document, interface, lieu, archive, chiffre.
3. On ne manque pas de ressources, mais de règles qui relient une référence à une phrase précise. Chaque fiche dit désormais quelle référence sert quelle séquence, et pourquoi (`REFERENCE_ANALYSIS.md`).
4. Trois clips en Style 2 d'abord : **3 (pilote), 8, 2**. Leurs fiches sont prêtes, à la seconde près, avec les images à chercher, leurs licences, leurs critères de refus et leurs replis.
5. Le Style 2 reste productible. Il y a onze outils à construire une fois (tickets T0 à T10, plus T6b), dont cinq se reprennent de la **bibliothèque des 16 animations** déjà écrite et rendue (B-roll vidéo, AJ détouré devant un fond, téléphone et cartes d'interface, compteur à barres, trait de feutre). Ensuite, compter environ une demi-journée à une journée par clip.

## 2. Ce qu'il te faut valider

| # | Décision | Ma recommandation |
|---|---|---|
| D1 | La direction « Le Dossier » : quatre mondes (Studio, Dossier, Écran, Réel), douze pièces, huit transitions motivées | oui |
| D2 | La sélection : Style 2 pour 3, 8, 2 ; vague 2 (9, N1 « les parents », 10) après ta note ; Style 1 pour 4, 5, 6, 7 ; clip 1 publié intouché ; N2 non retenu (pas d'addiction), N3 exclu (automutilation) | oui |
| D3 | L'ordre : le clip 3 d'abord, comme pilote ; on ne lance le 8 et le 2 que si le 3 te convient | oui |
| D4 | La règle des images : sources du domaine public et banques sous licence commerciale ; jamais d'IA ; jamais de logo ; jamais une image qui fait croire autre chose que ce qui est dit | oui |
| D5 | D-S03-1 : montrer l'ancienne employée (audition du Sénat, 2021) sans la nommer | oui, avec repli dessiné si tu refuses |
| D6 | D-S03-2 : barrer « we didn't know » quand leur recherche apparaît | oui, trait fin |
| D7 | D-S08-1 : finir sur la réaction de l'hôte si c'est bien lui qui dit « Wow » | oui, après vérification |
| D8 | D-S08-2 : la barre montre 3 + 3 = 6, jamais 9 | oui |
| D9 | D-S02-1 et D-S02-2 : pouce au trait, cœur générique | oui |
| D10 | Autoriser Sonnet à écrire du code **dans des fichiers neufs uniquement** (tickets T0 à T10), sans toucher aux fichiers existants | oui, ticket par ticket |
| D11 | Autoriser les téléchargements, image par image, après une demande qui te montre chaque fichier : A1, A2, A3 (clip 3), B1, B2 (clip 8), C1 (clip 2) | à toi de voir, une par une |
| D12 | La bibliothèque des 16 : on reprend 8 animations (`phone_mockup`, `ui_world`, `chart_grow`, `doodle_boil`, `zoom_through`, `pull_back_reveal`, `green_screen`, `broll_top_half`), 4 en réserve pour la vague 2, et on écarte `digital_zoom`, `glass_type`, `orbit`, `cover_story`, `frame_break` (et `halo_image`, `money_burst`), avec les raisons dans `REFERENCE_ANALYSIS.md` §5 | oui |

## 3. Risques et parades

| Risque | Pourquoi | Parade |
|---|---|---|
| Droits sur une image | Content ID de YouTube, signalements TikTok | uniquement domaine public ou licence commerciale ; registre ; pas d'extrait de film ni de chaîne TV |
| Règle « aucun logo » | les vidéos d'archives portent souvent un bandeau de chaîne | prendre la vidéo officielle de la commission, pas la copie C-SPAN ; recadrer ou refuser |
| Règle « pas d'IA » | le détourage d'AJ utilise un modèle | déjà utilisé en v7 et v8 sur sa propre image ; c'est la question 6 aux organisateurs (`packaging/PACKAGING_CHAINE.md`) ; si la réponse est non, les scènes Dossier passent en incrustation ronde recadrée sans détourage |
| Image trompeuse | une image générique prise pour la vraie | aucune étiquette de lieu sur une image générique ; inserts courts ; règle d'honnêteté de la direction §4 |
| Surcharge | trop de pièces, trop de mouvement | seuils chiffrés (6 mots par graphisme, un changement toutes les 1,5 à 2,5 s, un seul rouge, quatre transitions) et contrôle T9 |
| Temps | une journée par clip au début | les kits (Dossier, Écran, Transitions) se construisent une fois et servent aux six clips Style 2 |
| Espace disque | il reste ≈ 7 Go sur D: | aucune copie de dossier de clip complet ; les images d'appui pèsent peu ; supprimer rien sans ton accord |

## 4. Améliorations techniques repérées (documentées, non faites)

1. **Calque vidéo B-roll** dans le moteur SMJ (il n'existe que l'image fixe `fx.image`) : ticket T1, à copier de `juvon-shorts/tools/pro.py` (`broll`), qui marche déjà.
2. **AJ détouré hors du mot derrière la tête** : aujourd'hui, les fenêtres de détourage ne s'ouvrent que pour `derriere`. Ticket T3, à copier de `pro.cutout_tag` et `pro.green_bg_tag` (animation `green_screen`).
3. **Tracés SVG** : le moteur ne rejoue pas les animations CSS du SVG. Pour dessiner une carte ou une flèche au trait, passer par l'adaptateur GSAP de HyperFrames, ou rester en HTML : ticket T5. Je recommande de rester en HTML.
4. **Familles de sons** : le moteur v7 n'a qu'un tic de signature : ticket T8.
5. **Contrôle Style 2** (part du visage, durée des inserts, rouges simultanés, effet avant son mot) : ticket T9.
6. **Sons manquants** (papier, feutre, tampon dédiés) : à trouver dans une banque CC0 si tu le souhaites, avec ton accord ; d'ici là, les remplaçants des fiches.
7. **Sous-titres mot à mot** (le niveau 3 de la proposition v8) : utile au Style 1 comme au Style 2, mais non nécessaire pour le pilote.

## 5. Ce qui se passe après ton accord

1. Sonnet construit T0 à T4, T9 et T10 sur des pages d'essai, puis les images fixes du clip 3 (sans rendu complet).
2. Tu regardes les images fixes ; une seule ronde de corrections.
3. Rendu du clip 3, contrôles, envoi avec la comparaison v7.
4. Ta note. Si elle est d'au moins 9 : T5 à T8, puis clips 8 et 2. Sinon : on corrige la direction avant d'aller plus loin.

## 6. Ce que je ne sais pas, et qu'il faudrait savoir

- Qui dit le « Wow » final du clip 8 (à l'oreille).
- Si les organisateurs acceptent le détourage et les sous-titres faits par reconnaissance vocale (questions en attente).
- Comment le clip 1 a été vu au-delà des 1,3 K vues : la courbe de rétention dirait si les feuilles crème ont retenu ou fait décrocher, et donc si le monde Dossier doit être plein cadre ou en incrustation. Si tu as accès aux statistiques, la courbe vaut plus que mes estimations.

## 7. Fichiers de ce dossier

| Fichier | Contenu |
|---|---|
| `AUDIT_CURRENT_STYLE.md` | ce qui a été regardé, les mesures, les notes, les causes, ce qu'on garde |
| `REFERENCE_ANALYSIS.md` | chaque technique retenue : pourquoi elle marche, pour quel sens, dans quel clip, à quel coût ; ce qu'on évite |
| `CREATIVE_DIRECTION_STYLE_2.md` | l'idée, les quatre mondes, la doctrine des images, les douze pièces, les huit transitions, le récit, l'attention, le son, la différence avec le Style 1 |
| `CLIP_SELECTION.md` | la grille, le classement des 13 moments, l'ordre de production |
| `PRODUCTION_SHEETS/` | le modèle de fiche et les fiches des clips 3, 8 et 2 |
| `SONNET_EXECUTION_GUIDE.md` | les règles, les tickets à construire avec leurs tests, la procédure par clip, le protocole des images |
| `QUALITY_CONTROL_GUIDE.md` | six portes de contrôle, les seuils, la grille de note, les signes d'un rendu « IA » |
