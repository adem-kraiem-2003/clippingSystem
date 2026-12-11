# Audit : couche de composition HyperFrames (mode Scène) — 27 oct. 2026

Livrable de l'étape 1 de la mission. Aucun code n'a été modifié. Tout ce qui suit a été vérifié sur la machine,
avec les commandes d'aide de l'installation locale et dans le code de `D:\clipping-system`.

---

## 1. Architecture réelle actuelle

```
specs.yaml (Claude) ─► edit build ─► EditPlan (edit/<clip>.edit.json, schéma fermé)
   └─ resolve.py ─► RenderPlan (edit/<clip>.render.json) : temps du clip monté, motions, B-roll, SFX, sous-titres
        ├─ motion_plan.py     ordonnanceur : densité, conflits, prolongation, une principale + un accent
        ├─ text_fidelity.py   texte affiché = parole corrigée (sous-titres résolus)
        └─ sfx_cues.py        sons des motions : rôles, rotation, impact_s, budgets
   └─ render.py
        ├─ motion_assets.py   MODE A : un gabarit HTML/CSS ─► `hyperframes render --format webm` ─► WebM alpha (cache)
        ├─ compositor.py      image par image (OpenCV) : cadrage, suivi du visage, zooms, flou, glitch,
        │                     demi-bande, AlphaReader (décodage libvpx-vp9 → BGRA) + alpha_over
        ├─ ass.py             sous-titres et textes (ASS, brûlés par FFmpeg)
        ├─ audio_mix.py       voix, SFX, musique, protect_voice (effets ≤ voix −6 dB), loudnorm
        └─ qc.py + motion_qc.py  format, volume, zone sûre, visage, voix et effets, synchro, vidéos des motions
```

- **HyperFrames n'intervient qu'à un endroit** : rendre chaque motion graphique, seule, en WebM transparent
  (`motion_assets.py`, ligne 55 : `render -o … --fps 30 --format webm --quality high`). Les anciennes listes, cartes à
  halo et effets argent passent par `motion_render.py` (MP4 opaque, B-roll).
- **13 gabarits** CSS pur dans `src/clipper/motions/` + `_base.css`. Contrat : un modèle Pydantic par gabarit
  (`motion_templates.py`, registre `TEMPLATES`), `build_motion(type, params, durée) → MotionPage(body, events)`,
  `production_page(...)` produit la page autonome (`data-no-timeline`, fond transparent).
- **Cache** (`motion_key`) : hash du gabarit HTML, de `_base.css`, des paramètres validés, de la durée, de la taille,
  des couleurs et de `TEMPLATE_VERSION`. Fichier : `assets/motion_cache/<clé>.webm`. Rendus en parallèle :
  `RENDER_WORKERS = 2` processus HyperFrames.
- **Ce que la clé ne couvre pas** : la version de HyperFrames, les options d'encodage (`--quality`, `--fps`, format),
  les fichiers de polices copiés dans le dossier de travail.

### Temps de rendu mesurés (aperçus du 27 oct.)

| Clip | Motion | Taille | Images | Rendu HyperFrames |
|---|---|---|---|---|
| 002 | glass_type | 1080×545 | 85 | 33,4 s |
| 006 | glass_type | 1080×545 | 84 | 30,1 s |
| 003 | glass_type ou doodle_boil (une seule refaite) | — | 49 à 104 | 25,7 s |
| 004 | chart_grow | 1080×545 | 218 | 75,1 s |

> **Correctif du 27 oct. (essai de faisabilité).** Ma première lecture, « coût proportionnel au nombre d'images, environ
> 0,35 s par image », **n'est pas confirmée**. Mesures isolées, une seule passe chacune, charge machine non contrôlée :
> `glass_type` 82 images en 143,6 s (premier rendu, démarrage à froid), `chart_grow` 218 images en 57,6 s (0,26 s par
> image), scène de 414 images en 50,4 à 53,9 s (environ 0,12 s par image). Les temps par image varient d'un facteur 2
> à 3 : ils ne permettent aucune conclusion tant que le protocole (3 passages, cache vidé, charge relevée) n'est pas
> appliqué. L'hypothèse « la scène sera plus lente » (section 7) est donc **non démontrée**, dans les deux sens.

## 2. Capacités de la version locale

