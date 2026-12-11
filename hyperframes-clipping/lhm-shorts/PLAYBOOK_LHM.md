# Playbook LHM : la recette à refaire sur le prochain épisode

Écrit le 4 nov. 2026. L'utilisateur a d'abord dit que `lhm_01` était le mauvais épisode, puis a demandé son dossier de publication : `D:/hyperframes-clipping/LHM_PUBLICATION_episode_01/`. **Brief complet et 3 guides : `BRIEF_LHM.md`.**
Tout ce qui suit reste valable : le style, les règles et les outils ne dépendent pas de l'épisode, sauf ce qui est listé au §7.

Archive en lecture seule : `D:\hyperframes-clipping\lhm-recette_archive_2026-11-04\`.

## 1. Règles de la campagne (ClipLaunch, « Let Him Mansplain »)

- $1,25 pour 1 000 vues, 300 $ maximum par clip, budget 10 500 $.
- Sources : bibliothèque Frame.io (pleine qualité) ou YouTube @lethimmansplain. **Prendre l'original de Frame.io** : le fichier du premier essai faisait 0,98 Mb/s, image molle.
- `@lethimmansplain` dans la **première ligne** de chaque légende ou description (pas obligatoire dans le titre YouTube).
- Hashtags autorisés : `#lethimmansplain` + 2 (`#hottakes #podcast`).
- Pas d'allure de publicité, pas de clickbait, pas de faux contexte : légendes exactes.
- En ligne 30 jours minimum ; 5 publications au plus du même clip ; 40 % d'audience américaine.
- Compte dédié encouragé (`@lethimmansplainclips`, `@lhmclips`), chauffe de 3 jours obligatoire, soumission dans les 30 minutes : voir `BRIEF_LHM.md`. Les pages Notion se lisent dans le navigateur intégré (faire une capture pour réveiller la page).
- À privilégier : 2 invités ou plus par clip, humour, grosses réactions, vérités qui claquent.

## 2. Contraintes fixées par l'utilisateur

**La typographie est une règle de campagne, pas une variable d'expérimentation.** Police, style, tailles, couleurs, règles de mise en évidence, positions, marges et animations ne bougent pas.
`score_lhm.py` le vérifie (empreinte `bbbc970b`).

- Ne pas refondre le pipeline ni modifier le scoring sans justification.
- Ne pas inventer de contenu ; ne pas altérer la voix originale.
- Ne pas multiplier les sons ; pas de zooms systématiques ; pas les mêmes animations partout.
- Préserver les fichiers des autres campagnes.
- **Méthode** : audit → diagnostic → plan → prototype sur un clip → comparaison → validation → déploiement. Étendre seulement après validation du prototype.
- **Note** : jamais 9/10 parce que les tests passent. Sans avis humain, plafond à 8.
- **Pas de motion graphics pour cette campagne.** Les graphismes de chiffres dits à voix haute sont tolérés (décision du 3 nov. : gardés).
- Aucun téléchargement sans accord (nom, source, taille). Rien de publié ni commité sans demande.
- Avis de l'utilisateur sur la v2 : 8/10, « le thème et le zoom et sfx il est jolie ».

**Accroche** : uniquement des paroles réellement dites, sens d'origine préservé, pas de contexte déformé, timestamps et synchro préservés, pas de répétition inutile du même passage.

## 3. Le style validé

### Typographie (choix B de l'utilisateur, 2 nov.)
Copie du style des clips officiels de la page. Le code fait foi : `LHM_CSS` dans `tools/build_lhm.py`.

| Élément | Réglage |
|---|---|
| Police | « Serif » = Georgia gras italique (`assets/fonts/georgiaz.ttf`) |
| Sous-titres | 96 px, blancs, minuscules, 1 à 2 mots (14 caractères au plus), y 1200, sur la poitrine |
| Mot fort | rose du logo `#FF8FB4` (`tones` par clip) |
| Accroche ligne 1 | serif italique 74 px, y 900 |
| Accroche ligne 2 | pastille rose `#F2508B`, « Black » 30 px, majuscules |
| Cartouche de nom | y 1440 |
| Barre du haut | « Let Him Mansplain », y 120 |
| Apparition d'un mot | 0,18 s, légère montée |
| Ombre | forte et sombre, à cause de la robe à fleurs |

### Caméra (`tools/camera_lhm.py`)
Le cadre suit le sens de la conversation, pas chaque coupe.
- Plan moyen 1,00 et plan rapproché 1,13 en alternance par personne : une coupe dans un même plan change le cadre et passe inaperçue.
- Plan rapproché aussi sur l'ouverture à froid et sur un moment d'intensité 3.
- Affirmation ou émotion : poussée lente jusqu'au mot, tenue, puis retour lent.
- Chute : petit punch. Humour : punch court. Réaction : micro-zoom. Plan large : poussée très lente.
- La tête est suivie à 2 images/s, avec un garde-fou pour le front et les joues. Échelle maximale 1,24.

