# Timeline, contrôles QC et vérification des motions

## Timeline unifiée

`edit/<clip>.timeline.json` et `edit/<clip>.timeline.md` sont écrits à la validation. Ils mettent sur un seul axe, en
temps du clip monté, tous les événements : `motion`, `sfx`, `zoom`, `transition`, `caption`, `overlay`, `broll`, `music`.

Chaque événement a un identifiant, un type, un début et une fin, une raison, une priorité (1 à 3), une confiance, un
repli et une origine (`spec` pour un choix écrit, `auto` pour un son ajouté par le moteur). Le schéma est dans
`schemas/timeline.schema.json`.

Lire le fichier `.md` avant d'approuver : il montre la décision et sa raison, ligne par ligne. Les sous-titres sont dans
le `.json` seulement.

## Contrôles QC (`clipper preview` et `clipper qc`)

Contrôles propres au montage motion :

- **voix et effets** : écart effets/voix et durée au-dessus du plafond. Échec au-delà de `masking_max_over_s` (0,08 s).
- **sons répétés** : même fichier à moins de 10 secondes (avertissement).
- **sons empilés** : plus de deux sons simultanés (avertissement).
- **synchro des sons** : un son motion doit tomber à moins d'une image de son événement (échec sinon).
- **vidéos des motions** : chaque WebM transparent existe et correspond à sa motion (échec sinon).

Contrôles généraux : format, durée, décodage, images noires et figées, silences, volume (cible −14 LUFS, crête vraie au
plus −1 dBTP), textes dans la zone sûre, filigrane (campagne), sous-titres visibles, visage cadré (Juvon).

Un avertissement n'est pas un échec, mais il se lit : il indique souvent une décision éditoriale à revoir.

## Vérification réelle des motions

`clipper motion verify <projet> [--motion <id>] [--catalog-update]` :

- rend chaque motion avec la vraie chaîne de production, sur un clip réel du projet ;
- mesure des critères propres à chaque technique (signature des événements, lisibilité, dépassement de zoom, etc.) ;
- écrit les résultats dans `assets/motion_cache/verification.json` du projet et les composites dans `verify/` ;
- **n'écrit le catalogue `config/motions.yaml` que si `--catalog-update` est passé** (défaut : ne rien écrire).

Une motion ne passe `verified` que si le rendu et toutes les mesures sont bons. Sinon son statut garde sa valeur et la
preuve de l'échec est gardée.

Limites :
- la preuve de `verification.json` est écrasée à chaque passage : une motion `verified` peut ne plus avoir de preuve
  dans ce fichier, seulement son composite dans `verify/` ;
- la vérification porte sur un seul clip. Un clip de plus ou de style différent peut révéler d'autres défauts ;
- personne n'a regardé les composites : une mesure réussie ne remplace pas un œil humain.

Lot 2 : `clipper motion verify` refuse de tourner sans le modèle `paths.mask_model` (`config/hardware.yaml`).

## Tests

- `pytest` : suite complète, marqueur `slow` désélectionné par défaut (besoin du modèle Whisper, du GPU ou du réseau).
- Tests de référence : `tests/test_motion_*.py`, `tests/test_beats.py`, `tests/test_sfx_import.py`, `tests/test_edit_timeline.py`,
  `tests/test_compose_sync.py`, `tests/test_letterbox.py`.
- Un changement de motion se valide par ses tests puis par `clipper motion verify` puis par un aperçu.
