# Journal d'exécution Style 2 (clip 3, pilote)

12 nov. 2026, après « je parle de montage : prépare une seule vidéo après amélioration ».

## Fait
- Carte `cartes/s03_s2.yaml` (même montage que `s03_v7` : 32,73 s, 129 mots ; seules des clés visuelles changent : `fx` sur les lignes Dossier, `sans_texte`, ligne finale coupée en deux).
- Code neuf : `tools/s2_kit.py` (table, pages, onglets, surligneur, badge, AJ détouré qui se range), `tools/s2_stories.py` (`dossier_s03`), branché par `import s2_stories` en bas de `v7_stories.py`. Pièces réutilisées de `v8_fx.py` (`typed`, `stamp`, `flashes`, `shake`).
- Clip `clips/s03s2` (base + détourage, 5 fenêtres), master `finals/s03s2_master.mp4`, aperçu `preview/s03s2.mp4`, comparaison `review/v7_s03s2/comparaison_s03v7_s03s2.png`.
- Mesures : 132 événements/min, 38 grands changements, aucun échec ; −14,4 LUFS ; Whisper 1,000 ; scènes Dossier 19 s (58 %).

## Écarts à la fiche `PRODUCTION_SHEETS/S03_DOCUMENTS_STYLE2.md` (aucun téléchargement n'a été fait)
| Séquence | Fiche | Fait |
|---|---|---|
| S3 | archive A1 (audition du Sénat) | badge d'employée dessiné (repli de la fiche) |
| S5 | carte du monde A3 + iris depuis le point | pile qui s'envole, « TO THE WORLD » tapé, point rouge ; pas d'iris |
| S6 | salle d'audience A2 | étiquette « IN COURT » dans le bandeau |
| S2 | « mise au point » (flou) vers l'archive | coupe (le flou de la vidéo de base n'est pas faisable sans calque dédié) |
| S7 | image figée désaturée + feutre | fond assombri de 30 % (le flux continue), voix rapportée, trait rouge |
| S10 | tampon PROOF sur la bande | PROOF reste derrière la tête (carte v7), bande de papier sans tampon |
| S11 | page à 31,09 s | la page entre à 30,15 s (début de la fenêtre) et se vide à « nothing » (31,20 s) |
| Sons | une famille de sons par pièce (fichiers listés) | rôles v7 existants (tic, détail, scène, mot) : à faire (ticket T8) |
| S3, S4 | AJ détouré à 0,55 | idem, ancré en bas à droite |