### Son (`tools/sfx_lhm.py`, fonction `plan_v2`)
- Sons tirés du sens, pas des coupes. **Jamais sur une coupe.** 6 au plus par clip, espacés de 2 s, au moins 6 dB sous la voix locale.
- Rôles : transition (whoosh), affirmation (sub), chute (impact), montée courte avant une chute de niveau 3, humour (pop), étiquette de nom, fin.
- Pas de musique. Sujet sensible : moins de sons, pas de montée.
- Son de fin varié selon le clip (tink, chime, pop ou rien).
- **« Faah »** (`assets/sfx_web/fah_1.wav`, Myinstants, licence inconnue) : rare, 1 par clip au plus et pas dans tous, seulement après une vraie phrase choc, dans la vraie pause de la source, jamais sur la voix. Dans les fiches : moment de nature `shock`.
- Mastering : −14,3 à −14,6 LUFS (`tools/master.py`).

### Montage
- Durée utile : 25 à 45 s, phrases complètes. Ne pas couper une idée pour tenir la durée.
- Ouverture à froid seulement si c'est une phrase de 4 s au plus qui revient au moins 8 s plus tard.
- La fin tombe sur une vraie fin de phrase. Carte de fin après le dernier mot, dernière image tenue 1,4 s.
- Pauses retirées au-delà de 0,45 s, hésitations (« um », « uh ») et mots doublés retirés. Les flashs de moins de 0,35 s sont figés.

## 4. Pipeline, du fichier brut aux clips

`NN` = numéro de l'épisode. Les commandes se lancent depuis `D:\hyperframes-clipping\lhm-shorts`. `PY` = `D:\clipping-system\.venv\Scripts\python.exe`.

1. Copier l'épisode dans `assets/raw/lhm_NN.mp4`.
2. `PY tools/reframe_lhm.py NN` : recadrage vertical, environ 7 min.
3. Régler `OUTFITS` et `WIDE_BOARD` pour l'épisode dans `tools/shots_lhm.py`, puis `PY tools/shots_lhm.py NN`.
4. `PY tools/reframe_lhm.py NN --render`.
5. `PY tools/transcribe_local.py assets/source/lhm_NN.mp4`.
6. `python -X utf8 -I tools/align_lhm.py NN` : alignement forcé, écrit `lhm_NN_words_aligned.json`.
7. Choisir les moments (`CLIP_PLAN_LHM.md`, à faire valider), puis écrire les fiches dans `CLIPS` (§5).
8. `python -X utf8 tools/build_lhm.py <ids> --heads`, puis `PY tools/heads_lhm.py NN review/heads_ranges.json` (35 min environ pour 19 clips).
9. Un prototype : `bash tools/render_lhm.sh NNa3`. **Attendre la validation.**
10. Le lot, détaché et en deux moitiés : `nohup bash tools/render_lhm.sh <ids> > review/log.txt 2>&1 &` puis `disown`. 19 clips ≈ 1 h.
11. Contrôles du §6, puis `python -X utf8 tools/publish_lhm.py`. Ajouter les nouveaux clips à la liste de ce script.

## 5. Écrire une fiche de clip

**Attention aux clés.** Le code génère la version 3 à partir de chaque fiche `v2=True` en remplaçant le dernier caractère de la clé par 3.
Écrire donc la fiche sous `02a2` et rendre `02a3`. Une clé `02a` avec `v2=True` donnerait une clé cassée.

```python
"02a2": dict(v2=True, snap="gap", keep=[(997.62, 1041.55)],      # plages de la source, en secondes
             hook=("Paroles dites", "Deuxième ligne"), hook_fs=52,
             names=[("lily", None)], zooms=[], pops=[],
             beats=[("phrase dite", "statement", 2), ("autre phrase", "payoff", 3)],
             tones={"mot": "red"}),
```

- `cold=(début, fin)` : ouverture à froid. `duo` et `duo_until` : graphisme de chiffres dits.
- `beats` : nature parmi `statement`, `payoff`, `emotion`, `humor`, `shock`, intensité de 1 à 3.
- `V3_OVERRIDES` : tout ce que l'alignement ne peut pas décider seul.
  - Plages : drapeaux `"s"` (début exact), `"e"` (fin exacte), `"se"`.
  - `word_fix={début_aligné: "texte"}` corrige un mot ; `(début, fin)` le déplace ; `None` le retire.
  - `word_add=[{"text", "start", "end"}]` ajoute un mot dit que Whisper a raté.

## 6. Contrôles avant de dire « fini »