- **Version** : 0.8.141 (`hyperframes --version`), dans `C:/Users/Gigabyte/Desktop/Aurion/aurion-hyperframes`
  (dépendance de développement du projet AURION, chemin `paths.hyperframes_bin` de `config/hardware.yaml`).
  `doctor` signale 0.8.206 disponible : **non mis à jour**.
- **Environnement** (`hyperframes doctor`) : Node 22.14, Chrome headless 152 en cache, FFmpeg 9.0.2, 12 cœurs,
  15,8 Go de RAM dont **4,6 Go libres** au moment du contrôle. Docker absent (pas de rendu `--docker` déterministe).
  whisper-cpp, Kokoro, MusicGen absents (inutiles ici).
- **Télémétrie anonyme : activée** (`hyperframes telemetry status`). À désactiver seulement avec votre accord.

Commandes utiles au mode Scène, présentes dans 0.8.141 :

| Commande | Ce qu'elle apporte | Usage prévu |
|---|---|---|
| `render --format webm\|mov\|png-sequence` | sortie transparente | rendu de la scène |
| `render --workers N` | un Chrome par worker (~256 Mo chacun) | réglage mesuré, plafonné par la RAM libre |
| `render --vp9-cpu-used N` | vitesse d'encodage WebM (−8 à 8) | à mesurer : piste de gain de vitesse |
| `render --variables-file`, `--batch` | données injectées, plusieurs rendus d'un même gabarit | piste de mutualisation |
| `render --video-frame-format`, `--frames-cache-dir` | vidéos sources dans la composition | variante « fond vidéo » (étude) |
| `render --strict`, `--debug`, `--low-memory-mode` | échec sur erreurs, diagnostics, profil mémoire | prototype |
| `lint`, `check --json --at … --caption-zone … --contrast` | structure, exécution, mise en page, contraste WCAG | contrôles complémentaires |
| `snapshot --at t1,t2 --zoom` | images exactes à des instants | planches de revue, régression |
| `compare`, `benchmark` | planche comparative, vitesse et taille | protocole de mesure |

À ne pas utiliser : `add`, `catalog` (téléchargent du code), `upgrade`, `publish`, `cloud`, `lambda`, `cloudrun`,
`models`, `auth`. Attention : `snapshot --describe` appelle Gemini quand une clé existe ; toujours passer
`--describe false`.

## 3. Limites à résoudre

1. **Coût linéaire en images** : la mutualisation ne fait gagner que sur des motions **simultanées ou contiguës**.
2. **RAM** : deux rendus en parallèle × workers automatiques × ~256 Mo par Chrome, avec 4,6 Go libres. Risque de
   saturation si l'on augmente les workers.
3. **Demi-bande** : une motion `half` déclenche la découpe du présentateur dans le compositeur. Une scène doit donc
   transmettre ses **fenêtres visibles** au compositeur, sinon la découpe durerait toute la scène.
4. **Fond vidéo dans HyperFrames** : le cadrage, le suivi du visage et les zooms sont calculés image par image en Python.
   Rendre la vidéo dans HyperFrames imposerait un encodage intermédiaire puis un second encodage : double coût,
   risque de dérive de synchronisation.
5. **Cache** : la clé ignore la version de HyperFrames, les options d'encodage et les polices.
6. **Dépendance externe** : HyperFrames vit dans la copie AURION. Si ce dossier change, les rendus changent.
7. **Pas de rendu déterministe garanti** (pas de Docker) : les comparaisons pixel à pixel auront une tolérance.

## 4. Scene Manifest proposé

Un manifeste est une **projection** du `RenderPlan` déjà résolu, pour une fenêtre donnée. Il ne prend aucune décision :
tout vient de `RenderPlan.motions` (paramètres déjà validés, textes déjà contrôlés par `text_fidelity`),
`RenderPlan.sfx` et la timeline unifiée.