## À décider ensuite
- Télécharger A1 (audition du Sénat), A2 (salle d'audience), A3 (contour du monde), image par image, avec ton accord : ils remplaceraient le badge, l'étiquette IN COURT et le texte « TO THE WORLD ».
- Sons par famille (T8) ; calque B-roll vidéo (T1), nécessaire si A1 ou A2 sont acceptés.

## Clip 3 : note de l'utilisateur 8,5/10 (12 nov. 2026)

## Clip 8 en Style 2 (`s08s2`), même jour
- Carte `cartes/s08_s2.yaml` (lignes de la v8 ; fenêtres Dossier sur les lignes 4 et 7), histoire `dossier_s08` dans `tools/s2_stories_b.py` (branchée par `import s2_stories_b` en bas de `v7_stories.py`), master `finals/s08s2_master.mp4`, comparaison `review/v7_s08s2/comparaison_s08v8_s08s2.png`.
- Mesures : 210,6 événements/min, 36 grands changements, aucun échec, −14,5 LUFS, aucune image noire (une première version en avait 0,16 s : table de la carte éclaircie).
- Écarts à la fiche `S08_VERDICT_STYLE2.md` : façade B1 remplacée par TRIALS tapé ; carte des États-Unis B2 remplacée par le contour de la Californie dessiné en code (polygone de 25 points, sans le nom de l'État car AJ dit seulement « LA ») ; pas d'iris après la carte ; pas de B-roll ; sons existants seulement ; « Wow » reste sur AJ (D-S08-1 non tranchée).
- À regarder : le détourage d'AJ sur fond crème (registre) laisse un contour un peu irrégulier près du bras.

## Clip 8 Style 2 : séquence « damages » (12,45-17,59 s) refaite après retour de l'utilisateur
Problèmes vus sur l'image réelle à 14 s : fente de la barre absente (les images clés `gp-in` n'étaient définies que dans le module v7), deuxième « MILLION » affiché trop tôt (mauvaise occurrence du mot : 3e « million » et non la 2e), trous blancs du détourage d'AJ visibles sur fond crème plein cadre, chiffres petits, moitié haute vide, page qui sortait avant le tampon BAD.
Refonte : grande page crème sur la table sombre (comme le clip 3), chiffres de 260 px, fente visible, tampon DAMAGES sur la moitié gauche à « damages », libellés sur deux lignes, tampon BAD sur la moitié rouge, coupe sèche sur le studio. Le dégradé sombre vu sur la capture n'existe pas dans le master (image extraite à 14 s) : il vient du lecteur.
Leçon : sur fond clair le détourage laisse des trous ; garder AJ détouré devant la table sombre. Vérifier chaque `nth` de mot répété (`W(rows, mot, n, ...)`).

## Clip 2 en Style 2 (`s02s2`), 12 nov. 2026, avec la consigne « plus varié et flexible »
- Carte `cartes/s02_s2.yaml` (même montage que `s02_v7` : 26,74 s, 108 mots ; fenêtres Dossier/Écran sur les lignes 2, 3, 5, 6, 9 ; PSYCHOLOGY derrière la tête sur la ligne 8 ; `BROKEN` de la v7 retiré). Code : `tools/s2_ecran.py` (téléphone générique, cœur, pouce, balance, fil, grille, réticule, fissure, anneau qui tourne), `tools/s2_stories_c.py` (`dossier_s02`, branchée par `import s2_stories_c` en bas de `v7_stories.py`). Master `finals/s02s2_master.mp4`.
- **Flexibilité ajoutée au kit** : `aj_window(..., scale, origin)` : AJ détouré peut se ranger en bas à gauche, au centre, à droite, en haut, à n'importe quelle échelle ; teinte de table par scène. Dans ce clip : S3 bas-gauche .55 (table bleu-gris), S4 bas-centre .6 (brun chaud), S6 bas-gauche .5 (bleu nuit), S7-8 bas-droite .48 (gris), S10 bas-centre .55 (prune). Les clips 3 et 8 gardent leur recette « page + AJ en bas à droite » : à varier si tu le demandes.
- Mesures : 148,1 événements/min, 40 grands changements, aucun échec, −14,6 LUFS, aucune image noire, Whisper 0,986.
- Écarts à la fiche : image C1 remplacée par six cœurs qui montent ; incrustation ronde d'AJ remplacée par AJ détouré ancré (même méthode que les clips 3 et 8) ; plongée dans l'écran = le téléphone grossit et passe à droite (pas de flou) ; fissure faite de six traits (pas de morceaux qui se décalent) ; sons existants seulement ; pas de coup de fouet.

## Clip 2 : note 9/10 (« il manque un peu de finition de perfection »), 12 nov. 2026
Points de finition identifiés par moi, non corrigés pour l'instant : la fissure finale est un astérisque de six traits (pas de morceaux qui se décalent), le téléphone reste discret sur la table, « HAVING THE LIKES » est petit, pas de transition de type coup de fouet ni de plongée floue. Re-rendu possible sur demande.

## Clip 9 en Style 2 (`s09s2`), même jour : « être flexible et varié »
- Carte `cartes/s09_s2.yaml` (même montage que `s09_v7` : 21,55 s, 95 mots ; fenêtres sur les lignes 1-2, 4-5, 6-7), histoire `dossier_s09` dans `tools/s2_stories_d.py` (branchée en bas de `v7_stories.py`), master `finals/s09s2_master.mp4`. Pas de fiche préalable : conçu directement, hors des trois fiches de la vague 1.
- Variété : AJ haut-droite .5 / bas-gauche .5 / bas-centre .5 ; tables brun chaud, bleu nuit, vert-gris ; compositions toutes différentes de celles des clips 3, 8 et 2 (cercles, grille d'expérience, typographie géante, machine à sous).
- Mesures : 150,3 événements/min, 32 grands changements, aucun échec, −14,6 LUFS, aucune image noire.
- Retouche faite avant l'envoi : les signes « = » étaient illisibles (trop petits), remplacés par une accolade.
- Écarts à la sélection : pas de B-roll réel (machines à sous, manette) ; machine à sous dessinée en code ; sons existants seulement.

## Clip 9 Style 2 : version 2 après l'audit (7/10), 12 nov. 2026
- Version 1 (7/10) conservée : `finals/s09s2_v1_note7.mp4` et `tools/archive_s2_stories_d_v1_note7.py` (non importé).
- Code neuf : `tools/s2_formes.py` (silhouettes d'enfant et d'adulte, bocal, étiquette, rouleau, machine à sous avec manette ; réutilisable), `tools/s2_stories_d.py` réécrit (fil rouge = silhouette d'enfant ; une seule table `#1D2229` ; AJ à l'échelle 0,6 : haut droite, bas droite, bas gauche ; téléphone à l'échelle 1,2).
- Corrections de l'audit appliquées : objets reconnaissables, éléments plus grands (texte ≥ 56 px, silhouettes jusqu'à 540 px), fil rouge, une seule famille de fond, moins de vide.
- Mesures : 150,3 événements/min, 32 grands changements, aucun échec, −14,6 LUFS, aucune image noire.
- Reste à surveiller : au début de la scène du téléphone, l'écran est vide pendant que TIKTOK s'écrit ; le chevauchement des trois mots au moment de la fusion dure environ 0,15 s.