1. Comparer le texte monté avec celui de la version d'avant.
2. Vérifier les bornes : aucun mot aligné rogné au début ou à la fin d'un passage.
3. `python -X utf8 tools/check_words_lhm.py <ids>` : relire les alertes, les comparer à ce que le modèle lit.
4. Lire tous les chiffres contre le son (Whisper écrit « 100 » pour « hundred percent »).
5. `tools/qa_sfx_lhm.py`, déjà lancé par `render_lhm.sh` : chaque clip doit finir sur « ok ».
6. `python -X utf8 tools/score_lhm.py <ids>` : typographie conforme, défauts listés.
7. `python -X utf8 tools/sheet_lhm.py <ids>` : regarder la planche (elle s'écrit sous `review/lhm_v2_sheet.jpg`).
8. Dire ce qui n'a été vérifié que par le modèle : l'oreille de l'utilisateur reste le dernier contrôle.

## 7. Ce qui change à chaque épisode

- `OUTFITS` et `WIDE_BOARD` dans `tools/shots_lhm.py` : tenues et décor.
- `NAMES` dans `tools/build_lhm.py` (l'invité : James, « 23 · Dallas, Texas », n'était valable que pour `lhm_01`).
- `PROPER` dans `tools/build_lhm.py` : noms propres à garder en majuscule.
- `CLIPS`, `V3_OVERRIDES`, et la liste des clips de `tools/publish_lhm.py`.
- Si le décor ou les tenues sont clairs, vérifier que l'ombre des sous-titres reste lisible, sans toucher à la typographie.

## 8. Leçons de cette première passe

- **Vérifier d'abord que c'est le bon épisode**, avant toute analyse : titre, invité, lien Frame.io, avec confirmation de l'utilisateur.
- Ne jamais écrire « aucun mot coupé » d'après un profil d'énergie : le vérifier avec le modèle. Cette erreur a laissé « for marriage » hors du son de 01i2.
- Whisper dérive de 0,2 à 0,5 s près des pauses, étire des mots sur les silences, rate des passages entiers (1,8 s dans 01m) et confond des mots (« no » pour « own »).
- ffmpeg `silencedetect` mange les fins de mots douces : utiliser l'énergie RMS à −55 dB (`rms_silences`).
- L'alignement rate les mots sous les rires et comprime les chiffres : corriger avec `word_fix`.
- Un son qui décroît (faah) se règle sur son pic soutenu, pas sur sa moyenne.
- `master.py` passe en mode dynamique : mesurer le niveau sur le master final.
- Le montage ajoute parfois une image par passage : sous-titres 50 à 80 ms en avance sur les clips très coupés. Accepté.
- Tâches longues : `nohup … &` + `disown` ; les tâches au premier plan se font tuer.

## 9. Publication : titres, descriptions, tags

Générateur : `tools/publish_lhm_pro.py` (`--check` pour contrôler seulement). Pour un nouvel épisode, ajouter ses clips dans `CLIPS` et changer `OUT`.

- **Tags YouTube** : uniquement des mots-clés mesurés par vidIQ (`vidiq_keyword_research`, pays US), rangés dans `KEYWORDS` avec leur score. Jamais des phrases inventées : c'est ce qui faisait des scores bas sur Juvon.
- **Meilleurs mots-clés mesurés** : `let him mansplain` 68 (+1 004 %, concurrence 37), `relationship advice` 67, `relationships` 64, `what men want` 62 (+170 %), `christian shorts` 62 (+63 %).
- **Exclus** : mots très cherchés mais hors sujet (`mgtow`, `blackpill`, `sigma`). `charlie kirk` n'est pas utilisé : le nom de famille n'est jamais dit dans l'épisode.
- **TikTok et Instagram** : un seul champ de texte, le « titre » est la première ligne. Tag du brief dedans, 125 caractères au plus.
- **Instagram** : 5 hashtags au plus depuis déc. 2025. Mots cherchés écrits dans le texte, une seule demande, pas de lien.
- **Attribution** : vérifier qui parle avec `screen_shots`. La première version attribuait 01j à James alors que c'est Lily Kate.
- **Skills** : `ig-caption` (son `caption.py` sert de contrôle), `ig-human`, `ig-reel`, `ig-repurpose`, `ig-viral`, installées dans `~/.claude/skills` depuis `Jakeschincariol/instagram-agent-skill` (MIT).
- **Crédits vidIQ** : 5 par appel. Compter 6 recherches de mots-clés, puis tester seulement quelques titres. Il restait 73 crédits le 4 nov. (recharge le 1er déc.).

## 10. Pistes vers 9,5/10 encore ouvertes

1. Source plus nette (original Frame.io).
2. Durées de 25 à 45 s, les clips de 50 s et plus étant à resserrer.
3. Phrase la plus forte dans la première seconde, avec test A/B d'accroches.
4. Chaîne de voix.
5. Un recadrage doux dans les plans longs (12 à 17 s sans changement de cadre sur 6 clips).
6. Données de rétention réelles après publication.

## 11. Ce qui reste à obtenir de l'utilisateur

La deuxième vidéo, le minimum de vues de la campagne et la décision sur les miniatures.