```json
{
  "schema_version": 1,
  "scene_id": "clip_004_s01",
  "clip_id": "clip_004",
  "plan": {"edit_hash": "…", "styles_hash": "…"},
  "canvas": {"width": 1080, "height": 545, "fps": 30, "layer": "half"},
  "window": {"start": 3.6, "end": 17.4},
  "background": {"kind": "transparent"},
  "layers": [
    {"motion_id": "m02", "type": "glass_type", "z": 1, "start": 3.6, "end": 6.3,
     "params": {"kicker": "Honest review", "text": "That's a part of traveling", "highlight": ["traveling"]},
     "texts": ["That's a part of traveling"], "events": [{"at": "start", "t": 3.6}],
     "box": {"x": 0, "y": 0, "w": 1080, "h": 545}, "keep_clear": ["captions"]},
    {"motion_id": "m01", "type": "chart_grow", "z": 1, "start": 10.1, "end": 17.4, "params": {"…": "…"}}
  ],
  "visible_windows": [[3.6, 6.3], [10.1, 17.4]],
  "audio_cues": [{"sfx_id": "s01", "role": "data.ascending", "at": 15.9, "parent": "m01"}],
  "render": {"format": "webm", "quality": "high", "hyperframes_version": "0.8.141", "workers": 2},
  "fallback": "motion_asset"
}
```

Règles de validation (avant tout rendu) :
- chaque `motion_id` existe dans le `RenderPlan`, avec les mêmes temps, paramètres et taille ;
- toutes les couches tiennent dans `window` ; `canvas` est celui de la couche (`half` ou `band`) ;
- `audio_cues` est **informatif** : HyperFrames ne rend aucun son, aucune balise audio dans la page ;
- la clé de cache est le hash du manifeste complet, plus les sources HTML/CSS, les polices et la version de HyperFrames.

## 5. Modules Python à réutiliser

| Module | Réutilisé pour |
|---|---|
| `render_models.py` (`RenderPlan`, `MotionSpec`, `SfxSpec`) | source du manifeste |
| `edit_timeline.py` (`TimelineEvent`) | même vocabulaire d'événements |
| `motion_templates.py` (`build_motion`, `base_css`, `production_page`, `stage_size`) | corps de chaque couche, inchangés |
| `motion_assets.py` (`motion_key`, `_prepare`, `asset_problems`) | préparation, contrôle de la vidéo produite |
| `motion_layers.py` (`AlphaReader`, `alpha_over`) | décodage et pose de la scène |
| `compositor.py` (`Composer`, `frame_plan`) | composition, inchangée sauf la lecture d'une scène |
| `motion_qc.py`, `qc.py`, `text_fidelity.py` | contrôles identiques dans les deux modes |
| `motion_verify.py`, `motion_mockups.py` | mesures image par image et planches |

## 6. Architecture du nouveau mode

- **Réglage explicite** dans `config/pipeline.yaml` : `edit.render.motion_mode: motion_asset | hyperframes_scene`,
  défaut `motion_asset`.
- **Mode B (expérimental), variante retenue : scène graphique transparente.**
  1. `scene_manifest.py` regroupe, de façon déterministe, les motions d'une **même couche** dont l'écart est inférieur
     à un seuil (réglage). Une motion isolée reste en mode A.
  2. `scene_render.py` produit **une seule page** HyperFrames : chaque couche est le `body` de son gabarit, décalé par
     `data-start`, avec la même feuille de style. Un seul rendu WebM alpha par scène.
  3. Dans le `RenderPlan`, chaque motion regroupée pointe vers la vidéo de la scène et son décalage
     (`asset`, `asset_offset`). Le compositeur lit la même vidéo pour plusieurs motions (un seul décodeur), et la
     découpe de la demi-bande suit `visible_windows`.
  4. **Repli automatique** : si le manifeste est invalide ou le rendu échoue, les motions repassent en mode A, et le QC
     l'indique.
- **Variante « fond vidéo dans HyperFrames » : étude seulement.** Mesurée une fois dans le benchmark (bande déjà
  cadrée par Python, encodée, puis réutilisée comme `<video>`), pour chiffrer le double encodage. Pas d'intégration.
- **Audio** : inchangé, Python reste seul responsable du mixage.

## 7. Protocole de benchmark avant/après

- **Séquence de référence** : clip 004 Juvon, de 3,6 à 17,4 s : `glass_type` puis `chart_grow`, deux motions `half`
  déjà validées, mêmes textes, temps et paramètres dans les deux modes. Variante possible : Speed clip_007,
  de 2,2 à 7,9 s (`ui_world` en bande, puis `headline_wipe` en demi-bande) pour un cas à couches mixtes.
