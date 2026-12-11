# Rapport : fin de la phase 0 et phase 1 (ingestion du chat et Chat Intelligence)

18 nov. 2026. Branche `gta6-livestream`, dossier `D:\clippingsystem\clipping-system-gta6`. **Rien n'est commité** : tout le travail est dans les fichiers de la branche, en attente de votre relecture.

## 1. Mise en place (option B)
- Branche `gta6-livestream` créée depuis `075650e` dans un dossier séparé (`git worktree add`). La copie d'origine (`D:\clippingsystem\clipping-system`, branche `opencode/amelioration-choix-motion-16-styles-montage`) et ses 14 fichiers modifiés n'ont pas été touchés.
- **Médias** : `assets/` n'étant pas dans Git, les 571 fichiers de `broll/`, `music/` et `sfx/` ont été reliés au nouveau dossier par **liens physiques** (même fichier, aucun espace disque en plus, aucun original déplacé). Le filigrane et `motion_cache/` n'ont pas été repris.
- **`config/hardware.yaml` de la branche** : `projects_dir` et `assets_dir` pointent vers le dossier GTA, `hyperframes_bin` vers `D:/tools/hyperframes-0.8.141/...` (comme votre lot C).
- **Venv** : inchangé. Commandes à lancer avec `PYTHONPATH` (voir § 6).
- **Disque D:** : 4,7 Go libres (96 % plein). Un VOD de 3 h en 1080p pèse plusieurs Go : la place manquera en phase 5.

## 2. Phase 0 : terminée
| Élément | Résultat |
|---|---|
| Base de tests du dossier GTA (HEAD + chemins) | **654 réussis, 0 échec**, 2 désélectionnés (`slow`), 3 min 02 s |
| Empreintes podcast | `tests/fixtures/podcast_fingerprint.json` + `tests/test_podcast_fingerprint.py` : réglages chargés (sans les chemins de la machine), profils `generic` et `hoodrich`, les 8 schémas existants, et le plan de rendu résolu pour chacune des 8 stratégies sur la fixture de montage. Stable sur deux calculs. |

## 3. Phase 1 : ce qui est fait

### Fichiers
| Fichier | Rôle |
|---|---|
| `config/gta.yaml` (nouveau) | réglages GTA séparés de `pipeline.yaml` : fenêtres du chat, anti-spam, seuils des pics, lexique des réactions, formules d'anticipation, actions GTA |
| `src/clipper/gta_config.py` (nouveau) | chargement validé de `gta.yaml` (pydantic, clés inconnues refusées) |
| `src/clipper/chat_models.py` (nouveau) | contrats `ChatMessage`, `ChatWindow`, `ChatFeatures`, `ChatAssessment` (et leurs parties) ; aucun `clip_score` |
| `src/clipper/chat_ingest.py` (nouveau) | import : replay YouTube (format yt-dlp), commentaires Twitch (`content_offset_seconds`), CSV et JSON génériques ; anonymisation ; précision par message |
| `src/clipper/chat_features.py` (nouveau) | mesures sans modèle : pics de réaction collective, anti-spam, questions auxquelles le streamer répond, candidats prédictions |
| `src/clipper/chat_agent.py` (nouveau) | agent `chat` local (Ollama), preuves par identifiant de message, vérifiées en Python |
| `src/clipper/cli_chat.py` (nouveau) | commandes `clipper chat import` et `clipper chat analyze [--agent]` |
| `schemas/chat_*.json` (4 nouveaux) | schémas générés depuis les contrats (test de dérive vert) |
| `agent_contracts.py`, `cli.py`, `cli_common.py`, `tests/agent_fakes.py` (modifiés) | ajouts seulement : 4 schémas déclarés, commande `chat` enregistrée, 2 erreurs ajoutées aux erreurs utilisateur, marqueur de l'agent chat pour le faux client |

