# Règles éditoriales

## Principe

Une motion sert un passage précis : un chiffre, une liste, une application, une révélation, une blague. Elle n'est jamais
un habillage. Un passage calme reste calme. Quand rien ne sert le propos, on ne met rien.

## Quand ajouter une motion

- Le passage a une nature identifiée (`beat` du catalogue : number, enumeration, app_mention, money, loss, quote,
  reveal, joke, person, place, event…).
- La motion montre ou organise ce qui est dit, sans répéter les sous-titres.
- Le texte affiché vient des mots prononcés au même instant (vérifié par `text_fidelity`).
- La durée tient dans le `min_s` et le `max_s` de la technique.
- Une image ou un graphisme peut être lu en 9:16 en moins de 2 à 3 secondes.

## Quand s'abstenir

- Passage calme, grave, ou très rapide.
- Pas de nombre, de liste ou de nom réel à montrer.
- Le visage est déjà couvert ou presque (règle des 75 % en Juvon).
- La même technique revient dans le délai de réutilisation (`cooldown_s`).
- La motion chevaucherait un B-roll ou une carte, un zoom (pour la caméra), ou le texte de la moitié haute.
- Un fond ou une image sans licence vérifiée.

## Densité et variété

- Les densités viennent de `config/styles.yaml` (`max_motions_per_min`, `motion_min_gap_s`) : ne pas les contourner.
- Une motion principale à la fois, plus un accent au plus (doodle ou caméra).
- **Ne pas laisser un seul panneau dominer.** Un clip dont plus d'un tiers du temps est en demi-bande sombre est une
  formule répétée. Varier les techniques entre les clips d'un même lot.
- **Ne pas répéter la même formule** : citation en verre, zoom sur un juron, liste. Une motion qui revient à l'identique
  dans plusieurs clips doit être justifiée à chaque fois.
- Éviter les longues plages sans rien (plus de 6 secondes en rythme rapide) sauf si le passage est calme ou
  intentionnellement sobre.
- Ne jamais empiler titre, effet et zoom sur la même seconde.

## Calibrer le rythme

- Passage lent ou émotion grave : `energy: calm`, techniques posées (`pull_back_reveal`, `paper_cut`, `glass_type`).
- Passage vif, humour : `energy: medium|high`, techniques courtes (`digital_zoom`, `doodle_boil`, `headline_wipe`).
- Un chiffre ou une comparaison n'est mis en graphique que s'il est exact et prononcé. Une locution comme « a thousand
  times more » n'est pas un chiffre à graphiquer.

## Règles de campagne (`config/campaigns.yaml`)

- **Juvon** : musique libre de droits, effets et B-roll permis, pas de filigrane. Le visage doit rester à l'écran au moins
  75 % du temps. Les plans `full` le cachent ; les motions avec `face_cover: partial` ou `full` comptent dans ce total.
- **Curious Mike** : pas de son, pas de B-roll, pas de motion graphique par-dessus l'image. Seuls les mouvements de caméra
  sont permis. Sous-titres et filigrane : voir `clip-edit/SKILL.md`, section 0.

## Fidélité

- Tout texte affiché doit venir de ce qui est prononcé. Une paraphrase volontaire se déclare (`paraphrase: true`) et
  donne un avertissement.
- Ne jamais écrire un élément absent du passage (une troisième étape, un troisième rêve). Relire la liste contre la
  transcription.
- Pas de notification, de chiffre ou de marque inventés. Les écrans de téléphone et les cartes d'interface sont
  illustratifs : le dire dans la raison.
