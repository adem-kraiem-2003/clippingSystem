# Rapport : phase 2 (module gta_moment_intelligence, facecam, suivi de l'action, réactions)

19 nov. 2026. Branche `gta6-livestream`, dossier `D:\clippingsystem\clipping-system-gta6`. **Rien n'est commité.** Aucun modèle, aucune musique, aucun fichier externe téléchargé.

## 1. Ce qui est fait

### Fichiers
| Fichier | Rôle |
|---|---|
| `src/clipper/gta_moment_intelligence/` (nouveau paquet) | le module : `contracts.py` (contrat `GtaMoment`, `MomentSet`, `VisualAssessment`), `measures.py` (étage 1, mesures image et son), `windows.py` (étage 1, décisions et présélection), `assessor.py` (étage 2 : `VisualAssessor`, `ClaudeSkillAssessor`, `FakeAssessor`, vérifications), `ranking.py` (classement, rareté, doublons), `pipeline.py` (entrée `analyze_moments`, cache, dossiers) |
| `src/clipper/source_layout.py` (nouveau) | repérage de la facecam avec les six garde-fous R1, planche, validation humaine, contrôle par clip |
| `src/clipper/action_track.py` (nouveau) | suivi de l'action avec confiance et repli `fit_blur` (R2) |
| `src/clipper/reaction_signals.py`, `reaction_models.py`, `reaction_agent.py` (nouveaux) | indices vocaux sans modèle, agent local `reaction` |
| `src/clipper/cli_gta.py` (nouveau) | `clipper gta layout`, `gta layout-approve`, `gta moments`, `gta track`, `gta reactions [--agent]` |
| `.claude/skills/gta-moments/SKILL.md` (nouveau) | étage 2 : Claude regarde les dossiers d'images et écrit les évaluations |
| `config/gta.yaml`, `gta_config.py` (complétés) | sections `source_layout`, `moments`, `action`, `reaction` |
| `schemas/` (5 nouveaux) | `gta_moment`, `gta_moment_set`, `gta_visual_assessment`, `source_layout`, `reaction_assessment` |
| `agent_contracts.py`, `cli.py`, `tests/agent_fakes.py` (modifiés, ajouts seulement) | schémas déclarés, commande `gta` enregistrée, marqueur de l'agent `reaction` pour le faux client |

