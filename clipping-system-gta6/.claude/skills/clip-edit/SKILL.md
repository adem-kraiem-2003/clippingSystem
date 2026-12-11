---
name: clip-edit
description: Analyse les clips bruts d'un projet de clipping et écrit un plan d'édition par clip (edit/clip_XXX.edit.json) avec une stratégie adaptée à chaque contenu. Utiliser après `clipper extract`, pour éditer tous les clips (ou ceux listés).
argument-hint: <projet> [clip_001 …] [consignes]
---

# /clip-edit : un plan d'édition par clip

Projet, clips et consignes : $ARGUMENTS

Tu décides, Python exécute. Tu n'écris jamais de syntaxe FFmpeg ni de coordonnées en pixels : seulement
`projects/<projet>/edit/<clip>.edit.json`, dans le vocabulaire fermé du schéma (`schemas/edit.schema.json`).
Exemple réel : `projects/2026-09-29_hitting-60-million-subs-right-nowww/edit/clip_001.edit.json`.
Commandes depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

## 0. Campagne

Si le projet est lié à une campagne (`clipper campaign use <projet> <nom>` ; `project.json` → `campaign`), le
validateur applique `config/campaigns.yaml` et refuse un plan qui les enfreint. Pour `curious_mike` :

- **Audio du podcast seul** : `music.enabled: false`, `sfx: []`, pas de B-roll.
- **Sous-titres** `bold_highlight` ou `karaoke` (donc pas MINIMAL), en `lower_middle`, corrections de noms et de
  gros mots mot par mot dans `captions.corrections` (« f*** », « sh*t » ; ou couper le mot). Aucune insulte visant un
  groupe, ni à l'écran ni dans la voix conservée : couper le passage.
- **Accroche** : un texte `purpose: hook` à `@start`, visible 1 s au moins, en `top` ou `upper`, jamais en `middle`.
- **Durée finale de 20 à 60 s** (viser 30 à 45) : resserrer les pauses, couper, garder une fin courte.
- **Filigrane `YT: @mpj`** : posé par le moteur au centre de l'image, sur toute la durée. Ne jamais l'écrire dans un
  texte, ne rien placer à sa hauteur (entre les positions `upper` et `lower_middle`).
- Le rendu final reste refusé tant que le PNG officiel n'est pas installé (`clipper campaign watermark`).

Pour `juvon` (Juvon, `@dwnengine`) : musique libre de droits, effets et B-roll permis, pas de filigrane, durée de 10 à
90 s (viser 15 à 45). **Le visage doit rester à l'écran au moins 75 % du temps** : les B-roll et cartes en
`layout: full` le cachent et, avec les plans sans visage, ne doivent pas dépasser 25 % du clip (`top_half` garde le
visage). Il faut `clipper edit prepare` (suivi du visage) avant de valider. Une fois les aperçus faits,
`clipper campaign posts <projet>` écrit les légendes (mention du compte principal obligatoire dans chacune).

## 1. Préparer

`clipper assets init` (une fois par machine), puis `clipper edit prepare <projet> [clips]`. Pour chaque clip,
lire `edit/analysis/<clip>.md` et regarder la planche `edit/analysis/<clip>_frames.jpg`. Pour un moment précis :
`clipper frames <projet> --at 58:17 --to 58:31` (temps de la source).

