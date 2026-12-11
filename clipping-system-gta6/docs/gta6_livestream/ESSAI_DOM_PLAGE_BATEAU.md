# Essai réel : deux clips de dasgasd3m (plage, bateau), 19 nov. 2026

Campagne RUCKUS × dasgasd3m. Sources : deux clips Kick téléchargés par l'utilisateur (`C:\Users\Gigabyte\Downloads`,
référencés, jamais copiés). **La note des clips reste celle de l'utilisateur** ; les contrôles ci-dessous sont des
mesures, pas un jugement de qualité.

## Décisions de l'utilisateur (19 nov. 2026, dans la conversation)

| Question | Réponse |
|---|---|
| Facecam de la plage (haut gauche) et du bateau (haut droite) | « Oui, les deux » → `gta layout-approve` lancé pour chacune |
| Plans de clips (plage 0–44 s, bateau 0–24,5 s) | « Oui, les deux » → `plan approve` |
| Droits | « Oui, permission RUCKUS » → statut `permission` inscrit dans les deux `project.json` |
| Chat incrusté (insultes visibles) | « Le flouter » → section `blur` codée (voir `CENSURE.md`) |
| Gros mots | « Oui, bipe-les aussi » |

## Les deux aperçus

| Clip | Brut → final | Mise en page | Accroche (bande du haut) | Censure |
|---|---|---|---|---|
| plage | 44,0 → 41,6 s | `gameplay_pip`, webcam en haut à gauche | HE TOOK ON THE WHOLE GYM | 24 bips, 26 mots masqués, chat flouté |
| bateau | 24,6 → 18,7 s | `gameplay_pip`, webcam en haut à droite | HE LOOKED TOO HAPPY | 5 bips, 5 mots masqués, chat flouté |

Fichiers : `projects/dom_gta6_<clip>/previews/clip_001_preview.mp4` (et `_preview_sheet.jpg`). Premiers aperçus
gardés en `clip_001_preview_v1.mp4`.

Choix de montage :
- **Mise en page** : aucune réaction de Dom n'est mesurée dans les deux clips (`signals/reaction_cues.json` vide),
  donc les mises en page empilées (webcam en haut, jeu en bas) sont refusées par la règle ; `gameplay_pip` garde le
  jeu en grand et la webcam en médaillon.
- **Bateau** : commence à « Oh, he's canoeing? » (6,0 s). Les 6 premières secondes (« Hey, hook us a brick, fat
  ass… book in a conjugal… ») n'ont pas de lien avec le gars en canoë ; on ne sait pas si c'est Dom ou un personnage
  du jeu. Réversible : `structure.start` → `w_000001`.
- **Plage** : finit à 43,1 s, sur l'écran « wasted » (noir ensuite). Le mot « He » (36,5 s) est caché des
  sous-titres (la suite de la phrase n'est pas dans le clip ; « was looking » à 50,6 s est une invention de Whisper
  sur la carte de fin Kick). « you » et « to », de durée nulle chez Whisper, rattachés au mot voisin.
- **Crédit** : `kick.com/dasgasd3m` dans la bande du haut sur les dernières secondes.
- Ni zoom, ni effet, ni musique (R5). Stratégie `GTA_STANDARD`, sous-titres `clean`.
- **Cadre** : l'identité de `styles.yaml` (bandes noires, image presque carrée) s'applique aussi au GTA. Un 9:16
  plein écran demanderait un réglage d'identité propre au profil GTA (non fait, choix de style à valider).

Corrigé après le premier aperçu : le médaillon changeait de coin chaque fois que l'action passait le milieu (il est
désormais fixé par plage, opposé à la position médiane de l'action : `compositor.pip_on_left`) ; l'accroche et le
crédit chevauchaient le médaillon (passés en position `top`, dans la bande noire) ; la plage finissait sur ~1 s de noir.

## Contrôle qualité (mesures)

Les deux : état `ok`. Facecam vue dans le médaillon (6/6 et 5/6 images), gameplay 90 % du clip, chronologie
respectée, aucune allégation interdite, aucun mot interdit en clair, bips mesurés dans le rendu (5 et 24). Le flou du
chat a été vérifié à l'œil sur le bateau, aux deux instants où l'insulte était lisible (rien de lisible).

## À écouter et regarder (Claude n'entend pas le son)

- Chaque bip (insulte raciale seulement, depuis le choix final) couvre-t-il tout le mot ? Plage : 3 bips ; bateau :
  2 bips (temps du clip monté dans `edit/clip_001.render.json`, `gta.censored`).