- **Mesures**, 3 passages par mode, cache vide puis cache plein :
  - temps séparés : préparation des pages, rendu HyperFrames, composition Python, encodage final ;
  - mémoire : pic de la somme des processus `hyperframes`, `node` et `chrome-headless-shell`, relevé toutes les
    0,5 s avec PowerShell `Get-Process` (aucune nouvelle dépendance) ;
  - qualité : écart pixel (PSNR) entre les deux modes sur les images composées aux instants des événements ;
  - transparence : canal alpha présent, nombre d'images exact ;
  - synchronisation : mêmes indices d'image pour chaque événement de motion ;
  - lisibilité et visage : QC « textes dans la zone sûre », « visage cadré », `check --contrast` sur la page ;
  - fidélité des textes : paramètres identiques (comparaison du manifeste et du plan) ;
  - audio : flux audio identique (hash), même rapport « voix et effets » ;
  - cache : second passage sans rendu ; invalidation vérifiée en changeant le CSS, puis la version déclarée ;
  - débogage : page HTML conservée, `snapshot --at` des événements, `--debug` en cas d'échec.
- **Hypothèse à vérifier, pas à présumer** : avec 3,8 s d'images vides entre les deux motions, on pouvait attendre une
  scène plus lente qu'un rendu séparé. Un premier essai isolé ne le confirme pas (voir le correctif de la section 1).
  Les pistes de gain restent : un seul lancement de Chrome, un seul décodeur, `--vp9-cpu-used`.

## 10. Résultats de l'essai de faisabilité (27 oct., hors dépôt)

Prototype dans le dossier temporaire de la session : deux motions `half` du clip 004 (`glass_type` puis `chart_grow`),
rendues séparément (mode A) puis dans une page commune (mode B). Aucun fichier du dépôt n'a été modifié.

- **Le décalage dans le temps fonctionne** : un script JavaScript (Web Animations API) ajoute le décalage de la couche
  au délai de chacune de ses animations. Les styles de chaque couche sont isolés par imbrication CSS (`#layer-N { … }`),
  et les règles globales (`@keyframes`, `@font-face`, `@property`) sont remontées au niveau de la page.
- **Le décalage doit être un nombre entier d'images** (196 images, pas 6,54 s) : sinon le fondu de sortie diffère
  (24,3 dB) ; aligné, il atteint 48,0 dB.