Ensuite `clipper edit audit <projet> [clips]` : seconde passe Whisper (faisceau large, noms de la campagne). Lire
`edit/analysis/<clip>.audit.md` : quand les deux passes divergent sur un mot de faible probabilité (p < 0,5), la
seconde passe a souvent raison (« friend of » → « player in »). Corriger avec `captions.corrections` (un mot par
identifiant ; le reste d'un nom en plusieurs mots va dans `captions.hide`) ; masquer un mot qui n'a
probablement pas été dit (« shit » à p = 0,06). Ne jamais « corriger » un surnom (Joker reste Joker).

## 2. Décider, clip par clip

**Classer** : `types` (1 à 4), `emotion`, `pace` (moins de 2 mots/s : slow ; plus de 3,2 : fast), `summary`, et
les `moments` (hook, punchline, claim, question, reaction, topic_change, visual_needed, reframe_needed, payoff).

**Stratégie** (limites dans `config/styles.yaml`, que le validateur fait respecter) :

| Contenu | Stratégie |
|---|---|
| humour d'accumulation, ironie, répétitions | FAST_PACED |
| exploit, cris, célébration | HIGH_ENERGY |
| absurde, retournement comique | MEME |
| suspense, danger, chute, moment fort | DRAMATIC |
| récit, confidence, émotion | STORYTELLING |
| explication, chiffres, tutoriel | EDUCATIONAL |
| conversation posée | CLEAN_PODCAST |
| le contenu porte seul | MINIMAL |

Jamais HIGH_ENERGY par défaut. Deux clips d'un même projet n'ont pas la même recette sans raison.

**Profil** : DEFAULT (identité de la chaîne), DRAMATIC, EDUCATIONAL, ENERGETIC, DARK (sombre ou réflexif), CLEAN.

**Structure** : `start` sur le premier mot qui mérite l'attention (pas de salutations). `payoff` protège la phrase
ou le moment final. `teaser` (au plus 3,5 s) seulement si la chute est visuelle ou choquante et que le début est
faible ; ne jamais dévoiler une chute verbale. Fin : `cut` (chute verbale), `freeze` (réaction), `fade_out` (récit).

**Coupes** : répétitions, faux départs, hésitations, attente logistique (`type: words`). Pauses : FAST_PACED et MEME
0,4/0,15 s ; STORYTELLING 0,7/0,35 ; DRAMATIC 1,2/0,5. Mettre dans `keep_after` les silences qui portent
l'émotion (les identifiants sont listés dans l'analyse). Transitions : `punch_in` pour masquer une coupe dans un
plan fixe, `flash` pour un changement brutal.

**Cadrage** : `track_face` s'il y a une personne principale ; `center` si le sujet est au centre mais que le
détecteur suit quelqu'un d'autre ou que les visages sont minuscules ; `fit_blur` pour deux personnes, une action
large, une capture d'écran. `shots` pour changer de cadrage au bon moment. `no_face` : repli déclaré. Podcast à plusieurs caméras : copier le bloc `reframe` proposé dans l'analyse (« Plans de caméra »), qui passe les plans larges en `fit_blur` à l'image près ; le suivi du visage se trompe de personne sur un plan large, et un zoom ne doit jamais y tomber.

**Zooms** : seulement sur un moment (chute, réaction, affirmation clé, conclusion). `snap` pour une réaction
comique, `smooth` pour appuyer, `slow` pour un récit.

**Sous-titres** : preset autorisé par la stratégie ; `lower_middle` sauf si l'action est en bas ; 3 à 8 mots
en `emphasis` (chiffres, noms, mot de la chute) ; `corrections` seulement pour une erreur certaine (nom, marque) ;
`hide` pour les dons lus en synthèse vocale, les paroles de musique, les passages inaudibles. Les hésitations
(« um », « uh ») sont à masquer. Une coupe (`cuts`) sur des mots étirés par Whisper peut laisser un bout de
mot audible : relire `edit/<clip>.captions.txt` (texte résolu, mots en avant entre étoiles) après chaque validation.

**Textes à l'écran** : ne jamais répéter les sous-titres. Une accroche à `@start` (30 caractères au plus, une
promesse ou une tension qui n'est pas dite dans les premières secondes) ; du contexte (qui, où, pourquoi) quand
le spectateur en manque ; `stat` pour un chiffre ; `question` en fin pour faire commenter ; `label` pour un
running gag. Jamais à la position des sous-titres.

**B-roll** : quand une phrase évoque ce qu'on ne voit pas. `card` = graphisme original généré (titre de 30
caractères au plus) ; `asset` = fichier de `assets/broll/library.yaml` avec sa licence ; sinon `none` avec une
suggestion précise, que l'utilisateur pourra fournir. Ne jamais télécharger d'image.

