# clipping-system

Pipeline local : vidéo longue → Shorts 9:16. Claude décide (plans JSON), Python exécute.
État : **phase 1 (source → clips bruts) et phase 2 (montage 9:16, aperçu, rendu final, contrôle qualité) en place.**

## Utilisation

Dans Claude Code ouvert dans ce dossier : `/clip <URL ou fichier>` va jusqu'au Clip Plan et s'arrête pour
validation ; puis `/clip-plan`, `/clip-extract`, `/clip-status`. Les mêmes étapes en ligne de commande :

```powershell
.\.venv\Scripts\clipper.exe new "https://www.youtube.com/watch?v=..."   # ou un chemin de fichier local
.\.venv\Scripts\clipper.exe transcribe <projet>
.\.venv\Scripts\clipper.exe signals <projet>                            # zones chaudes ; --chat pour un live
.\.venv\Scripts\clipper.exe frames <projet> 1 2                         # planches d'images des zones 1 et 2
# Claude écrit projects/<projet>/clip-plan/clip_plan.json (skill clip-analyze)
.\.venv\Scripts\clipper.exe plan validate <projet>
.\.venv\Scripts\clipper.exe plan approve <projet> clip_001 clip_003      # ou --all ; plan reject pour écarter
.\.venv\Scripts\clipper.exe extract <projet>
.\.venv\Scripts\clipper.exe status <projet>
```

Chaque projet vit dans `projects/<date>_<titre>/` : `project.json` (état, source, droits), `transcript/`,
`clip-plan/` (plan + historique), `clips_raw/`, `REPORT.md`. Une source locale est référencée, jamais copiée.

Garde-fous : l'extraction ne prend que les clips `approved` d'un plan validé et non modifié depuis ; les bornes
sont calées au mot près et dans les silences mesurés ; la vidéo source n'est jamais modifiée ; les droits
inconnus sont signalés en tête de `REPORT.md`.

## Montage (phase 2)

Dans Claude Code : `/clip-edit <projet>` écrit un plan d'édition par clip, `/clip-preview` produit les aperçus,
`/clip-edit-review` et `/clip-edit-one` les retouchent, `/clip-render` fait le rendu final **après approbation**.
En ligne de commande :

```powershell
.\.venv\Scripts\clipper.exe assets init                        # sons et musiques originaux (une fois)
.\.venv\Scripts\clipper.exe assets broll-cut <projet> --at 2:21 --to 2:26 --id route --description "…"   # plan muet coupé dans la source
.\.venv\Scripts\clipper.exe assets motion-list <listes.yaml> [--only id] [--replace]   # listes numérotées animées (HyperFrames local)
.\.venv\Scripts\clipper.exe assets motion-image <images.yaml> [--only id] [--replace]   # photos de la bibliothèque en cartes à halo vert (HyperFrames local)
.\.venv\Scripts\clipper.exe assets motion-money <effets.yaml> [--only id] [--replace]   # effet argent sur fond noir, à poser en layout overlay (HyperFrames local)
.\.venv\Scripts\clipper.exe assets sfx-import config\sfx_kenney.yaml   # sons CC0 choisis dans les packs extraits sous assets\sfx\_packs
.\.venv\Scripts\clipper.exe edit beats <projet>                 # passages candidats à une motion -> edit\analysis\<clip>.beats.md
.\.venv\Scripts\clipper.exe motion list                         # catalogue des motions (config/motions.yaml) et rôles sonores sans son
.\.venv\Scripts\clipper.exe motion mockups <projet> [--only id]   # maquettes des motions sur des images du projet (edit/motion_mockups.yaml) -> previews/motion_mockups/
.\.venv\Scripts\clipper.exe edit prepare <projet>              # visage, rythme, planche d'images, analyse par clip
.\.venv\Scripts\clipper.exe edit audit <projet>                # seconde passe Whisper : fautes probables de sous-titres
# Claude écrit projects/<projet>/edit/specs.yaml (phrases, pas d'identifiants) puis :
.\.venv\Scripts\clipper.exe edit build <projet> projects\<projet>\edit\specs.yaml   # -> edit/clip_XXX.edit.json
# (ou écrit directement edit/clip_001.edit.json : vocabulaire fermé, schemas/edit.schema.json)
.\.venv\Scripts\clipper.exe edit validate <projet>             # erreurs, limites de la stratégie, décisions résolues
.\.venv\Scripts\clipper.exe preview <projet> --sync            # aperçus 540x960 + contrôle qualité
.\.venv\Scripts\clipper.exe edit approve <projet> clip_001     # point de contrôle humain
.\.venv\Scripts\clipper.exe render <projet>                    # rendu final 1080x1920 + contrôle qualité complet
```