- **Couche non décalée** (`glass_type`) : identique sur les 9 images comparées. **Couche décalée** (`chart_grow`) :
  50,8 à 53,8 dB sur 6 images sur 9 (bruit d'encodage), 48,0 dB sur le fondu de sortie, **26 dB sur 2 images**.
- **Cause des 2 images à 26 dB, établie par `snapshot` HyperFrames** : le gabarit `chart_grow` anime un compteur
  (`@property --n`, du chiffre 0 à la note). Dans la page séparée du mode A, ce compteur **n'est jamais visible** :
  l'étiquette « 7/10 » n'apparaît qu'à la fin de l'animation. Ajouter à cette même page un script sans effet qui lit
  chaque animation (`getAnimations`, délai inchangé) fait apparaître « 7/10 » dès 3,6 s, comme dans la scène. La scène
  rend donc le **comportement voulu du gabarit** ; **le mode A actuel a un défaut latent** (le compteur du graphique
  ne s'affiche pas). Cause exacte dans le moteur HyperFrames non élucidée.
- **Conséquence pour le benchmark** : une comparaison A/B image par image est faussée sur ce gabarit tant que ce point
  n'est pas tranché (corriger le mode A, ou comparer à un mode A « touché »). Corriger le mode A change l'aspect de
  `chart_grow` en production : décision de l'utilisateur.

## 8. Risques, dépendances, critères d'acceptation

Risques : saturation mémoire ; images vides rendues inutilement ; changement involontaire de la copie AURION ;
appel réseau de `snapshot --describe` ; télémétrie active ; double découpe de la demi-bande ; tolérance de comparaison
sans rendu déterministe.

Dépendances : aucune nouvelle. HyperFrames 0.8.141 local, Chrome headless en cache, FFmpeg déjà présent, PowerShell.

Le mode B n'est retenu pour un cas que si **tous** ces critères tiennent :
- QC sans échec, dans les deux modes ;
- PSNR ≥ 40 dB face au mode A sur les images d'événements, ou différence expliquée et validée par vous ;
- événements aux mêmes indices d'image, audio identique ;
- temps total ≤ mode A, ou rendu plus riche que vous jugez utile ;
- pic mémoire inférieur à 3 Go ;
- cache efficace au second passage, invalidation correcte ;
- repli testé : un échec forcé du mode B produit quand même l'aperçu en mode A.

## 9. Fichiers concernés (après validation)

- **Nouveaux** : `src/clipper/scene_manifest.py` (modèles et construction depuis le `RenderPlan`),
  `src/clipper/scene_render.py` (page unique, rendu, clé de cache), `schemas/scene_manifest.schema.json`,
  `tests/test_scene_manifest.py`, `tests/test_scene_render.py`, `benchmark/scene_mode.py` (script de mesure).
- **Modifiés, de façon additive** : `config/pipeline.yaml` et `src/clipper/config.py` (réglage du mode),
  `src/clipper/render_models.py` (`asset_offset` facultatif), `src/clipper/compositor.py` (lecture d'une scène, fenêtres
  visibles), `src/clipper/render.py` (étape scène, repli, temps mesurés), `src/clipper/motion_qc.py` (contrôle des
  scènes).
- **Inchangés** : `motion_render.py`, `motion_assets.py`, les 13 gabarits, `motion_templates.py`, `audio_mix.py`,
  la sélection et le scoring des clips, la copie AURION.
- **Hors périmètre, à décider à part** : ajouter la version de HyperFrames et les polices à la clé du mode A
  (cela invaliderait tout le cache existant).

## 11. Résultats du benchmark (27 oct., clip 004 Juvon, `benchmark/scene_mode.py`)

Séquence : `glass_type` (3,6 à 6,3 s) puis `chart_grow` (10,1 à 17,4 s), deux motions `half`, écart de regroupement de
4 s. Protocole : 3 passages à froid par mode, alternés, chacun suivi de son passage à cache plein ; le cache des vidéos
du clip est vidé avant chaque passage à froid. Aperçu 540×960. Mémoire : pic ajouté par les processus node,
chrome-headless-shell et ffmpeg (PowerShell, relevé toutes les 0,5 s).

| | Mode A (motions séparées) | Mode B (scène) |
|---|---|---|
| Total à froid, 3 passages | 83,4 / 70,1 / 71,9 s, **moyenne 75,1 s** | 75,1 / 75,1 / 79,1 s, **moyenne 76,4 s** |
| Rendu des vidéos de motion à froid | 54,7 / 46,3 / 47,6 s, moyenne 49,5 s | 51,4 / 51,3 / 54,5 s, moyenne 52,4 s |
| Composition et encodage | 16,7 à 20,8 s | 16,9 à 17,4 s |
| Total à cache plein, 3 passages | moyenne 24,0 s (23,2 à 25,0) | moyenne 24,3 s (23,1 à 26,1) |
| Pic de mémoire ajouté à froid | 2 006 / 1 809 / 1 967 Mo (**environ 1,93 Go**) | 1 128 / 1 053 / 1 115 Mo (**environ 1,10 Go**) |
| QC | ok sur les 6 passages | ok sur les 6 passages |

Comparaison des deux aperçus : 522 images chacun, **305 strictement identiques**, PSNR moyen 75,7 dB, minimum
**42,0 dB** (à 13,73 s, pendant l'animation du compteur), **aucune image sous 40 dB**. Audio : empreinte MD5 identique.

Lecture honnête :
- **Vitesse** : pas de gain. À froid, la scène est 1,3 s plus lente en moyenne (+1,7 %), un écart inférieur à la dispersion du
  mode A (70,1 à 83,4 s). Hors premier passage du mode A (plus lent), A vaut 71,0 s contre 77,1 s pour B : B est
  probablement un peu plus lent, sans que 3 passages permettent de l'affirmer. À cache plein, les deux modes sont égaux.
- **Pourquoi** : le mode A rend ses deux vidéos en parallèle (2 processus HyperFrames) ; le mode B fait un seul rendu de
  414 images, dont 3,8 s d'images vides entre les deux motions.
- **Mémoire** : le mode B consomme environ 43 % de moins à froid (un seul rendu HyperFrames au lieu de deux).
- **Qualité** : équivalente, avec un écart d'encodage seulement ; le compteur de `chart_grow` est corrigé dans les deux.
- **Limites de la mesure** : un seul clip, une seule paire de motions `half`, 3 passages, machine non isolée, mémoire
  ajoutée par rapport à une base relevée juste avant. Le repli n'a été testé qu'en tests unitaires, pas en rendu réel.
