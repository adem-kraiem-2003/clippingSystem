# Rapport : phase 4 (compositions adaptatives et fil de chat HyperFrames)

19 nov. 2026. Branche `gta6-livestream`, dossier `D:\clippingsystem\clipping-system-gta6`. **Rien n'est commité**, rien n'a été téléchargé.

## 1. Garder le podcast identique
Le rendu podcast passe par les mêmes fichiers (`compositor.py`, `render.py`, `resolve.py`, modèles du plan d'édition et du plan de rendu). Trois précautions :
- **Champs GTA omis quand ils sont absents** : `RenderPlan.gta` et `EditPlan.chat` sont retirés de la sortie JSON quand ils valent `None`. Sans cela, l'empreinte de chaque plan de rendu podcast aurait changé, et toutes les approbations d'aperçu (liées à cette empreinte) auraient été perdues.
- **Extension après `resolve_edit`** (`gta_render.extend_render`) : pour un projet podcast, le plan de rendu est renvoyé **tel quel** (test : même objet, aucun champ `gta`) ; une mise en page GTA ou une section `chat` y est refusée.
- **Empreintes affinées** : une empreinte par clé de réglage et par stratégie (avant : une par section), prise **avant** tout changement de `styles.yaml` et vérifiée identique à l'ancienne sur toutes les autres parties (copie gardée : `tests/fixtures/podcast_fingerprint.phase0_grossier.json`). Les trois stratégies GTA sont des ajouts ; aucune stratégie, légende ou couleur podcast ne change.

## 2. Ce qui est fait
| Fichier | Rôle |
|---|---|
| `vocab.py` | mises en page `gameplay_full`, `gameplay_pip`, `gameplay_facecam_stack`, `reaction_stack` (les trois existantes inchangées) ; stratégies `GTA_RAW`, `GTA_STANDARD`, `GTA_ADVANCED` |
| `config/styles.yaml` | les trois stratégies GTA (RAW : coupes et cadrage seuls, sans musique ; STANDARD, par défaut : sous-titres sobres, au plus 2 zooms motivés par minute ; ADVANCED : plus de zooms et de coupes sur l'action). Musique jamais choisie automatiquement (R5) |
| `edit_schema.py` | section facultative `chat` : identifiants de messages, mise en valeur, raison ; **le texte n'est jamais écrit dans le plan** |
| `render_models.py` | `GtaRenderSpec` : régions facecam et gameplay, géométrie, points d'action, part en repli, fil de chat |
| `gta_render.py` (nouveau) | règles de choix, suivi de l'action et repli, report du chat dans le temps du clip |
| `chat_feed.py` (nouveau) | page HyperFrames du fil (animations CSS à délais fixes, rendu déterministe) et rendu WebM alpha mis en cache |
| `compositor.py` | composition à deux régions ; calque du chat |
| `render.py`, `resolve.py` | appel de l'extension ; rendu du fil à côté des motions ; libellés des nouvelles mises en page |
| `config/gta.yaml` (section `render`) | incrustation 30 %, facecam 35 % (B) ou 60 % (D), bande du chat, 3 messages visibles, 2,5 à 4 s chacun |

**Règles vérifiées par Python** (refus du plan de rendu) :
- incrustation et piles (A, B, D) : seulement avec une facecam trouvée **et validée**, encore présente dans ce clip (R1.6, d'après le suivi des visages de `edit prepare`) ;
- piles B et D : seulement si une réaction du streamer est mesurée dans le clip ;
- mise en page GTA ou chat sur un projet podcast : refusés.

**Rendu** :
- la région gameplay est le plus grand rectangle de l'image **sans la facecam incrustée** (sinon elle apparaissait deux fois) ;
- `gameplay_full` suit le centre de l'action seulement où la confiance tient (R2) ; ailleurs, `fit_blur`, et la part en repli est enregistrée ;
- incrustation dans le coin opposé à l'action.

**Chat (R3)** : texte relu dans `chat.jsonl` au moment du rendu ; instant d'origine reporté dans le temps du clip monté ; un message dont l'instant tombe dans une coupe est **retiré** (liste `dropped`), jamais déplacé ni avancé ; l'écart de placement est enregistré par message (au plus la précision de la source + une image) ; pas de pseudonyme affiché.

## 3. Tests
| Contrôle | Résultat |
|---|---|
| `test_gta_render.py` | **19 réussis** : pixels de chaque mise en page (gameplay seul ; incrustation dans le bon coin ; facecam en haut et gameplay en bas pour B et D, à la bonne proportion) ; région gameplay sans la facecam ; refus sans facecam validée (3 mises en page × 2 cas), facecam vide dans le clip, piles sans réaction, projet podcast ; repli `fit_blur` sans mesures, suivi là où la confiance tient ; chat à l'instant mesuré, message dans une coupe retiré, texte intact, message inconnu refusé ; 3 messages visibles au plus ; page HTML (texte échappé, instants) |
| Rendu de démonstration réel | **réussi en 25 s** (`-m slow`) : projet de test GTA, `gameplay_full` + 2 messages ; HyperFrames rend le fil, l'aperçu 540×960 est encodé, le cartouche apparaît à l'instant du message (comparaison d'images avant et après) |
| Tests de rendu podcast existants | réussis (63 avant la suite complète) |
| Suite complète | **764 réussis, 0 échec**, 3 désélectionnés (2 tests GPU existants et la démonstration HyperFrames, lancée à part), 3 min 15 s |
| Empreintes podcast | identiques à la référence |

Image de la démonstration : cartouche « LMAO he really did that » au-dessus des sous-titres, sur un gameplay en `fit_blur` (pas de mesure d'action pour ce projet de test, donc repli R2, comme prévu).

## 4. Écarts et limites
- **Fil de chat** : rendu par HyperFrames comme les motions, mais **hors du catalogue des motions** (`config/motions.yaml` non modifié) ; le catalogue sert aux motions ancrées sur les mots, le chat a son propre circuit.
- **Pas de pseudonyme** dans le fil : les vrais pseudos restent dans la table privée.
- **Contrôle de la synchronisation et de la fidélité du chat dans le rendu final** (QC) : prévu en phase 5 ; les écarts sont déjà enregistrés dans le plan de rendu.
- **Démonstration** sur la vidéo de test (`testsrc2`), sans facecam réelle : les mises en page avec facecam sont vérifiées par les tests de pixels, pas encore sur un vrai live.
- **Blocage du teaser au rendu** : le contrôle de la phase 3 (`gta plan-check`) le couvre ; pas encore de refus au moment du rendu.

## 5. Suite
Phase 5 : contrôles qualité GTA (facecam, part de gameplay, repli, synchro et fidélité du chat, lisibilité), rapport QC par clip, essai sur un vrai VOD GTA 6 avec chat (source et téléchargement à votre accord, et de la place à libérer sur D:), comparaison RAW / STANDARD / ADVANCED.