**Effets et musique** : un effet seulement sur un événement (apparition d'un texte, chute, impact), jamais sur
chaque phrase. Musique seulement si elle sert (récit, tension, rythme comique), `low` par défaut, `ducking: true`.
Uniquement les pistes de `clipper assets list`, jamais de musique commerciale.

**Audio** : `noise_reduction: light` si vent ou bruit, sinon `none`. `normalize: true`.

**Transformation** : `original` (ce qu'est la source, droits) et `added_value` (ce que le montage ajoute
réellement). Ne jamais écrire qu'un clip est « libre de droits » ou « safe ».

## 2 bis. Écrire les plans par phrases (recommandé pour un lot)

Écrire `projects/<projet>/edit/specs.yaml` (exemple : `specs-example.yaml` à côté de ce skill) : pour chaque clip, la
stratégie, les coupes, zooms, corrections et textes désignés par **des phrases de la transcription**, jamais par
des identifiants. `clipper edit build <projet> edit/specs.yaml [clips]` calcule les identifiants de mots, les
ancres et les changements de plan (plans larges en `fit_blur`, à l'image près), valide le schéma et écrit
`edit/<clip>.edit.json` ; il refuse d'écraser un plan différent sans `--force` (l'ancien est archivé). Les
spécifications restent dans le projet : elles documentent chaque décision.

Sections facultatives d'un clip : `broll` (`at`, `until`, `reason`, `layout: top_half|full`, et soit `asset` de la
bibliothèque, soit `card_title` + `card_subtitle` pour une carte générée), `sfx` (`at`, `sound`, `level`, `reason`),
`music` (`track`, `volume`, `ducking`, `fade_in_s`, `fade_out_s`, `reason`) ; `reframe: track` force le cadrage sur le
visage (`auto` classe un plan large en `fit_blur`, `center` ignore le suivi). Sans ces sections : voix seule.

