# GTA6_LIVESTREAM : plan d'implémentation révisé (MVP)

18 nov. 2026. Fait suite à l'approbation de la direction technique (`PLAN_ADAPTATION.md`) avec six révisions. **En cas de différence, ce document fait foi.** Rien n'est implémenté ; la phase 1 ne démarre qu'après lecture de ce plan et du rapport de sécurité Git (`RAPPORT_SECURITE_GIT.md`).

Priorité : un flux de clipping GTA **qui marche et qui est fiable**, pas toutes les fonctions à la fois. Chaque phase livre quelque chose d'utilisable, avec ses critères d'acceptation, ses tests, la preuve que les profils podcast ne changent pas, et un court rapport.

---

## 1. Les six révisions, intégrées

### R1. Ne jamais prendre un visage de PNJ pour la facecam
La facecam n'est retenue que si **toutes** ces conditions tiennent (seuils dans `config/gta.yaml`, section `source_layout`) :
1. **Persistance sur tout le VOD** : un visage détecté dans le même rectangle sur au moins 60 % de 120 images réparties sur toute la durée (pas seulement autour d'un moment).
2. **Persistance à travers les coupes de jeu** : le rectangle garde un visage avant et après les changements de plan du gameplay (cinématiques, menus) ; un visage qui disparaît à chaque coupe est un PNJ.
3. **Stabilité géométrique** : centre et taille du visage peu dispersés (écart-type sous un seuil, en fraction de la largeur).
4. **Fond de la région stable** : autour du visage, la région varie peu dans le temps (une caméra fixe), alors que le gameplay varie beaucoup ; un rectangle aux bords persistants renforce la décision.
5. **Position plausible** : hors du centre de l'image par défaut (une facecam est rarement au centre) ; un visage central n'est accepté qu'avec les quatre critères précédents au-dessus d'un seuil plus strict.
6. **Contrôle par clip** : dans chaque clip, la région facecam doit encore contenir un visage la plupart du temps ; sinon les mises en page avec facecam sont refusées pour ce clip.

Sortie : `layout/source_layout.json` avec `confidence` et le détail de chaque critère, plus une planche d'images où le rectangle est dessiné, **à valider par un humain** comme un plan. Sous le seuil de confiance : aucune facecam, donc seules les mises en page gameplay (A sans incrustation, E). Le fichier reste modifiable à la main.

### R2. Suivi de l'action fondé sur la confiance, repli sûr sur `fit_blur`
- Le centre d'action est estimé (centroïde du mouvement sur la région gameplay) **avec une confiance par instant** : force du mouvement par rapport au bruit, cohérence du centroïde dans le temps, absence de panoramique global (si toute l'image bouge, la caméra du jeu tourne et le centroïde ne veut rien dire), part des images exploitables.
- Recadrage suivi seulement sur les plages où la confiance tient plus de 1,5 s au-dessus du seuil, avec hystérésis (pas d'aller-retour) ; ailleurs, **`fit_blur`** (l'image entière du jeu sur fond flou, existant et sûr).
- Le plan d'édition peut imposer `fit_blur` partout ; le QC compte la part du clip en repli et l'affiche.

### R3. La tolérance de synchro du chat est une mesure, pas un seuil fixe
Trois grandeurs distinctes, toutes mesurées et rapportées :
1. **Précision de l'horodatage source** : la milliseconde pour les replays YouTube et Twitch (champ d'offset), la seconde ou pire pour un fichier importé ; elle est lue sur les données (pas de chiffres après la virgule = précision 1 s) et enregistrée par message.
2. **Erreur de placement dans le clip** : écart entre l'instant source reporté dans le temps du clip monté et l'instant d'affichage ; tolérance = précision de la source + une image ; c'est **cela** que le QC vérifie.
3. **Retard naturel du chat** : les spectateurs voient le stream avec du retard et mettent du temps à écrire ; on l'estime par VOD (corrélation entre les pics de réactions du chat et les pics de réaction du streamer) et on le rapporte, sans jamais le « corriger » en avançant un message.

Règle d'affichage : un message s'affiche à son instant d'origine reporté ; on ne l'avance jamais (cela fabriquerait une anticipation) ; un message dont l'instant tombe dans une coupe est retiré, pas déplacé.

### R4. Vérification sémantique des prédictions du chat
Un message n'est une **prédiction confirmée** que si les cinq contrôles passent :
1. **Antériorité** : horodatage du message avant le début de l'événement (en temps vidéo).
2. **Même chose prédite** : l'objet et l'action du message correspondent à l'événement (ex. « il va se crasher » et un crash), vérifié par un lexique d'actions GTA en configuration (crash, police, mort, explosion, chute, arrestation…) **et** par l'agent, qui doit citer le message et la preuve de l'événement.
3. **Spécificité** : la même idée n'était pas répétée en boucle avant (fréquence de messages semblables dans les 5 minutes précédentes sous un seuil) ; « il va mourir » écrit chaque minute n'est pas une prédiction.
4. **Événement confirmé par une source indépendante** : la transcription du streamer ou la revue visuelle des planches par Claude, jamais l'agent seul.
5. **Fenêtre plausible** : l'événement arrive dans les 60 s (réglable) après le message.

