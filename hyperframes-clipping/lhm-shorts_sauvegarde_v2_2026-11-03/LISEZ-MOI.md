# Sauvegarde de la version 2 des clips « Let Him Mansplain » (3 nov. 2026)

Copie de sécurité faite **avant les améliorations suivantes**, à partir de `D:\hyperframes-clipping\lhm-shorts\`. Rien n'a été écrasé :
le projet d'origine n'est pas modifié. Les fichiers de cette copie sont en lecture seule.

## État sauvegardé
- **19 clips en version 2** : `01a2`, `01b2`, `01c2`, `01d2`, `01e2`, `01f2`, `01g2`, `01h2`, `01i2`, `01j2`, **`01k12`** (clip 01k1), **`01k22`** (clip 01k2),
  `01l2`, `01m2`, `01n2`, `01o2`, `01p2`, `01q2`, `01r2`.
- Contrôle des sons : 19 sur 19 conformes (marge sous la voix de 5,9 à 7,1 dB, −14,3 à −14,6 LUFS).
- Typographie conforme (empreinte `bbbc970b`). Notes proposées par les indicateurs : moyenne 7,47 (plafonnées à 8).
- « Faah » sur deux clips : 01e2 (15 s) et 01d2 (8 s), niveau A (6 dB sous la voix de la phrase).
- Décisions encore ouvertes : garder le « faah » sur 01d2 ; clips plus longs (01d, 01k1, 01k2, 01l, 01m) ; notes à l'œil et à l'oreille.
- Rien n'est publié ni commité.

## Contenu
| Dossier ou fichier | Contenu |
|---|---|
| `finals_lhm\` | les 19 fichiers finaux de la version 2 (`lhm_<id>_master.mp4`, −14 LUFS) |
| `preview\` | les aperçus 720p de la version 2 |
| `tools\` | tout le code : `build_lhm.py` (fiches des 19 clips v2), `sfx_lhm.py`, `qa_sfx_lhm.py`, `camera_lhm.py`, `beats_lhm.py`, `heads_lhm.py`, `score_lhm.py`, `publish_lhm.py`, `sheet_lhm.py`, `render_lhm.sh`, et les anciennes copies `.bak` |
| `assets\fonts\` | les polices de la typographie de marque (Serif, Black, UI) |
| `assets\sfx\`, `assets\sfx_web\` | les sons, dont les 3 « faah » (Myinstants, licence inconnue : voir `LICENSES.md`) |
| `assets\source\lhm_01_words.json` | la transcription de l'épisode 1 |
| `review\` | caches (têtes, plans, silences), notations (`score\`), plans sonores (`sfx\`), maquettes de typographie (`typo\`), audit, rapports (`COMPARAISON_v2_lot.md`) et planches d'images |
| `outils_controle\` | mes petits outils de contrôle du lot (lecture des phrases, vérification des coupes, notation des paires, variantes du « faah »), sortis du dossier temporaire de la session |
| `PUBLISH_LHM.md`, `SUIVI_LHM.csv`, `CLIP_PLAN_LHM.md`, `AUDIT_QUALITE_LHM.md`, `*.json` | documents et configuration du projet |
| `MANIFEST.sha256` | empreinte de chaque fichier copié (contrôle d'intégrité) |

## Ce qui n'est pas copié (reste dans le projet d'origine)
- Les vidéos sources : `assets\raw\lhm_01.mp4` (416 Mo) et `assets\source\lhm_01.mp4` (2,6 Go).
- Les 19 fichiers de la **version 1** (`finals_lhm\lhm_<id>_master.mp4`) : ils n'ont jamais été écrasés.
- Les dossiers de rendu `clips\` : ils se refont avec `build_lhm.py` puis `render_lhm.sh`.
- Les vidéos de comparaison de `review\proto\`.

## Restaurer
**Un seul clip** : recopier `finals_lhm\lhm_<id>_master.mp4` et `preview\lhm_<id>.mp4` dans le projet.

**Tout le code et tous les finaux** (écrase les fichiers actuels : mets d'abord de côté ce que tu veux garder). Dans PowerShell :

```powershell
robocopy "D:\hyperframes-clipping\lhm-shorts_sauvegarde_v2_2026-11-03" "D:\hyperframes-clipping\lhm-shorts" /E /A-:R /XD outils_controle /XF LISEZ-MOI.md MANIFEST.sha256
```

`/A-:R` retire l'attribut « lecture seule » des fichiers restaurés. Pour refaire un clip depuis le code restauré :
`python tools\build_lhm.py <id>2` puis `bash tools\render_lhm.sh <id>2` (les mesures de tête sont dans `review\lhm_01_heads.json`).

## Vérifier l'intégrité
Dans Git Bash, depuis le dossier du projet d'origine ou depuis cette copie :
`sha256sum -c MANIFEST.sha256` (chaque ligne doit finir par « OK »).

## Règle pour la suite
Les améliorations suivantes utilisent de nouvelles clés (`<id>3`) : les fichiers `<id>2` ne sont pas réécrits.
Pour supprimer cette copie un jour : retirer d'abord la lecture seule (`attrib -R /S`), puis supprimer le dossier.