Claude ne pilote jamais FFmpeg : il décide (`edit/clip_XXX.edit.json`, ancres sur les mots), Python valide, résout
en plan de rendu explicite (`edit/clip_XXX.render.json`, sans effet implicite) et exécute : montage des pauses
et des coupes, sous-titres en ASS, recadrage 9:16 au visage (YuNet), zooms, mixage voix / effets / musique,
normalisation −14 LUFS. Toute l'identité visuelle et sonore est dans `config/styles.yaml` (8 stratégies,
6 profils de couleur, 4 styles de sous-titres). Un aperçu approuvé est lié à l'empreinte exacte du plan de rendu :
modifier le plan ou les styles invalide l'approbation.

Le contrôle qualité du rendu vérifie format, durée, décodage, images noires ou figées, silences, volume
(−14 LUFS, crête vraie), textes dans la zone sûre, sous-titres visibles, visage cadré et, avec `--sync`, la
synchronisation des sous-titres à l'oreille (mots non retrouvés listés). `REPORT.md` garde le tableau du montage,
les licences des assets et, pour chaque clip, l'analyse de transformation (un montage purement technique est
signalé : recadrer ou sous-titrer ne rend jamais une vidéo libre de droits).

## Sélection multi-agents (locale, optionnelle)

Une alternative locale à la sélection faite par Claude : des agents Ollama détectent l'humour, la valeur business et
les histoires dans les fenêtres repérées par les signaux. Un Clip Strategist choisit, un Clip Critic relit, Python
applique les contraintes bloquantes (profil `config/editorial.yaml`) et produit `agents/clip_plan.json` au format du
plan, sans toucher à `clip-plan/clip_plan.json`. Coût cloud nul ; réglages dans `config/pipeline.yaml` → `agents`.

```powershell
.\.venv\Scripts\clipper.exe agents run <projet>      # POI, analyse, sélection, critique, validation (reprise depuis le cache)
.\.venv\Scripts\clipper.exe agents status <projet>   # diagnostic : étapes, appels, erreurs
.\.venv\Scripts\clipper.exe agents adopt <projet>    # reprendre le plan proposé (refuse d'écraser des clips approuvés)
.\.venv\Scripts\clipper.exe agents bench <projet>    # mesures face à benchmark/references/
```

Architecture, contrats JSON, scores et limites : [docs/agents.md](docs/agents.md).

## Campagnes (Curious Mike, Juvon)

Une campagne est un jeu de règles dans `config/campaigns.yaml`, activé par projet. Elle durcit la validation des
plans, pose son filigrane quand elle en exige un et ajoute ses contrôles au QC. Les règles facultatives (accroche,
filigrane, visage à l'écran, légendes) ne s'appliquent que si la campagne les déclare :

```powershell
.\.venv\Scripts\clipper.exe campaign list
.\.venv\Scripts\clipper.exe campaign watermark curious_mike --file "<PNG officiel>"   # jamais recréé ; --placeholder = aperçus seulement
.\.venv\Scripts\clipper.exe campaign use <projet> curious_mike                         # refuse une source ou des droits hors campagne
.\.venv\Scripts\clipper.exe campaign posts <projet>                                    # POSTS.md : légendes avec la mention obligatoire
```

Pour `curious_mike` : épisodes Trae Young et Chandler Hutchison seulement ; 20 à 60 s ; audio du podcast seul (ni
musique, ni effets, ni B-roll) ; sous-titres `bold_highlight` ou `karaoke` ; accroche dans la première demi-seconde ;
gros mots masqués à l'écran (`captions.corrections`) et propos injurieux refusés. Le filigrane `YT: @mpj` est
ajouté par FFmpeg au-dessus de tout, sur toute la durée, hors des quatre angles et à distance des textes ; le QC
mesure sa présence sur toute la durée, sa lisibilité (contraste avec le fond) et qu'aucun texte ne le touche. Un
filigrane de substitution sert aux aperçus : **le rendu final est refusé tant que le PNG officiel n'est pas installé**.

Pour `juvon` (Clingman Clips x Juvon, `@dwnengine`) : sources reconnues par la chaîne du projet ou par un nom de
fichier contenant « Juvon » (rushes du Drive) ; 10 à 90 s ; musique, effets et B-roll permis (pistes libres de droits :
Juvon peut reprendre la vidéo) ; pas de filigrane. Le visage doit rester à l'écran au moins 75 % du temps : le moteur
mesure la part du clip où le suivi trouve un visage, sans compter les B-roll ni les cartes plein écran (erreur sous
75 %, avertissement sous 80 %, et le suivi doit exister : `clipper edit prepare`). Il compte tout visage, pas
seulement celui de Juvon. `campaign posts` écrit `POSTS.md` : le texte de bio et, par clip et par plateforme, une
légende `accroche + mention` (`@dwnengine` sur TikTok et Instagram, `@cantfindjuvon` sur YouTube) à réécrire en
gardant la mention.

## Installation

```powershell
cd D:\clipping-system
py -3.12 -m venv .venv
$env:PIP_CACHE_DIR = "D:\tools\cache\pip"
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

FFmpeg et Deno ne viennent pas de pip : build « full » de Gyan (9.0.2) décompressé dans `D:\tools\ffmpeg`,
binaire officiel de Deno (2.9.7) dans `D:\tools\deno`. Les deux archives ont été vérifiées par SHA-256.

## Emplacements (tout sur D:)

| Élément | Chemin |
|---|---|
| FFmpeg 9.0.2 (Gyan, full) | `D:\tools\ffmpeg\bin` |
| Deno 2.9.7 (moteur JavaScript de yt-dlp) | `D:\tools\deno` |
| Modèle Whisper `large-v3-turbo` | `D:\tools\cache\huggingface` |
| Cache pip | `D:\tools\cache\pip` |
| Environnement Python 3.12 | `D:\clipping-system\.venv` |
| Réglages matériel | `config/hardware.yaml` |

`clipper.env.configure_environment` ajoute FFmpeg, Deno et les DLL CUDA (cuBLAS, cuDNN installés via pip) au PATH
et fixe `HF_HOME` : à appeler avant d'importer `faster_whisper`. Sans cet appel, la transcription GPU échoue
(`cublas64_12.dll` introuvable).

## Vérifier l'installation

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\phase0_check.py fixtures
.\.venv\Scripts\python.exe scripts\phase0_check.py versions
.\.venv\Scripts\python.exe scripts\phase0_check.py transcribe
.\.venv\Scripts\python.exe scripts\phase0_check.py render
```

`fixtures` régénère l'audio et la vidéo de test à partir de `scripts/phase0/` (texte de référence et script de
synthèse vocale). Tout ce qui est généré va dans `projects/_phase0/`, ignoré par git.