Verdicts : `confirmed`, `unconfirmed`, `contradicted`, `ambiguous`, chacun avec ses preuves. Seul `confirmed` peut porter un clip au format `CHAT_PREDICTION` ; le vérificateur Python le bloque sinon.

### R5. Musique
- **Sélection automatique désactivée** dans la première version : le système ne choisit jamais une piste. La musique reste éteinte par défaut ; un humain peut l'activer dans un plan d'édition en nommant une piste précise de la bibliothèque, dont la licence est déclarée.
- **YAMNet n'est pas un détecteur de droits**, et ne sera jamais présenté ainsi : au mieux il dit « il y a probablement de la musique dans le son ». Le statut de droits ne vient que des métadonnées de licence ; le moteur écrit « musique probable dans la source : droits à vérifier par un humain », jamais « libre de droits » ni « droits détectés ».
- YAMNet n'est pas requis par le MVP (téléchargement seulement avec votre accord, plus tard).

### R6. Les 14 fichiers modifiés
Audit de propriété et de dépendances en lecture seule : voir `RAPPORT_SECURITE_GIT.md`. Rien n'est jeté, réinitialisé, écrasé, mis de côté ni commité sans votre accord explicite.

---

## 2. Les phases du MVP

Règles communes à chaque phase :
- seulement les changements nécessaires ; ajouts plutôt que modifications ; aucune dépendance nouvelle ; aucun téléchargement de modèle, de musique ou d'image sans accord ;
- tests existants et nouveaux lancés ; schémas régénérés et test de dérive vert ;
- **non-régression podcast** : les plans de rendu des fixtures existantes et les profils `hoodrich` et `generic` sont comparés à leur empreinte de la phase 0 (identiques au caractère près) ;
- un rapport court : fait, fichiers, tests, mesures, écarts, ce qui reste.

### Phase 0 · Sécurité Git et base de non-régression
| | |
|---|---|
| But | partir d'un état sûr et mesuré |
| Contenu | rapport de sécurité Git (fait) ; décision sur l'option de travail (voir le rapport) ; chemin du venv corrigé (avec votre accord) ; suite de tests lancée et chiffrée ; empreintes de référence des profils podcast (plans de rendu des fixtures, schémas, réglages chargés) |
| Acceptation | la suite de tests tourne de façon reproductible ; résultats de référence notés ; empreintes podcast enregistrées et vérifiées par un test ; aucune modification de vos 14 fichiers |

### Phase 1 · Ingestion du chat et Chat Intelligence
| | |
|---|---|
| But | le chat devient une donnée éditoriale fiable, sans rien inventer |
| Contenu | `chat_ingest.py` (replay YouTube, replay Twitch à vérifier sur un vrai VOD, import JSON ou CSV), `signals/chat.jsonl` validé, anonymisation stable (table des vrais pseudos séparée), précision d'horodatage par message (R3) ; `chat_features.py` (auteurs uniques, convergence, anti-spam, questions et réponses, candidats prédictions sans verdict) ; agent `chat` local avec preuves par identifiant de message ; contrats `ChatMessage`, `ChatWindow`, `ChatAssessment` ; commandes `clipper chat import` et `clipper chat analyze` |
| Acceptation | un replay YouTube réel déjà présent et des fixtures Twitch et CSV s'importent en `chat.jsonl` valide ; le spam ne domine jamais la réaction collective (test) ; aucun texte de message réécrit (test) ; sans chat, la chaîne continue (test) ; podcast inchangé |

