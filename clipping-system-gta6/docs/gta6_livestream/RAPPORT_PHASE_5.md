# Rapport : phase 5, partie 1 (contrôle qualité GTA et comparaison des stratégies)

19 nov. 2026. Branche `gta6-livestream`. **Rien n'est commité**, rien n'a été téléchargé. La partie 2 (essai sur un vrai live) attend votre accord : voir `ESSAI_VOD_REEL.md`.

## 1. Contrôle qualité GTA (`gta_qc.py`)
S'ajoute au contrôle existant de chaque rendu, **seulement** quand le plan de rendu porte `gta` (aucun changement pour un clip podcast). Ce sont des mesures, pas une note.

| Contrôle | Ce qui est vérifié | Niveau |
|---|---|---|
| `gta_facecam` | un visage est bien dans la région facecam **du rendu** (détecteur YuNet sur 6 images) | échec si absent |
| `gta_gameplay` | part du clip où le gameplay est visible (≥ 50 %, ≥ 20 % pour `STREAMER_REACTION`) | alerte |
| `gta_fallback` | part du suivi d'action passée en `fit_blur` (R2) | alerte au-delà de 50 % |
| `gta_chat_fidelity` | texte affiché identique à `chat.jsonl` ; messages retirés car dans une coupe | échec |
| `gta_chat_sync` | écart de placement ≤ précision de la source + 1 image (R3) | échec |
| `gta_chat_readability` | taille de police, temps d'affichage suffisant pour lire, longueur | alerte |
| `gta_chat_visible` | le cartouche apparaît bien dans le rendu à son instant (comparaison d'images) | alerte |
| `gta_chronology` | pas de teaser, passages dans l'ordre de la source | échec |
| `gta_claims` | allégations interdites du profil absentes (textes à l'écran, accroche, titre, légende) | échec |
| `gta_evidence` | chaque moment cité existe et a été regardé | alerte |
| `gta_effects` | stratégie GTA, musique avec licence, compte des effets | alerte |

`clipper gta qc <projet>` rassemble ces résultats dans `gta/qc_report.md` (un clip par ligne, seulement les contrôles en alerte ou en échec).

## 2. Comparaison RAW / STANDARD / ADVANCED (`gta_compare.py`)
`clipper gta compare <projet> <clip>` prépare trois variantes dans `gta/compare/<stratégie>/` :
- **seuls les médias lourds** (vidéo, son, mesures) sont liés physiquement : aucun espace en plus. Tous les petits fichiers sont **copiés**, pour qu'un rendu qui les réécrit ne touche jamais l'original. Le test vérifie que le plan d'édition d'origine est identique octet pour octet après la comparaison ;
- le plan d'édition est ramené aux limites de chaque stratégie (légendes, zooms, effets, motions, textes, transitions, musique), avec les quotas exacts du moteur ; le contenu choisi ne change pas ;
- trois aperçus rendus normalement (avec leur QC), une planche côte à côte (une colonne par stratégie) et un tableau des différences.

Démonstration sur le clip de test : GTA_RAW (légendes discrètes, 0 zoom, 0 effet, sans musique), GTA_STANDARD (légendes sobres, 1 zoom, 1 effet), GTA_ADVANCED (légendes en gras surlignées, 1 zoom, 1 effet).

## 3. Tests
| Contrôle | Résultat |
|---|---|
| `test_gta_qc.py` | **6 réussis** : clip GTA propre sans alerte ; citation réécrite et message en retard en échec ; teaser et allégation en échec, moment jamais regardé en alerte ; trop peu de gameplay et stratégie podcast en alerte ; rapport ; variantes conformes à chaque stratégie sans changer le contenu |
| Rendus réels (`-m slow`) | **réussis** : démonstration avec fil de chat HyperFrames et contrôles GTA (cartouches repérés à leur instant, synchro et fidélité du chat conformes) ; comparaison des trois stratégies rendue, original intact |
| Suite complète | **770 réussis, 0 échec**, 4 désélectionnés (2 tests GPU existants, 2 rendus HyperFrames réels lancés à part et réussis), 4 min 44 s ; empreintes podcast identiques |

## 4. Un défaut trouvé et corrigé
Les quotas de la comparaison étaient arrondis vers le bas : sur un clip court, la variante ADVANCED perdait son unique zoom. La comparaison applique maintenant la formule exacte du moteur (`_allowed_count`).

## 5. Ce qui reste (partie 2, à votre accord)
Essai sur un vrai live GTA 6 avec chat : au moins 5 clips proposés avec leurs raisons, rapport QC par clip, comparaison des trois niveaux, temps réels mesurés, exemples de plans. Voir `ESSAI_VOD_REEL.md` pour ce qu'il me faut.
