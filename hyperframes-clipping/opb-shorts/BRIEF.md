---
workflow: general-video
flow: companion
storyboard: yes
message: "Trois Shorts verticaux de la campagne Juvon, montés à 100 % dans HyperFrames, qui montrent jusqu'à 14 des 16 styles de montage sans cacher le visage."
destination: shorts
aspect: 1080x1920
language: en
length: 19s, 33s et 49s
audience: spectateurs de Shorts, campagne Clingman Clips x Juvon (@dwnengine)
---

## Intent

Test du passage au montage 100 % HyperFrames : les clips 9:16 bruts de `clips_raw` (sans montage) sont recadrés,
coupés, sous-titrés et habillés dans HyperFrames. Python ne décide plus du montage : Claude écrit les compositions.
Le pipeline Python existant reste intact et sert de point de comparaison.

## Assets

- D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2\clips_raw\clip_004_source.mp4 — 19 s, avis sur la cuisine dominicaine
- D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2\clips_raw\clip_005_source.mp4 — 33 s, les deux rêves à 16 ans
- D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2\clips_raw\clip_006_source.mp4 — 49 s, les règles du succès
- clip_00X_words.json, à côté de chaque vidéo — mots horodatés, source des sous-titres et des instants
- D:\clipping-system\assets\broll\web_pyrite.jpg — pyrite, CC0 (Wikimedia Commons), fond de Green Screen

## Customizations

- Cadrage façon jj15 (campagne Juvon) : barres noires, image carrée au centre, une phrase fixe dans la barre du haut, sous-titres d'un mot à la fois.
- Les 16 styles du catalogue (config/motions.yaml du pipeline Python) servent de bibliothèque : 14 utilisés, Phone Mockup et UI World exclus car aucun clip ne parle d'appli.
- Détourage de la personne (Couch Wall, Green Screen, Frame Break) : masque u2net déjà présent, préparé hors HyperFrames en vidéo transparente.

## Notes

- Tout texte affiché reprend des mots prononcés. Rien d'inventé : pas de chiffre, de nom ni de logo.
- Le visage reste à l'écran au moins 75 % du temps (règle de la campagne Juvon).
- Musique libre de droits uniquement ; aucune musique fournie pour l'instant : voix seule et effets sonores CC0 (packs Kenney).
- Aucun téléchargement sans accord explicite ; HyperFrames 0.8.141 local, sans mise à jour.
- Pas de rendu avant approbation de la planche, puis de la composition en aperçu.