### Phase 2 · Module `gta_moment_intelligence` et signaux de réaction
| | |
|---|---|
| But | voir ce qui se passe dans le jeu et chez le streamer, sans modèle lourd sur tout le VOD |
| Contenu | `source_layout.py` avec les six garde-fous R1 et sa planche de contrôle (le module en a besoin pour ne regarder que le gameplay) ; **module `gta_moment_intelligence`** (conception : `MODULE_GTA_MOMENT_INTELLIGENCE.md`) : étage 1 déterministe (mouvement compensé de la caméra, transitions, analyse d'image, transitoires sonores, contexte temporel), présélection, étage 2 par l'interface `VisualAssessor` (`ClaudeSkillAssessor` via une skill `/gta-moments`, `FakeAssessor` pour les tests), contrat `GtaMoment`, classement à facteurs séparés, doublons, cache par empreinte de la source ; trajectoire d'action avec confiance (R2), qui réutilise les mêmes mesures de mouvement ; agent `reaction` local, indépendant du module ; scores de détection ajoutés en champs facultatifs |
| Acceptation | les 10 tests du module passent (dont : panoramique seul = aucun moment ; preuve citant une image inexistante = refusée ; seconde exécution sans décodage ni évaluation) ; sur vidéos synthétiques, une facecam fixe est trouvée, un visage mobile ou coupé à chaque plan ne l'est jamais, une confiance faible donne « pas de facecam » ; un panoramique global donne une confiance faible et `fit_blur` ; le module n'importe aucun module humour, chat ou réaction (test) ; temps de calcul mesuré pour 3 h de vidéo synthétique ; podcast inchangé |

### Phase 3 · Sélection éditoriale GTA
| | |
|---|---|
| But | choisir les moments qui méritent d'être publiés, et dire pourquoi |
| Contenu | profil `GTA6_LIVESTREAM` (`editorial.yaml`) ; moments de `gta_moment_intelligence` lus par la fusion comme POI `gameplay_moment`, rapprochés des réactions, du chat, des prédictions vérifiées, de la transcription et de la heatmap (`correlations` avec preuves) ; un moment sans chat ni réaction verbale reste qualifié si son intérêt de gameplay est élevé ; catégories de POI et gating par configuration ; critères `narrative_completeness`, `standalone_clarity`, `payoff` (nouveau modèle de critères, l'ancien reste) ; motif du Critic `chat_without_value` ; vérification sémantique des prédictions (R4) ; blocages Python (pas de teaser, chat cité exactement, prédiction confirmée seulement) ; `clip_format` et `editorial_objective` facultatifs dans le plan ; structure narrative des bornes ; revue visuelle par Claude des seuls candidats présélectionnés ; section GTA de la skill `clip-analyze` |
| Acceptation | les 8 scénarios de test passent (voir `PLAN_ADAPTATION.md` § 10) ; une prédiction non confirmée ne donne jamais un clip `CHAT_PREDICTION` ; chaque clip retenu a une raison écrite ; podcast inchangé |

### Phase 4 · Compositions adaptatives et fil de chat HyperFrames
| | |
|---|---|
| But | un rendu 9:16 qui sert le moment |
| Contenu | mises en page `gameplay_pip`, `gameplay_facecam_stack`, `reaction_stack`, `gameplay_full` (les trois actuelles inchangées) ; composition à deux régions dans `compositor.py` ; règles de choix vérifiées par Python (pas de facecam : A avec incrustation, B, D refusés) ; gabarit `chat_feed` (HyperFrames) et section `chat` du plan d'édition (texte relu dans `chat.jsonl`, jamais écrit dans le plan) ; stratégies `GTA_RAW`, `GTA_STANDARD` (défaut), `GTA_ADVANCED` |
| Acceptation | tests de pixels (chaque région au bon endroit), repli `fit_blur` vérifié, chat affiché à l'instant mesuré (R3), un rendu de démonstration sur fixture ; podcast inchangé (empreintes) |

### Phase 5 · QC GTA et banc d'essai sur un vrai VOD
| | |
|---|---|
| But | prouver que le flux marche sur un vrai live |
| Contenu | contrôles GTA (facecam, part de gameplay, repli, synchro et fidélité du chat, lisibilité, chronologie, accroche fidèle, rien d'inventé, effets superflus) ; rapport QC par clip ; essai sur un VOD GTA 6 avec chat (source et téléchargement à votre accord) ; comparaison RAW, STANDARD, ADVANCED ; mesures de temps et de coût ; exemples de plans de clips et d'édition |
| Acceptation | rapport QC par clip ; au moins 5 clips proposés sur le VOD réel avec leurs raisons ; comparaison des trois niveaux rendue ; temps réels mesurés ; la note reste la vôtre |

**Hors MVP** (plus tard, si utile) : choix automatique de musique (désactivé, R5), YAMNet, modèle vision-langage local, sources Kick automatiques, composant Remotion.

---

## 3. Décisions appliquées (18 nov. 2026, sur « Continue »)
1. Option Git **B** : branche `gta6-livestream` dans `D:\clippingsystem\clipping-system-gta6`, créée depuis `075650e` ; la copie de travail d'origine et ses 14 fichiers modifiés ne sont pas touchés.
2. Venv **inchangé** : contournement `PYTHONPATH` (voir `RAPPORT_PHASE_1.md`).
3. `config/hardware.yaml` corrigé **dans la branche seulement**.
4. Réglages GTA dans un fichier séparé `config/gta.yaml` (au lieu de `pipeline.yaml`), pour que la configuration podcast reste identique.
5. La source réelle n'est utile qu'en phase 5 (téléchargement à votre accord).