### Comportement
- **Étage 1, sans modèle** (4 images/s, 320 px, facecam masquée) : mouvement de caméra (corrélation de phase) puis mouvement propre **après compensation** ; coupes ; flashs (saut de lumière qui retombe) ; flashs chauds ; gyrophares (rouge qui monte quand le bleu baisse) ; transitoires sonores et sauts de sonie, atténués quand le streamer parle (d'après les silences mesurés, sans lire le texte) ; écrans noirs et menus figés exclus. Chaque valeur est comparée aux 60 s précédentes.
- **Fenêtre** : seulement si deux familles de signaux s'accordent. Fenêtres proches fusionnées (8 s). **Présélection** : 12 par heure, à tour de rôle par famille principale.
- **Étage 2** : pour chaque fenêtre présélectionnée, un dossier (12 images de 8 s avant à 6 s après le pic, une planche, une demande). Claude les regarde dans `/gta-moments` et écrit `assessment.json`. Python refuse : une image citée qui n'existe pas ou à un autre instant, des horodatages hors du dossier ou dans le désordre, toute affirmation sur le son ou la parole. Une seule correction, puis refus.
- **Sans évaluation** : le moment sort quand même, en `unclassified`, confiance plafonnée à 0,4, marqué « à regarder ».
- **Classement** : six facteurs gardés séparés, ordre par moyenne pondérée (poids égaux) ; rareté = première occurrence d'une catégorie plus rare que les suivantes. **Doublons** : chevauchement de plus de 50 % ou pics à moins de 8 s dans la même catégorie ; une poursuite qui finit en crash reste une poursuite, avec le crash comme pic. Aucun `clip_score`.
- **Cache** : mesures par empreinte de la source (taille, durée, trois blocs de 1 Mo) et réglages ; évaluations par empreinte, fenêtre, règles, évaluateur et version des consignes. Seconde exécution : ni décodage, ni extraction d'images, ni évaluation.
- **Facecam (R1)** : 120 images sur tout le VOD, détecteur YuNet existant ; persistance ≥ 60 %, persistance à travers les changements de plan, stabilité ≤ 2 % de la largeur, fond stable autour du visage, seuils plus stricts au centre ; confiance < 0,7 = aucune facecam. Le fichier précédent est gardé (`source_layout.avant_<date>.json`) ; **la validation est une commande de l'utilisateur** (`gta layout-approve`).
- **Suivi de l'action (R2)** : confiance = force du mouvement × cohérence du centre × absence de panoramique × image exploitable ; suivi seulement sur des plages de plus de 1,5 s, avec hystérésis ; ailleurs `fit_blur`, et la part en repli est rapportée.
- **Réaction** : un indice = au moins trois mots nettement plus forts que la voix habituelle, ou un marqueur (« no way », « oh my god »…) dont les mots sont eux-mêmes dits plus fort. L'agent `reaction` cite la transcription mot pour mot et dit quand l'indice n'est que sonore.

## 2. Tests et mesures
| Contrôle | Résultat |
|---|---|
| Tests du module (`test_gta_moments.py`) | **16 réussis** : les 10 de la conception, plus indépendance, correction acceptée, attente sans évaluation, poursuite + crash, affirmation sonore refusée, circuit complet de la skill |
| Facecam (`test_source_layout.py`) | **10 réussis** : facecam fixe trouvée ; PNJ intermittent, visage mobile, visage qui dérive, visage central sur fond changeant, aucun visage : jamais de facecam ; contrôle par clip ; historique et validation humaine |
| Suivi de l'action (`test_action_track.py`) | **5 réussis** : action stable suivie ; panoramique global = confiance nulle et `fit_blur` ; éclairs de confiance trop courts = `fit_blur` ; écran noir jamais suivi ; objet réel suivi de gauche à droite |
| Réaction (`test_reaction.py`) | **6 réussis** |
| Suite complète | **726 réussis, 0 échec**, 2 désélectionnés, 3 min 14 s ; puis, après l'ajout du test du circuit de la skill et le passage du décodage au processeur, les 96 tests GTA, chat, contrats, empreintes et commandes : tous réussis |
| Empreintes podcast | identiques à la référence de la phase 0 |
| Bout en bout | `gta layout` (YuNet réel, vidéo sans visage : aucune facecam), `gta moments` (1 fenêtre, 1 dossier à regarder), `gta track` (repli `fit_blur` 73 %) |
| Temps pour 3 h | vidéo synthétique de **3 h en 720p30** (motif `testsrc2`) : image **2,9 min**, son **9 s**, décisions **0,5 s** ; 43 200 images, 125 fenêtres, 36 présélectionnées (12 par heure). En **1080p60**, 5 min mesurées en 12 s, soit **environ 7 min pour 3 h** (extrapolation). Plus, au premier passage seulement, environ 12 extractions d'image par fenêtre présélectionnée |
| Décodage matériel | mesuré **plus lent** (36 s contre 12 s pour 5 min de 1080p60) : réglage par défaut passé à `hwaccel: null` (processeur) |

## 3. Deux défauts trouvés et corrigés pendant la phase
- **Corrélation de phase d'OpenCV** : elle applique la fenêtre de Hann **dans les tableaux d'entrée** quand l'image n'a pas besoin de bourrage ; l'image gardée pour la comparaison suivante était abîmée. On lui passe des copies.
- **Gyrophares** : les couleurs fixes du décor masquaient l'alternance, puis un panoramique sur un décor coloré créait de fausses alternances. On compare maintenant à la moyenne des secondes voisines et on exige des variations opposées du rouge et du bleu (seuils 0,4 % de l'image, 4 changements en 3 s).

## 4. Écarts et limites
- **Rien n'a tourné sur un vrai live GTA** : tous les seuils sont réglés sur des vidéos synthétiques. Leur précision réelle se mesurera en phase 5.
- **Test 8** (« moment sans chat ni parole présent dans la présélection de la fusion ») : vérifié côté module (un moment fort sort en tête sans chat ni transcription). Le rapprochement par la fusion est la phase 3.
- **« Scores de détection en champs facultatifs »** des contrats existants : reporté à la phase 3, où la fusion les lit ; les ajouter maintenant aurait changé les schémas podcast sans usage.
- **Agents `reaction` et `chat`** : testés seulement avec le faux client, jamais avec Ollama.
- **Facecam** : décision testée avec un faux détecteur (carrés magenta) ; le détecteur YuNet réel n'a vu qu'une vidéo sans visage.
- `clipper.exe` reste cassé tant que le venv pointe vers l'ancien dossier.

## 5. Suite
Phase 3 : profil éditorial `GTA6_LIVESTREAM`, fusion des moments (POI `gameplay_moment`) avec réactions, chat, prédictions vérifiées (R4), transcription et heatmap ; critères de sélection ; blocages Python.
