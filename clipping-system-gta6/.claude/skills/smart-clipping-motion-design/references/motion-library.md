# Bibliothèque de motions : usage éditorial

Les statuts, paramètres exacts, zones, durées et sons se lisent dans `config/motions.yaml` (`clipper motion list`).
Ce fichier décrit seulement **quand** employer chaque technique. Les intentions sont des hypothèses sur les 16 noms de
référence : aucune vidéo de référence n'a été fournie. Les influences créatives (Abdaal, Hormozi, Schiffer, Colin and
Samir, Hillier-Smith) sont aussi des hypothèses, jamais une copie de style.

## Familles et zones

- **camera** (`digital_zoom`, `zoom_through`, `pull_back_reveal`) : mouvements du cadre. Jamais pendant un zoom.
- **graphic** et **text** : titres, listes, graphiques, cartes, papier, verre. Zone `upper` (demi-bande) ou `band`.
- **mask** (`frame_break`, `green_screen`, `couch_wall`) : demandent le détourage de la personne (lot 2).

`face_cover` indique si la motion couvre le visage (`none`, `partial`, `full`). Une motion ne couvre jamais les
sous-titres.

## Les 16 techniques de référence

| Technique | Quand l'employer | À éviter | Repli |
|---|---|---|---|
| Digital Zoom | une réaction ou un mot choc, plutôt sur un moment vif | passage calme, visage absent, plan large | punch_in |
| Zoom-Through Cut | changement de sujet ou de lieu, au moment d'une coupe réelle | milieu d'une phrase, deux zooms rapprochés | cut |
| Pull-Back Reveal | révélation ou contexte : on part serré, on recule | visage déjà serré, durée sous 1 s | zoom_smooth |
| Checklist | énumération orale : trois à cinq éléments | un seul élément, plus de cinq | list_scene |
| Chart Grow | chiffre ou comparaison exacte, prononcée | chiffre approximatif ou inventé, plus de quatre valeurs | stat_text |
| Headline Wipe | titre qui claque : accroche, révélation | plus de 28 caractères, répétition des sous-titres | headline_text |
| Doodle Boil | annotation sur une blague ou une insistance | passage grave, deux annotations à la fois | aucun |
| Phone Mockup | application, site, réseau, message | marque reproduite à l'identique, capture réelle sans droits | headline_wipe |
| Glass Type | citation ou définition à retenir, passage posé | plus de 60 caractères, passage très rapide | bar_text |
| Orbit | plusieurs éléments liés autour d'un centre | éléments sans lien, plus de six | checklist |
| UI World | notifications, paiements, vues, abonnés, passage d'argent | passage calme, plus de quatre cartes | phone_mockup |
| Cover Story | une personne ou un événement présenté comme une une | nom réel d'un magazine, plus d'une fois par clip | headline_wipe |
| Paper Cut | anecdote ou souvenir, ton fait main | passage très rapide, ton grave | headline_wipe |
| Frame Break | moment le plus fort, la personne déborde de la barre | visage absent, plus d'une fois par clip | zoom_strong |
| Green Screen | le lieu dont on parle, fond illustré à licence vérifiée | visage absent, image sans licence | broll_top_half |
| Couch Wall | idée clé qui reste à l'écran, derrière la personne | mur chargé, texte long | bar_text |

Les replis sont appliqués par le catalogue quand la technique n'est pas utilisable. Aujourd'hui, un repli à la lecture
d'une ressource manquante n'est pas implémenté : le signaler au lieu de le supposer.

## Limites connues

- Digital Zoom ne tombe pas seulement sur les jurons : varier les déclencheurs.
- Zoom-Through : le pic doit tomber sur une coupe réelle, pas sur un mot isolé.
- Glass Type : le verre repose sur une copie floue de la bande, pas sur la vidéo sous-jacente.
- Cover Story ne fige pas l'image sous la couverture.
- Les écrans de téléphone et les cartes d'interface sont des illustrations.
- Le zoom de caméra est plafonné à 1,45.
