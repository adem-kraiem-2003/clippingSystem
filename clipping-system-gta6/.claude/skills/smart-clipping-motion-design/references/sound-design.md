# Sound design

## Principe

Un effet sonore doit correspondre à un événement visuel et rester sous la voix. Un son sans raison éditoriale n'est pas
ajouté. Les effets répétés ou empilés fatiguent l'oreille.

## Rôles sonores

Les rôles (`transition.*`, `text.*`, `accent.*`, `ui.*`, `data.*`, `comedy.*`, `ambience.*`) sont listés dans
`config/motions.yaml` (`sound_roles`). Chaque motion associe ses rôles à des moments internes (`start`, `item`, `peak`,
`end`) : le moteur choisit le fichier.

## Choix du fichier

- Le caractère sonore de la stratégie (`sound_character` dans `config/styles.yaml`) : `digital`, `organic`, `airy`,
  `cartoon`, `cinematic`.
- L'intensité : `subtle`, `normal`, `strong`.
- La rotation : un même fichier ne revient pas dans les 10 secondes.
- L'attaque du son est calée sur l'image de l'événement grâce à `impact_s`.

## Budgets

Les budgets sont dans `config/styles.yaml` (`max_motion_sfx_per_min`, `max_sfx_per_10s`, `max_sfx_per_min`). Le moteur retire
les sons de motion en trop : même rôle à moins de 0,25 seconde, plus de deux sons simultanés, dépassement du budget. Les
effets de la section `sfx` du plan ne sont jamais retirés par ces règles.

Une motion `sfx: none` reste muette. Les techniques à probabilité 0 (`cut`, `punch_in`, `zoom_smooth`, `bar_text`,
`couch_wall`) n'ont pas de son.

## Voix protégée

- Pendant la parole, un effet est ramené à 6 dB sous la voix locale. Les pauses de la phrase ne comptent pas.
- Un effet qui dépasse la voix plus de 80 ms fait échouer le QC (« voix et effets »).
- La musique s'efface 0,3 seconde après un coup grave.
- La voix n'est jamais coupée.

## Licences

- Sons générés localement (`original`, `generated:<recette>`) : aucun droit tiers.
- Packs Kenney (CC0) : importés avec `clipper assets sfx-import`, déclarés dans `assets/sfx/library.yaml`.
- Sons AURION : exclus, source non vérifiée.
- Musique : libre de droits uniquement, fournie par l'utilisateur ou choisie dans `clipper assets list`.

## Erreurs connues à éviter

- `pop_bubble` est devenu le son par défaut : le réserver aux apparitions de texte, ou le remplacer.
- Un même fichier répété à chaque chiffre (`cash_register` quatre fois dans un clip) : le QC le signale en « sons répétés ».
- Un son posé sur un texte qui apparaît pendant la parole : l'effet doit être léger ou absent.

> **Pas encore implémenté** : caler les impacts dans les micro-pauses entre deux mots ; varier les sons sur tout le lot ;
> contrôle d'un effet inaudible ou sans raison.
