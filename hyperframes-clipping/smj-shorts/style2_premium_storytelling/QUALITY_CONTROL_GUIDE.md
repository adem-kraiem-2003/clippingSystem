# Guide de contrôle qualité : Style 2

Six portes. Un clip ne passe à la suivante que si la précédente est verte. **La note finale est celle de l'utilisateur** ; ces contrôles servent à ne pas lui faire perdre de temps.

## Porte 0 : la fiche (avant tout code)

- [ ] Chaque séquence a ses 15 champs remplis ; aucun « à définir ».
- [ ] Chaque texte affiché figure mot pour mot dans les paroles.
- [ ] Chaque image à trouver a une requête exacte, une licence, des critères de refus et un repli.
- [ ] Trois mondes au plus, quatre types de transition au plus, un seul mot derrière la tête.
- [ ] Les six temps du récit sont placés, et la fin rappelle l'ouverture.

## Porte 1 : les images (avant le montage)

- [ ] Accord de l'utilisateur obtenu pour chaque téléchargement.
- [ ] Registre rempli (`assets/style2/REGISTRE.md`).
- [ ] Image par image : aucun logo ni marque lisible, aucun écran d'appli lisible, aucun enfant identifiable en détresse, aucun filigrane.
- [ ] Licence lue sur la page source (pas supposée) ; domaine public ou licence commerciale.
- [ ] **Exactitude** : l'image ne laisse croire rien d'autre que ce qui est dit (une salle générique n'est pas présentée comme celle du procès ; une archive est datée par le seul fait dit).
- [ ] Rien de généré ni de retouché par IA.

## Porte 2 : les images fixes (avant le rendu)

Avec `render_smj_s2.sh <carte> snap`, deux ou trois instants par séquence, puis comparaison avec la fiche :
- [ ] Chaque pièce est là, à sa place, à sa taille, sur son mot.
- [ ] Le visage n'est jamais coupé par une pièce (sauf le Dossier, où AJ est détouré).
- [ ] Les textes restent dans le cadre utile : x 72-1008, y 120-1640 (zone des boutons de l'appli à droite et en bas laissée libre).
- [ ] Taille de texte ≥ 44 px ; 6 mots au plus par graphisme.
- [ ] Un seul élément rouge à l'écran.

## Porte 3 : mesures automatiques (après le rendu)

| Mesure | Outil | Seuil Style 2 |
|---|---|---|
| Format, images noires, images figées, sonie | `controles_master.py` | 1080 × 1920, 30 i/s, aucune image noire, aucune image figée hors gels voulus, −14 ± 0,5 LUFS, crête ≤ −1 dBTP |
| Rythme | `check_pacing_rl.py` (dans le journal de rendu) | aucun échec ; premier événement avant 1 s ; grand changement toutes les 4 s au plus |
| Sous-titres contre l'audio final | `verifier_transcription.py` | ressemblance ≥ 0,97 ; chaque écart listé pour l'écoute |
| Visage plein (studio) | `controle_style2.py` (T9) | 35 à 60 % de la durée |
| Visage présent (studio, figé, détouré) | idem | 75 % au moins |
| Insert sans AJ | idem | chacun de 1,2 à 3,5 s ; cumul ≤ 6 s |
| Types de transition | idem | ≤ 4 |
| Rouges simultanés | idem | ≤ 1 |
| Changement visible | idem | toutes les 1,5 à 2,5 s en moyenne dans la montée ; aucun trou de plus de 3 s |
| Effet avant son mot | idem | aucun (tolérance 40 ms) |

## Porte 4 : regard humain (moi, puis l'utilisateur)

Regarder l'aperçu **sur un téléphone, son allumé**, une fois sans pause, puis répondre :
1. À 1 s, sait-on de quoi parle le clip ?
2. Chaque image apprend-elle quelque chose (qui, où, quand, quoi, combien) ? Laquelle n'apprend rien ?
3. Y a-t-il un moment qui fait « gabarit », « appli de sous-titres » ou « IA » ? Lequel ?
4. Une transition a-t-elle attiré l'attention sur elle-même plutôt que sur l'histoire ?
5. Comprend-on la phrase-clé sans lire les sous-titres ?
6. La dernière image répond-elle à la première ?
7. Note sur 10, et ce qui manquerait pour 9,5.

## Grille de note (repères pour viser 9 à 9,5)

| Critère | 7 (Style 1 actuel) | 9 et plus (Style 2 visé) |
|---|---|---|
| Qualité éditoriale | le bon moment, bien coupé | idem, et chaque seconde sert l'argument |
| Storytelling | une idée par clip | une idée qui progresse : accroche, pièces, pause, révélation, rappel |
| Pertinence des images | aucune image, ou des émojis | 2 à 4 images réelles, chacune répond à qui / où / quand / quoi / combien |
| Motion design | formes simples dans le bandeau | 4 à 7 pièces qui expliquent, avec matière (papier, interface), profondeur, timing au mot |
| Transitions | coupe | 3 ou 4 types, chacun lié à un passage du récit |
| Rythme | paliers de zoom | paliers de zoom + alternance studio / pièces, une pause avant la révélation |
| Lisibilité | sous-titres solides | idem, aucun empilement de textes |
| Cohérence | palette tenue | palette tenue, quatre mondes reconnaissables |
| Rétention | accroche verbale | accroche verbale **et** visuelle, question ouverte avant 3 s, fin en boucle |

## Les signes d'un rendu « fait par une IA » (à chercher, image par image)

Émojis autocollants ; tout centré et symétrique ; même courbe d'animation partout ; même transition partout ; effet avant son mot ; image d'appui banale (poignée de main, marteau, écran vert) ; lueurs, particules, dégradés ; pilule de sous-titres colorée ; textes d'interface inventés ; mot chromé ; une idée visuelle différente par phrase sans fil ; trop d'effets en même temps.

## Porte 5 : publication

- [ ] Légende avec #SocialMediaJustice, ton calme, aucune promesse d'argent ni de résultat.
- [ ] Lien du site dans la bio du compte.
- [ ] Mentions de licence si une image l'exige (aucune avec Pexels, Pixabay ou le domaine public ; à vérifier au registre).
- [ ] Couverture = image signature du clip.
- [ ] Soumission dans les 30 minutes ; ligne ajoutée à `SUIVI_SMJ.csv`.