### Règles appliquées
- **Texte jamais réécrit** : le texte du message est gardé tel quel (espaces, majuscules, accents, symboles) ; les émojis YouTube sont rendus par leur caractère ou leur raccourci (`:yt-pog:`) et listés à part.
- **Anonymisation stable** : chaque auteur devient `viewer_` + 10 caractères (empreinte salée du compte). Les vrais pseudos, l'identifiant du compte et le sel ne sont que dans `signals/chat_authors.private.json`. Même les identifiants d'origine des messages sont remplacés par une empreinte (ils peuvent contenir l'identifiant de la chaîne).
- **Précision des horodatages (R3)** : lue sur la forme écrite de chaque horodatage (YouTube : 0,001 s ; Twitch ou fichier : selon les décimales, « 12 » = 1 s) et enregistrée par message ; le rapport d'import donne la répartition.
- **Anti-spam** : les réactions se comptent en **auteurs distincts** ; au-delà de 2 messages par auteur et par fenêtre de 5 s, ou en cas de répétition identique en moins de 30 s, les messages sont du spam.
- **Pic** : au moins 5 auteurs distincts et 2,5 fois la ligne de base des 5 minutes précédentes (médiane du VOD en début de live).
- **Prédictions** : seulement des **candidats sans verdict** (formule d'anticipation + action GTA), avec `prior_similar` (la même action déjà évoquée dans les 5 minutes avant), qui servira au contrôle de spécificité R4 en phase 3.
- **Sans chat** : `chat analyze` écrit « indisponible » et sort sans erreur ; la chaîne continue.

## 4. Tests et mesures
| Contrôle | Résultat |
|---|---|
| Nouveaux tests | **31 pour le chat** (import 16, mesures 11, agent 4) et 5 pour les empreintes podcast ; les 4 nouveaux schémas passent aussi les tests de contrats existants (dérive, objets fermés) |
| Suite complète après la phase 1 | **690 réussis, 0 échec** (654 de la base + 36 nouveaux), 2 désélectionnés, 2 min 59 s ; puis les 81 tests chat, contrats, empreintes, commandes et agents relancés sur la version finale du calcul des prédictions : tous réussis |
| Empreintes podcast | identiques à la référence de la phase 0 |
| Temps d'analyse | chat synthétique de 3 h, **103 916 messages, 4 000 auteurs : 1,4 s** (20,3 s avant optimisation du calcul de `prior_similar`) |
| Bout en bout | `chat import` puis `chat analyze` sur un projet de test : 41 messages, 17 spectateurs, 1 pic (9 spectateurs, rire), 1 candidat prédiction |

Critères d'acceptation de la phase 1 :
| Critère | État |
|---|---|
| Replay YouTube réel déjà présent | **non vérifié** : aucun des 5 projets existants n'a de chat (`*.live_chat.json` absent). Testé sur des replays synthétiques au format exact de yt-dlp. Un vrai replay demande un téléchargement (`clipper chat import <projet> --fetch`), à faire avec votre accord |
| Fixtures Twitch et CSV importées en `chat.jsonl` valide | fait (plus JSON générique) ; le format Twitch reste **à vérifier sur un vrai VOD** |
| Le spam ne domine jamais la réaction collective | fait (test : 200 « LOL » d'un seul auteur ne font aucun pic ; 12 auteurs en font un) |
| Aucun texte réécrit | fait (test sur YouTube, Twitch et CSV avec textes piégeux) |
| Sans chat, la chaîne continue | fait (test, y compris par la commande) |
| Podcast inchangé | fait (empreintes identiques) |

## 5. Écarts et limites
- **L'agent chat n'a tourné qu'avec le faux client** des tests (aucun appel à Ollama dans cette phase). Le premier essai réel sur le modèle installé reste à faire.
- **Retard naturel du chat (R3.3)** : pas encore mesuré ; il faut les signaux de réaction du streamer (phase 2).
- **Chat pas encore branché** sur la chaleur des signaux ni sur la fusion des candidats : c'est la phase 3. `signals.py` n'a pas été modifié et lit toujours le replay YouTube comme avant.
- **`clipper.exe`** reste cassé tant que le venv pointe vers l'ancien dossier.
- **Lexique** : anglais (chat américain) et quelques formes françaises ; à ajuster après lecture d'un vrai chat GTA.

## 6. Lancer les commandes (venv inchangé)
Depuis `D:\clippingsystem\clipping-system-gta6`, dans Git Bash :
```bash
export PYTHONPATH="D:/clippingsystem/clipping-system-gta6/src"
/d/clippingsystem/clipping-system/.venv/Scripts/python.exe -m pytest -q
/d/clippingsystem/clipping-system/.venv/Scripts/python.exe -c "from clipper.cli import app; app()" chat import <projet> --file <chat>
```

## 7. Suite
Phase 2 : `source_layout` (garde-fous facecam R1), module `gta_moment_intelligence` (étage 1 déterministe, présélection, `VisualAssessor`), suivi de l'action avec repli `fit_blur` (R2), agent `reaction`.