Un B-roll tiré de la source se prépare avec `clipper assets broll-cut <projet> --at 2:21 --to 2:26 --id route
--description "…"` : plan muet coupé dans la source, déclaré dans `assets/broll/library.yaml` (droits du projet
requis : `own` ou `permission`). Choisir des plans entiers, sans texte incrusté de la source (planche d'images), et
au moins aussi longs que la fenêtre où ils seront posés (sinon ils figent sur la dernière image).

Une liste numérotée animée (fond sombre, lumière centrale, éléments qui entrent en fondu-flou sur le mot prononcé,
anciens éléments estompés, barres de note, rature) se décrit dans un YAML (`lists:` ; exemple :
`projects/2026-10-20_spending-9-700-in-72-hours-in-2/edit/motion_lists.yaml`) puis se rend par
`clipper assets motion-list <fichier>` : HyperFrames en local (`paths.hyperframes_bin`), MP4 muet déclaré en B-roll
`original`. `at_s` se compte depuis le début de la fenêtre de B-roll (premier mot de la phrase `at`) : lire les temps des
mots dans `edit/<clip>.render.json`. Une liste qui revient en plusieurs fenêtres : une entrée par fenêtre, `intro: false`
et les éléments déjà vus sans `at_s`.

Une image libre de droits (Wikimedia Commons : domaine public ou CC0 de préférence) qui illustre un mot que la vlog ne montre pas
se télécharge **seulement avec l'accord explicite de l'utilisateur** (nom, source, taille) dans `assets/broll/`, se déclare dans
`library.yaml` (kind `image`, licence, source) puis se rend en carte à contour et lueur verts par `clipper assets motion-image
<fichier>` (YAML `images:` : `id`, `image`, `duration_s` un peu plus long que la fenêtre ; exemple :
`projects/2026-10-20_spending-9-700-in-72-hours-in-2/edit/halo_images.yaml`). La vidéo garde la licence de la photo ; la poser en
`top_half` sur la fenêtre du mot (pas de chevauchement avec une liste).

Un effet visuel qui se superpose au présentateur sans le cacher (argent qui jaillit sur « millionaire », par exemple) est une vidéo
sur fond noir posée en B-roll `layout: overlay` : le moteur la mélange en mode « écran », elle peut chevaucher une liste ou une image
et ne compte pas contre la règle des 75 % de visage. `clipper assets motion-money <fichier>` fabrique l'effet argent (YAML `bursts:`) ;
le bruit de caisse est `sound: notification, variant: cash_register`, à placer sur le même mot. Attention à la limite d'effets
sonores par minute de la stratégie.

Recettes de la fiche « campagne Juvon » : **style 1 Cinematic Podcast** (référence `jj15.mp4`) = cadre à barres noires
(`identity.letterbox` de `config/styles.yaml` : image carrée de 0,2135 à 0,781 de la hauteur), `FAST_PACED`
(`STORYTELLING` pour un monologue posé), profil `CLEAN`, **texte fixe d'une ligne dans la barre du haut** pendant tout
le clip (overlay `style: bar`, `position: bar_top`, `until: "@end"`, phrase en casse normale de 34 caractères au plus),
sous-titres `kinetic` en `box_lower` (un mot blanc en capitales à la fois, il apparaît quand il est dit), liste animée
(scène de lampe bleu-nuit, `clipper assets motion-list`) en `top_half` qui revient entre deux passages du présentateur,
B-roll de la source (cinématique en `layout: full` quand il remplace un instant le présentateur : le poser en priorité
sur un passage déjà sans visage, ou 20 % du clip au plus, sinon la règle des 75 % de visage tombe), zooms `subtle`,
effets `pop`/`whoosh` discrets ; **style 2 POV / Flex** = `FAST_PACED`, sous-titres `karaoke`, texte
`context` fixe en haut sur toute la durée, plusieurs cut-ins `top_half` ; **style 3 Freedom** = `STORYTELLING`, sous-titres
`clean`, texte `context` court au centre, plans de nature, musique. `top_half` garde le visage (règle des 75 %) ; un
`full` ne se compte pas comme visage.

## 2 ter. Motions et sound design (catalogue `config/motions.yaml`)

1. `clipper edit beats <projet> [clips]` écrit `edit/analysis/<clip>.beats.md` : passages candidats repérés par règles
   (chiffres, comparaisons, listes, applis, argent, perte, noms, questions, changements de sujet, moments drôles des
   agents, pics de voix) avec les motions qui leur conviennent. Ce sont des pistes : **la plupart des passages restent
   sans motion**, un passage calme reste calme. `clipper motion list` montre le catalogue et son statut.
2. Dans `specs.yaml`, section `motions` (une entrée par motion, phrases comme ailleurs) :
   `{type, at, until, beat, reason, params, sfx: auto|on|none, priority: 1-3, confidence: 0-1}`. `beat` = nature du
   passage servi (liste `beat_kinds` du catalogue). Dans `params`, toute clé `at` écrite en phrase devient l'instant
   de cet élément (`at_s`, compté depuis le début de la motion) : les éléments arrivent sur le mot prononcé.
3. Paramètres par motion (voir les exemples `projects/2026-10-20_spending-9-700-in-72-hours-in-2/edit/specs_motion.yaml`
   et `motion_mockups.yaml`) :
   - `checklist` : `title`, `items: [{label ≤ 26, at, mark: check|cross}]` (1 à 5) ;
   - `chart_grow` : `title`, `prefix`, `suffix`, `bars: [{label ≤ 12, value, at, tone: white|green|red, text}]` (2 à 4) ;
   - `headline_wipe` : `kicker`, `lines` (1 ou 2 de 18 caractères au plus), `highlight`, `tone` ;
   - `doodle_boil` : `marks: [{shape: circle|arrow|underline|sparkles, x, y, w, h, color, label ≤ 16, at}]` (fractions
     de la bande ; le visage est vers x 0,5, y 0,28) ;
   - `phone_mockup` : `screen: notifications|chat`, `app`, `contact`, `side: left|right` (opposé au visage),
     `items: [{at, title, text, side, big}]` ; jamais un logo ou une marque réelle à l'identique ;
   - `glass_type` : `kicker`, `text` ≤ 70, `highlight: [mots]` ; `orbit` : `items` (3 à 6, `label`, `at`), `x`, `y`,
     `center` facultatif ; `ui_world` : `cards` (1 à 4, `kind: like|followers|payment|views|comment`, `text`, `top`,
     `slot` 0-5, `at`) ; `cover_story` : `masthead` (jamais le nom d'un vrai magazine), `issue`, `price`, `headline`,
     `highlight`, `lines` ; `paper_cut` : `title` ≤ 14, `subtitle` ;
   - **sur le visage** : un bloc de `params` (une marque de `doodle_boil`, tout `orbit`, une motion de caméra) avec
     `on_face: true` reçoit la position réelle du visage dans la bande à cet instant (suivi, zoom et recadrage du
     compositeur compris) ; `dx`, `dy` la décalent (fractions de la bande). Sans visage repéré, les valeurs écrites
     restent et un avertissement le dit. Préférer `on_face` aux positions écrites à la main : la hauteur du visage
     dans la bande change avec le zoom et le plan ;
   - caméra (`digital_zoom`, `zoom_through`, `pull_back_reveal`) : `at` (instant du coup, de la coupe ou du départ),
     `factor` (plafonné à 1,45), `hold_s`, `focus_x`, `focus_y`. Jamais sur un plan large ni pendant un zoom.
4. Règles que le validateur fait respecter : motion `available` seulement (lot 2 = détourage, pas encore) ; durée de la
   technique ; une motion principale à la fois plus un accent (doodle ou caméra) ; `motion_min_gap_s` et
   `max_motions_per_min` de la stratégie (comptés sur le clip monté) ; délai avant de réutiliser une technique ; pas de
   chevauchement avec un B-roll ou une carte ; pas de texte à l'écran dans la moitié haute pendant une motion de
   demi-bande. Une motion de demi-bande (`checklist`, `chart_grow`, `headline_wipe`, `glass_type`, `paper_cut`) coupe la
   bande en deux : la motion en haut, Juvon recadré en bas, et ses sous-titres descendent au bas de la bande. Curious
   Mike : seulement les mouvements de caméra, sans son.
5. Sons : chaque motion appelle les rôles sonores du catalogue sur ses instants internes ; le moteur choisit le fichier
   (caractère sonore de la stratégie, rotation sans répétition à moins de 10 s), cale l'attaque sur l'image et retire
   les sons de motion en trop (même rôle à moins de 0,25 s, plus de 2 sons superposés, plafond de sons par 10 s tous
   confondus, budget par minute `max_motion_sfx_per_min` de la stratégie). Les effets de la section `sfx` ont leur propre
   plafond (`max_sfx_per_min`) et ne sont jamais retirés. Au mixage, pendant la parole, les effets sont ramenés à
   6 dB sous la voix locale (les pauses de la phrase ne comptent pas) ; la musique s'efface 0,3 s après un coup grave. `sfx: none` pour une motion muette.
6. La validation écrit `edit/<clip>.timeline.json` et `.timeline.md` (tout le montage sur un axe, temps du clip monté).
   L'aperçu rend les vidéos des motions (HyperFrames, WebM transparent, cache `assets/motion_cache/` par contenu :
   une motion inchangée n'est jamais rendue deux fois) ; le QC ajoute « voix et effets », « sons répétés », « sons
   empilés », « synchro des sons » et « vidéos des motions ».

## 3. Valider

`clipper edit validate <projet> [clips]` : corriger chaque ERREUR (limites de la stratégie, ancre dans une partie
coupée, texte trop long…) et relancer. Lire les « attention ». Le résumé affiche la durée finale, le cadrage, les
textes, zooms, effets et la musique résolus.

## 4. Présenter puis s'arrêter

Un tableau : clip, stratégie/profil, durée brute → finale, idée du montage en une ligne. Signaler les B-roll à
fournir et les risques (blessure visible, droits inconnus). S'arrêter : l'utilisateur relit les plans d'édition,
puis `/clip-preview`.
