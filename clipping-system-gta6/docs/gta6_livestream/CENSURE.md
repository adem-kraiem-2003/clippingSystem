# Censure des mots interdits (profil GTA6_LIVESTREAM)

Ajoutée le 19 nov. 2026 pour la campagne RUCKUS × dasgasd3m : le brief demande que le contenu respecte les règles des
plateformes (« couper, rendre muet ou flouter » ce qui est offensant). Les transcriptions des 5 vidéos de Dom
contiennent des insultes visant un groupe et beaucoup de gros mots.

## Ce qui est fait, et où

| Liste (`config/gta.yaml`, section `censor`) | Au son | À l'écran |
|---|---|---|
| `audio` : insultes visant un groupe | bip 1 kHz (ou silence avec `mode: mute`) | mot masqué (« n****, ») |
| `captions` : gros mots (fuck, shit, bitch…) | audibles | masqués par des astérisques (« f***, ») |

Historique des choix de l'utilisateur, le 19 nov. 2026 : gros mots d'abord masqués à l'écran seulement, puis bipés
aussi (« Oui, bipe-les aussi » : 24 bips en 41 s sur la plage), puis **audibles** (« keep fuck and bad words »), avec
les astérisques gardés dans les sous-titres (« pour sous-titre garder * cache les mots vulgaires »). Pour biper les
gros mots de nouveau, passer leurs motifs de `captions` à `audio` dans `config/gta.yaml`. Les insultes visant un
groupe restent coupées (règles des plateformes, exigées par le brief).

- **Où** : sur tout clip d'un projet GTA, quelle que soit la mise en page (`gta_render.extend_render`). Les projets
  podcast ne sont pas touchés : leur plan de rendu reste identique octet pour octet (empreinte podcast vérifiée).
- **Quand dans le mixage** (`render._mix_audio`) : sur la piste montée (voix et jeu ensemble, la source n'a qu'une
  piste), **avant** les bruitages, la musique et la normalisation à −14 LUFS. Les bruitages ajoutés ensuite ne sont
  donc pas coupés.
- **Instants** : ceux des mots Whisper, reportés dans le temps du clip monté (un mot retiré au montage est ignoré).
  Comme Whisper se trompe d'environ 0,1 s, chaque coupure prend une marge (`pad_s`) et dure au moins `min_span_s`,
  centrée sur le mot. Deux coupures séparées de moins de 0,15 s sont fusionnées (sinon un éclat de voix passe entre
  deux bips). Fondus de `fade_ms` aux bords contre les clics.
- **Masquage** : première lettre gardée, le reste en étoiles, ponctuation intacte. Les motifs couvrent le mot entier
  et listent les formes une à une, pour ne pas toucher des mots ordinaires (« niggle », « shitake », « Dickens »).

## Contrôles (QC, `gta_qc.censor_checks`)

- `gta_censor_text` : échec si un mot de l'une des deux listes est encore affiché en clair (sous-titres ou textes ajoutés).
- `gta_censor_audio` : mesuré dans le fichier rendu. Bip : plus de la moitié de l'énergie doit être autour de la
  fréquence du bip ; silence : niveau efficace sous 0,01. Échec si le son est illisible. Sans rendu : alerte.

Ces contrôles prouvent que **le bip est bien posé aux instants de Whisper**, pas que **le mot est entièrement
couvert** : seule une écoute le confirme.

## Limites

- **Un mot que Whisper n'a pas écrit n'est pas coupé.** Si Whisper entend « Nick » au lieu de l'insulte, rien ne
  se passe. Les passages listés au rapport d'essai sont à écouter.
- Le chat incrusté dans la vidéo source (texte des spectateurs) n'est pas couvert par la censure des mots : c'est de
  l'image. Il se floute avec la section `blur` du plan de montage (voir ci-dessous).
- Les propos à caractère sexuel ne sont pas dans les listes (ex. appartement, 174,7 s) : c'est un choix de passage,
  pas de censure mot à mot.

## Chat incrusté : zones floutées (`blur`)

Ajoutée le 19 nov. 2026 (choix de l'utilisateur : « flouter »). Le chat des spectateurs est incrusté dans l'image de
dasgasd3m, en bas à gauche, et contient des insultes (bateau, 14,8 s et 21,9 s).

- **Plan de montage** : `blur: [{x, y, w, h, reason}]`, en fractions de l'image source, au plus 4 zones, sur tout le
  clip. Absente des plans podcast (le plan reste identique) ; refusée hors profil GTA.
- **Rendu** (`compositor.blur_zones`) : appliqué à l'image source **avant** la mise en page, donc flou quel que soit
  le cadrage (plein cadre, empilé, image entière sur fond flou). Réduction de 24 fois puis flou : le texte devient
  illisible. Fondu de 2 % de la largeur **autour** de la zone ; l'intérieur reste entièrement flou.
- **Zone mesurée chez dasgasd3m** (plage et bateau) : x 0–0,27, y 0,63–1 (le chat s'allonge jusqu'à 0,66 sur l'écran
  « WASTED »). Elle couvre aussi la mini-carte du jeu.
- Tests : `tests/test_gta_blur.py` (texte illisible, reste de l'image identique au pixel, refus hors image et hors
  GTA, flou présent dans le cadre en plein cadre et en image entière sur fond flou).

## Sur les vidéos de Dom (19 nov. 2026)

Mots trouvés par Whisper (insultes bipées + gros mots masqués à l'écran) : appartement 2 + 22, bateau 2 + 3,
plage 3 + 23, ponton 0 + 16, station 1 + 5. Fichiers d'écoute (son réel, bips posés par le code, rien d'autre) dans
`projects/dom_gta6_plage/ecoute_censure/` et `projects/dom_gta6_bateau/ecoute_censure/` :
- `*_bips.wav` : première version, insultes seules ;
- `*_bips_tout.wav` : insultes et gros mots, avant la fusion des coupures proches ;
- `*_bips_tout_v2.wav` : version actuelle (coupures à moins de 0,15 s fusionnées, `censor.MERGE_GAP_S`).

Premiers bips (insultes seules), en secondes de la source :

| Clip proposé | Bip | Whisper |
|---|---|---|
| plage 0–44 s | 18,12–18,52 · 26,32–26,72 · 30,76–31,16 | 18,22–18,42 · 26,42–26,62 · 30,88–31,04 |
| bateau 0–24,5 s | 17,73–18,13 · 23,39–23,79 | 17,84–18,02 · 23,54–23,64 |

À écouter : le mot est-il entièrement couvert, et Whisper en a-t-il manqué un ? Sur la plage, 26 mots bipés en
44 s (24 coupures après fusion, 12,1 s de bip, soit 27 % du clip) : à juger à l'écoute, un clip trop bipé
peut devenir pénible à suivre. Le bateau : 5 coupures en 24,5 s.

## Tests

`tests/test_censor.py` : motifs (insultes, gros mots, mots ordinaires épargnés), masquage, report dans le temps du
clip, bip et silence sur le signal, sous-titres masqués par `extend_render`, QC texte, et un vrai rendu où le bip est
mesuré, plus un cas négatif (coupure déplacée sur un passage audible : le contrôle échoue).
