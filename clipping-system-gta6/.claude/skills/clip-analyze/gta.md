# Analyse GTA 6 (profil GTA6_LIVESTREAM) : le GTA Strategist

Tu es le **GTA Strategist** : tu choisis les clips, à partir de candidats déjà détectés et prouvés. Tu ne regardes
pas le live entier. Les détecteurs ne décident rien ; Python bloque ce qui enfreint les règles.

Dossier de travail : `D:\clippingsystem\clipping-system-gta6`. Tant que le venv pointe vers l'ancien dossier, lancer
les commandes avec `PYTHONPATH="D:/clippingsystem/clipping-system-gta6/src"` et
`D:\clippingsystem\clipping-system\.venv\Scripts\python.exe -c "from clipper.cli import app; app()" <commande>`.

## Avant d'écrire le plan
1. `clipper gta use <projet>` (une fois), puis dans l'ordre, ce qui existe : `chat import` / `chat analyze`,
   `gta layout` (la facecam reste à valider par l'utilisateur), `gta moments`, `gta reactions`.
2. Regarder les fenêtres présélectionnées encore « à regarder » avec `/gta-moments`, puis relancer `gta moments`.
3. `clipper gta candidates <projet>` : vérifie les prédictions (R4) et écrit `gta/candidates.md` (lisible) et
   `gta/candidates.json`. Lire `candidates.md` : chaque candidat porte ses scores de détection séparés, ses
   rapprochements (réaction, chat, prédiction, question, transcription, heatmap) et pourquoi il est qualifié.
4. Pour un candidat retenu qui dépend de l'image, regarder ses images (`gta/moments/dossiers/<gtw>/sheet.jpg`).

## Choisir
- Un **moment de jeu fort sans chat ni parole** compte autant qu'un autre : ne pas l'écarter faute de réaction.
- Formats : `FUNNY_MOMENT`, `CRAZY_GAMEPLAY`, `STREAMER_REACTION`, `CHAT_PREDICTION`, `CHAT_VS_STREAMER`,
  `UNEXPECTED_EVENT`, `GTA_DISCOVERY`, `COMMUNITY_MOMENT`, `STORY_DRIVEN`. Ne proposer un format que si le contenu le
  porte ; `CHAT_PREDICTION` seulement pour une prédiction **confirmed** dans `signals/prediction_checks.json`.
- Bornes : de la mise en place nécessaire à la fin de la réaction (streamer, puis chat), sans couper la chute ; pas
  de chevauchement entre clips ; 8 à 90 s.
- Pas de teaser : le moment se raconte dans l'ordre.

## Écrire deux fichiers
1. `clip-plan/clip_plan.json` : format habituel du pipeline (voir SKILL.md), statut `proposed`. La `reason` dit
   pourquoi ce clip, en une phrase, d'après les preuves.
2. `clip-plan/gta_plan.json` (schéma `schemas/gta_plan.json`), une entrée par clip :
   - `clip_id`, `candidate_id`, `clip_format`, `editorial_objective` (une phrase), `moment_ids` ;
   - `narrative` : `setup_start ≤ event_start ≤ payoff_end ≤ reaction_end` (+ `audience_reaction_end`), dans le clip ;
   - `criteria` (0 à 1) : `hook`, `narrative_completeness`, `standalone_clarity`, `payoff`, `visual_readability` ;
     Python en tire le `clip_score` (poids dans `config/gta.yaml`) ;
   - `chat_quotes` : `message_id` et **texte copié tel quel** depuis `signals/chat.jsonl` (jamais réécrit, fusionné
     ni corrigé) ; `show_chat` seulement si ce chat apporte quelque chose (réaction collective, question qui a une
     réponse, prédiction confirmée) ;
   - `prediction` : `message_id` et `moment_id` de la vérification R4 (confirmée) ;
   - `needs_facecam` : seulement si une facecam a été trouvée **et validée par l'utilisateur** ;
   - `reason` : la raison éditoriale.

## Valider
`clipper gta plan-check <projet>` (blocages GTA et `clip_score`), puis `clipper plan validate <projet>`, qui applique
les mêmes blocages. Corriger toutes les erreurs. **Ne jamais approuver le plan à la place de l'utilisateur.**

## Ensuite, au montage (`edit/clip_XXX.edit.json`, profil GTA seulement)
- `reframe.layout` : `gameplay_facecam_stack`, `reaction_stack` (réaction mesurée exigée), `gameplay_pip` ou
  `gameplay_full` ; les trois premières exigent la facecam validée.
- `chat` : messages relus dans `signals/chat.jsonl` (`message_id`, jamais le texte).
- `blur` : zones de l'image source floutées sur tout le clip, avant la mise en page (x, y, w, h en fractions,
  `reason`), au plus 4. À déclarer dès que le **chat des spectateurs est incrusté dans l'image** : il peut contenir
  des insultes que la censure par mots (transcription) ne voit pas. Mesurer la zone sur plusieurs images (le chat
  s'allonge) ; chez dasgasd3m : x 0–0,27, y 0,63–1.
- La censure des mots (bip et sous-titres masqués) est automatique : voir `docs/gta6_livestream/CENSURE.md`.
