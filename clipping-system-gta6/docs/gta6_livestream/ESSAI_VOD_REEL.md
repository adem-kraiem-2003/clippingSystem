# Phase 5 : essai sur un vrai live GTA 6 (mode d'emploi, en attente de votre accord)

Rien n'est téléchargé tant que vous n'avez pas donné la source et votre accord explicite.

## Ce qu'il me faut de vous
1. **La source** : l'URL d'un live GTA 6 terminé (VOD), idéalement sur **YouTube**, dont le replay du chat est lisible par yt-dlp. Pour Twitch : le VOD et un export du chat (format TwitchDownloader, `content_offset_seconds`), puisque le chat Twitch n'est pas récupéré automatiquement.
2. **Les droits** : que ce streamer peut être clippé (campagne, autorisation ou licence). Les droits ne sont jamais déduits automatiquement.
3. **Votre accord pour deux téléchargements** :
   - la vidéo : en 1080p (réglage actuel), un live de 3 h pèse environ **4 à 8 Go** ; en 720p, environ 2 à 4 Go. D: a **22 Go libres** ;
   - le replay du chat (YouTube) : quelques dizaines à quelques centaines de Mo.
4. **Facultatif, les agents locaux** : Ollama est installé avec le modèle `qwen2.5-coder:7b` configuré. Les agents `chat` et `reaction` n'ont été testés qu'avec un faux modèle ; je peux les lancer sur le vrai VOD, sans rien télécharger de plus, si vous le voulez.

## Ce que je ferai ensuite (dans `D:\clippingsystem\clipping-system-gta6`)
| Étape | Commande | Durée estimée pour 3 h |
|---|---|---|
| Projet et vidéo | `clipper new <url>` puis `clipper acquire` | téléchargement |
| Transcription | `clipper transcribe` | mesurée sur la machine (Whisper GPU) |
| Profil GTA | `clipper gta use` | instantané |
| Chat | `clipper chat import --fetch` (YouTube) ou `--file` (Twitch), `clipper chat analyze` | 1 à 2 s de calcul |
| Facecam | `clipper gta layout` puis **votre** validation (`gta layout-approve`) | environ 1 min |
| Moments de jeu | `clipper gta moments`, puis je regarde les dossiers (`/gta-moments`), puis `gta moments` à nouveau | environ 7 min de mesure (estimation 1080p60), plus environ 36 dossiers à regarder |
| Réactions | `clipper gta reactions` (`--agent` si accord) | quelques secondes sans agent |
| Candidats | `clipper gta candidates` | quelques secondes |
| Sélection | je joue le GTA Strategist (skill `clip-analyze`, section GTA) : **au moins 5 clips** avec leurs raisons | |
| Validation | `clipper gta plan-check`, `clipper plan validate` ; **l'approbation du plan reste à vous** | |
| Montage | `clipper extract`, `edit prepare`, plans d'édition GTA, `clipper preview` | mesuré |
| QC et comparaison | `clipper gta qc`, `clipper gta compare <projet> <clip>` sur un clip | mesuré |

À la fin : rapport avec les temps réels de chaque étape, les 5 clips proposés et leurs raisons, le rapport QC GTA par clip, la planche de comparaison RAW / STANDARD / ADVANCED, et des exemples de plans de clips et d'édition. **La note des clips reste la vôtre.**

## Points à surveiller sur le vrai live
- Les seuils de l'étage 1 (fenêtres, gyrophares, flashs) ont été réglés sur des vidéos synthétiques : je rapporterai les faux positifs et les manqués observés, sans les corriger sans votre accord.
- La facecam : la planche `layout/source_layout_sheet.jpg` est à regarder avant de valider.
- Le lexique du chat (réactions, prédictions) est en anglais et en partie en français : à ajuster après lecture d'un vrai chat GTA.