- Whisper a-t-il manqué une insulte ?
- Bateau, 0–6 s de la source : Dom ou le jeu ? À garder ?
- Les sous-titres du jeu (petit texte blanc en bas de l'image) restent visibles sous les nôtres.

## Légendes de publication proposées (à relire)

Exigences du brief : créditer dasgasd3m, renvoyer vers kick.com/dasgasd3m, tag #dasgasdom3.

- Plage : `Dom picked a fight with the whole beach gym 💀 Watch dasgasd3m live on kick.com/dasgasd3m #dasgasdom3`
- Bateau : `Dom had no mercy for the canoe guy 😭 Watch dasgasd3m live on kick.com/dasgasd3m #dasgasdom3`

Autres hashtags : à choisir par l'utilisateur (pas de mots-clés inventés).

## v1 notée 4/10 (« pas intéressant à regarder »), puis v2 sur la plage

Diagnostic, en comparant avec le **format d'exemple du brief** (TikTok @keepyallplug, clip GTA de Kai Cenat, regardé
le 19 nov. 2026) : webcam du streamer en grand en haut (~30 %), jeu sur tout le reste du 9:16, **titre-phrase dans une
boîte blanche** à la jonction, affiché tout le clip. La v1 faisait l'inverse : image presque carrée entre deux
bandes noires, visage de Dom minuscule en médaillon, accroche de 2 à 4 s seulement.

v2 (prototype sur la plage seulement, `previews/clip_001_preview.mp4`, comparaison `previews/comparaison_v1_v2.jpg`) :
- plein cadre 9:16 pour les projets GTA (`render.full_frame` de `config/gta.yaml`, `gta_render.profile_settings`) ;
  les podcasts gardent leurs bandes ;
- `gameplay_facecam_stack` : webcam en haut (30 %), cadrée sur le visage avec de la place au-dessus de la tête
  (`facecam_focus`, `compositor.FACE_HEADROOM`) ; la pile n'exige plus une réaction mesurée
  (`render.stack_requires_reaction: false` ; c'était une règle de la phase 4, pas une révision de l'utilisateur) ;
- titre fixe « Dasgas Dom Tried To Fight The Whole Beach Gym In GTA 6 » (nouveau style `title` : texte sombre sur
  boîte claire) ; crédit kick.com/dasgasd3m retiré de l'image (dans la légende de publication).

Gardés : `edit/clip_001.edit.v1_note4.json`, `previews/clip_001_preview_v1_note4.mp4`, `_v1.mp4`, `_v2a.mp4`
(v2 avant le cadrage sur le visage).

**Note de l'utilisateur sur la v2 : 7/10** (19 nov. 2026). Consigne qui l'accompagne : « on ne cherche pas la
perfection », « on cherche le volume » (la campagne paie au nombre de vues : beaucoup de clips corrects plutôt que
quelques clips peaufinés). Ne plus peaufiner un clip au-delà de ce niveau sans demande.

Censure finale (choix de l'utilisateur) : insultes visant un groupe bipées **et** masquées à l'écran ; gros mots
audibles, masqués par des astérisques dans les sous-titres seulement (« f*** »). Plage : 3 bips ; bateau : 2 bips.

Le bateau est maintenant au même format que la plage (v2). Ses fichiers v1 sont gardés : `edit/clip_001.edit.v1.json`,
`previews/clip_001_preview_v1_pip.mp4`.

Pas changés : aucun zoom, effet ni coupe de rythme.

## Les 3 autres vidéos (20 nov. 2026, consigne : « prépare les 3 autres clips », objectif volume)

| Projet | Décision de l'utilisateur | Aperçu |
|---|---|---|
| station | facecam, plan (0–40 s) et droits « permission » validés | 21,7 s : silences resserrés (18 s retirées), titre « Dasgas Dom Can't Believe $44 For Gas In GTA 6 », 1 bip (12,3–12,7 s), 5 gros mots masqués à l'écran |
| ponton | idem (13–71 s, note estimée 4/10, gardé pour le volume) | 48,9 s : titre « Dasgas Dom Goes Off On Everyone On The Dock In GTA 6 », aucun bip, 16 gros mots masqués à l'écran |
| appartement | **écarté** (« L'écarter ») | pas de clip : presque toute la vidéo montre un personnage quasi nu en plans rapprochés et un dialogue sexuel explicite ; le brief demande de couper, rendre muet ou flouter le contenu adulte |

Même format que la plage et le bateau (v2). Choix : la station et le ponton ont des silences de 5 à 9 s (marches,
attentes) : `pauses` les resserre à 1 s (station) et 0,5 s (ponton, avec la chute « Get out! » sortie du `payoff`,
sinon le silence de 8 s devant elle est protégé). Le ponton reste visuellement faible (aucune fenêtre de jeu
détectée) : il tient sur la voix de Dom.

Corrections de sous-titres (mots de durée nulle chez Whisper qui disparaissaient) : station « are you » ; ponton
« I don't », « give a ». Whisper place « Bitch, » du ponton à 12,8 s alors que la voix mesurée commence vers 13,4 s :
décalage connu (environ 0,6 s) ; les sous-titres du ponton peuvent être légèrement en avance ou en retard, à
vérifier à l'écoute.

À écouter : le bip de la station (12,3 s) ; les passages resserrés (coupes dans le son) ; le ponton, de 0 à 10 s et
vers 45 s (« get out »).

## Reste à faire

1. L'utilisateur regarde et écoute les aperçus, puis approuve (`clipper edit approve <projet> clip_001`) ou demande
   des changements. Claude n'approuve jamais à sa place.
2. Après approbation : `clipper render <projet>` (rendu final). Rien n'est publié par Claude.