## Mesures de la phase 0 (RTX 3050 Ti 4 Go, i5-11400H)

Audio de test : 102,7 s de voix de synthèse anglaise (Microsoft Zira), 271 mots, deux pauses volontaires.

| Mesure | Résultat |
|---|---|
| Whisper GPU `int8_float16` | 3,5 à 3,8 s, soit 27 à 29× le temps réel (5 essais), 1,3 Go de VRAM, 0 erreur sur 271 mots* |
| Whisper GPU `float16` | 4,9 s et 2,3 Go de VRAM : aucun avantage |
| Whisper CPU `int8` (repli) | 34,7 s (3× le temps réel), 0 erreur |
| Rendu 9:16 + sous-titres + loudnorm, NVENC | 14,3 à 14,8 s pour 102,7 s de vidéo (7×) |
| Même rendu, libx264 `medium` | 24,4 à 26,0 s (4×) |
| yt-dlp 2026.8.19 + Deno 2.9.7 | métadonnées et formats résolus pour une vidéo de 19 s (rien téléchargé) ; défi JavaScript de YouTube résolu par Deno (client `mweb`) |

\* Après normalisation : minuscules, ponctuation retirée, chiffres de ce texte écrits en lettres.

## Signaux d'audience

`clipper signals` découpe la vidéo en fenêtres de 10 s et mesure, pour chacune :

| Signal | Source | Disponible |
|---|---|---|
| Revisionnage (« Moments les plus revus ») | `heatmap` de YouTube, déjà dans `source.info.json` | vidéos YouTube assez vues |
| Mentions en commentaire (« 58:30 LMAO ») | 2 000 commentaires les plus populaires, pondérés par leurs likes (texte et likes seulement, sans auteur) | vidéos YouTube |
| Énergie audio (cris, foule, musique forte) | `transcript/audio_16k.wav` | toujours |
| Chat du live | replay du chat via yt-dlp (`--chat`) | lives avec chat conservé (non testé en réel) |

La « chaleur » est leur moyenne pondérée (`signals.weights` dans `config/pipeline.yaml`), recalculée sur les
seuls signaux disponibles. Sorties : `signals/signals.json`, `signals/hot_zones.md` et
`transcript/transcript_annotated.txt`, qui fait aussi apparaître les zones chaudes sans parole. Chaque clip
validé porte ensuite `evidence` (chaleur, revisionnage, mentions, énergie).

`clipper frames` produit une planche de 6 images horodatées par zone chaude (ou `--at 58:17 --to 58:53`) :
une seule image à regarder pour savoir ce qui se passe à l'écran.

Deux règles du plan liées aux moments visuels : une borne demandée à plus d'une seconde de toute parole est
respectée telle quelle (`requested`, pour une chute ou une action après la dernière phrase) ; chaque version
validée du plan est gardée dans `clip-plan/history/` sous le nom date + empreinte.

