---
name: clip-analyze
description: Sélectionne dans la transcription d'un projet de clipping les passages qui peuvent devenir des Shorts et écrit clip-plan/clip_plan.json. Utiliser après `clipper transcribe`, ou pour relancer la sélection avec de nouvelles consignes (ex. « que les moments drôles », « 5 clips maximum »).
argument-hint: <projet> [consignes]
---

# Analyse : choisir les clips

Projet et consignes : $ARGUMENTS

Tu ne regardes jamais la vidéo entière : tu lis la transcription, les signaux d'audience et, pour les zones
qui l'exigent, des planches d'images. Tu écris un plan. Python le valide, cale les bornes et extrait.

> **Live GTA 6 (profil GTA6_LIVESTREAM)** : si `project.json` contient l'étape `gta6_livestream`
> (`clipper gta use <projet>`), suivre [gta.md](gta.md) à la place des étapes ci-dessous.
Commandes depuis `D:\clipping-system` avec `.venv\Scripts\clipper.exe`.

## Lire

1. `projects/<projet>/project.json` : titre, chaîne, durée, droits.
2. Signaux : si `projects/<projet>/signals/hot_zones.md` n'existe pas, lancer `clipper signals <projet>`.
   Lire `hot_zones.md` : les zones où le public a revu la vidéo (courbe YouTube), cité des horodatages en
   commentaire, ou où l'audio explose (cris, foule). Ce sont des indices, pas des ordres.
3. `projects/<projet>/transcript/transcript_annotated.txt` (sinon `transcript.txt`) : une ligne par segment
   `[h:mm:ss.s-h:mm:ss.s] texte`, marquée `<- zone chaude N` quand elle tombe dans une zone chaude ; les zones
   chaudes sans parole y figurent aussi. Une ligne vide marque une pause d'au moins 1,5 s. Au-delà d'environ
   1 500 lignes, lire par tranches (offset/limit) en tenant une liste de candidats.
4. Si `projects/<projet>/agents/report.md` existe (`clipper agents run`), le lire : candidats, scores de détection
   (humour, business, histoire), choix du Clip Strategist et avis du Clip Critic. Ce sont des avis d'un petit modèle
   local, à vérifier dans la transcription ; ils ne remplacent pas ta lecture.
5. Images : pour chaque zone chaude marquée PEU DE PAROLE, et pour tout candidat qui dépend de l'image,
   lancer `clipper frames <projet> <rang>` (ou `--at 58:17 --to 58:53`) puis lire la planche produite
   (une image, six vues horodatées). Décrire ce qui se passe avant de décider.
- L'horodatage est approximatif (environ 0,1 s). Donne des bornes au niveau de la phrase : le validateur
  cale au mot près et place les coupes dans les silences mesurés.

## Critères (repris du skill yt-shorts)

Un clip doit survivre sans la vidéo autour :

1. Il s'ouvre sur une pensée complète : la première phrase ne dépend pas de la minute précédente.
2. Il contient un retournement : une affirmation puis ce qui la complique ou la prouve, une chute, une réaction.
3. Il finit sur une phrase, pas sur une traîne.

Aussi : démarrage rapide (pas d'introduction), une information, une histoire ou une réaction qui porte seule.
La durée suit le contenu : cible 20 à 60 s, jusqu'à 90 s si le passage le justifie, jamais plus de 180 s.
Qualité avant quantité : de 3 à 12 clips selon la richesse de la source. Ne jamais forcer.

Lives, gaming, réactions : Whisper ne voit pas l'écran. Si un passage réagit à quelque chose de visuel
(jeu, chat, don affiché), l'écrire dans `context_needed`. Se méfier des passages avec musique ou voix de
synthèse (dons lus en TTS) : la transcription peut y être fausse.

Signaux :

- Une zone très revue qui porte seule (action visible, chute, réaction) peut devenir un clip même avec peu de
  paroles : l'image raconte. Vérifier sur la planche qu'elle se comprend sans contexte. Mettre alors la borne
  là où l'action se termine : une borne placée à plus d'une seconde de toute parole est respectée telle quelle
  (`requested`), les autres sont calées sur les mots et les silences.
- Un passage sans signal peut rester excellent pour un Short (phrase citable, histoire complète) : le public
  du live n'est pas celui des Shorts. Le garder, mais le dire dans `reason`.
- Chaque zone chaude parmi les 5 premières reçoit une décision explicite : retenue (quel clip) ou écartée
  (pourquoi), dans la présentation finale.
- Après validation, chaque clip porte `evidence` (chaleur, revisionnage, mentions, énergie), calculé par Python.

## Écrire le plan

Fichier `projects/<projet>/clip-plan/clip_plan.json` (UTF-8). Chaque version validée est gardée dans `clip-plan/history/`, même si le fichier est réécrit.

```json
{
  "schema_version": 1,
  "source": "source/source.mp4",
  "clips": [
    {
      "id": "clip_001",
      "status": "proposed",
      "start": 243.4,
      "end": 276.2,
      "hook": "…",
      "topic": "…",
      "reason": "…",
      "context_needed": "aucun",
      "estimated_quality": 8,
      "title": "…",
      "caption": "…",
      "text_overlay": "…"
    }
  ]
}
```

- `id` : clip_001, clip_002… dans l'ordre chronologique. `status` : toujours `proposed`.
- `start` / `end` : secondes, début de la première phrase et fin de la dernière.
- Pour le public, dans la langue de la vidéo : `hook` (nouvelle accroche écrite pour un spectateur sans
  contexte), `title`, `caption` (légende de publication courte), `text_overlay` (texte des deux premières
  secondes, différent des mots prononcés).
- Pour l'utilisateur, en français : `topic`, `reason`, `context_needed`.
- `estimated_quality` : de 1 à 10, honnête.
- Ne pas écrire `snapped`, `duration` ni `evidence` : le validateur les calcule.
- Vidéo en anglais : on peut noter chaque hook avec
  `.venv\Scripts\python.exe C:\Users\Gigabyte\.claude\skills\yt-script\hookscore.py --hook "…"` et retravailler
  les plus faibles (heuristique indicative, pas une garantie).

## Valider puis présenter

1. `clipper plan validate <projet>` : corriger chaque ERREUR et relancer jusqu'à « Plan valide ».
   Les avertissements (clip court ou long, chevauchement) se jugent au cas par cas.
2. Présenter le tableau avec le début et la fin de chaque clip et sa chaleur mesurée, puis la décision prise
   pour chacune des 5 premières zones chaudes. S'arrêter : l'utilisateur approuve, modifie ou rejette
   (skill `clip-plan`). Ne jamais approuver à sa place.