Essai sur le live de test : 49 s de calcul, 1 072 commentaires lus dont 208 horodatages, 11 zones chaudes.
La zone n° 1 (chaleur 0,99) était la chute finale, absente de la transcription (« Go on back. Let's go ») ;
le plan v1, écrit sur le seul texte, ne dépassait pas 0,45. Limite constatée : l'énergie audio ne distingue
pas la musique des cris, d'où plusieurs zones « intro musicale » à écarter en regardant les images.

## Premier essai réel (phase 1)

Live YouTube d'1 h 00 min 06 (1080p30, anglais, cris, musique, dons lus en synthèse vocale) :

| Étape | Résultat |
|---|---|
| Téléchargement (1 444 Mo, H.264 + AAC) | 287 s |
| Transcription GPU + détection de voix | 157 s (23× le temps réel) : 7 124 mots, 856 segments, 1 207 silences |
| Filtre anti-hallucination | 1 segment écarté (répétition exacte), 3 gardés mais signalés (timestamps comprimés) |
| Calage des bornes du plan | 12 bornes sur 16 placées dans un silence mesuré, 4 par marge |

Deux transcriptions successives du même fichier ne sont pas identiques (≈ 1,5 % de mots) : Whisper retente
les passages douteux avec une part d'aléatoire. Le cache garantit qu'un projet garde toujours la même.

## Précision des timestamps

Comparés aux 45 silences réels (≥ 0,3 s) de l'audio :

- **fin de mot :** écart médian 106 ms, maximum 262 ms. En moyenne, Whisper termine le mot 109 ms trop tôt ;
- **début de mot :** écart médian 122 ms, maximum 501 ms. Après une virgule, le mot suivant commence souvent
  dans le silence (27 mots chevauchent le milieu d'un silence).

Précision suffisante pour les sous-titres. Pour couper (bornes de clips, suppression des blancs), il ne faut
jamais couper pile sur une fin de mot : caler les coupes sur les silences mesurés dans l'audio, avec une marge.

## Contrôle qualité

Vérifié sur des fichiers piégés : écran noir, image figée, silence (y compris en début de fichier), fichier
tronqué, écart de durée entre audio et vidéo. Si FFmpeg ou ffprobe échoue, le contrôle lève une erreur au lieu
de conclure « aucun problème ».

Limites connues, à traiter en phase 2 :

- un plan réellement immobile (diapositive, podcast statique) est signalé « image figée » ;
- la durée annoncée par le conteneur n'est pas fiable : le fichier tronqué annonçait toujours 104 s ;
- chaque fichier est décodé 4 fois (un passage par détecteur).

## À retenir

- **Hallucination de fin :** avec `condition_on_previous_text: true`, Whisper a ajouté « Thank you for listening. »
  (4 mots en 0,08 s, dont 3 de durée nulle) après la dernière phrase. Réglé à `false` dans la config. Vérifié sur
  un seul échantillon : la phase 1 ajoutera un filtre (mots à durée nulle, segments trop courts).
- **Taille des fichiers NVENC :** 102 Mo contre 44 Mo en x264 pour la même vidéo. Cause non établie et qualité
  non comparée : calibrer `encode.nvenc.cq` sur de vraies images (VMAF est disponible dans ce build FFmpeg).
- **JavaScript de YouTube :** yt-dlp l'exécute avec Deno, lancé sans aucune option `--allow-*` (donc sans accès
  aux fichiers, au réseau ni aux variables d'environnement) et avec `--no-prompt`. Node reste désactivé, comme le
  prévoit yt-dlp par défaut.
- **Clients YouTube :** YouTube impose le streaming SABR ou des PO tokens à certains clients (`web`, `web_safari`,
  `mweb`). Les clients choisis par défaut par yt-dlp fonctionnent ; ne pas en forcer un sans raison.
- **Non testé :** téléchargement complet d'une longue vidéo, parole naturelle avec musique.
- **Sous-titres et silences (phase 2) :** Whisper étire souvent un mot sur le silence voisin. Les mots sont donc
  calés sur leur partie réellement parlée (silences mesurés retirés), sinon un mot audible comme le « cut » de
  « cut Joker » pouvait disparaître des sous-titres quand on resserrait la pause. Un mot coupé explicitement
  (`cuts`) n'est jamais affiché.
- **Planches d'images :** `fps=` décalait chaque image d'une demi-période (jusqu'à 3 s sur un clip d'une minute)
  par rapport à son horodatage ; la sélection se fait maintenant par `select` sur l'instant réel.
- **Transcription de contrôle :** `clipper edit audit` relance Whisper avec un faisceau large et les noms propres de
  la campagne, puis liste les divergences. Sur le premier lot elle a corrigé « friend of the league » en « player
  in the league » et montré qu'un « shit » (probabilité 0,06) n'existait probablement pas.
