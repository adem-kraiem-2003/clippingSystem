# frame.md — identité visuelle des Shorts Juvon

Source : `config/styles.yaml` du pipeline clipper (teintes et lexique de tons), référence jj15 (cadre à barres noires).

## Cadre
- Toile 1080×1920. Barres noires `#000000` ; image carrée au centre, de y = 410 à y = 1500 (hauteur 1090).
- Zone sûre : action 90 %, titre 80 % ; l'interface des Shorts recouvre le bas (au-delà de y = 1500).
- Texte fixe du haut : centré à y = 374, dans la barre noire, 34 caractères au plus, casse normale.
- Sous-titres : un mot à la fois, centré à y ≈ 1104, apparaît quand il est dit.

## Palette (par rôle)
| Rôle | Hex | Usage |
|---|---|---|
| Fond | `#000000` | barres noires |
| Texte | `#FFFFFF` | titres, sous-titres, étiquettes |
| Gain | `#2BFF6B` | argent, réussite (lexique « green » du pipeline) |
| Perte | `#FF3B3B` | échec, danger (lexique « red »), le rouge l'emporte |
| Marqueur | `#FFE14D` | annotations dessinées (Doodle Boil) |
| Papier | `#F3ECD9` | Paper Cut |
| Verre | `rgba(18,20,24,0.55)` + bord `rgba(255,255,255,0.18)` | cartes translucides |

## Typographie (3 rôles, polices Windows déjà présentes)
- **Affichage** : Arial Black (`ariblk.ttf`), capitales, contour noir 10 px, ombre dure — sous-titres et titres.
- **Interface** : Segoe UI Bold (`segoeuib.ttf`) — étiquettes, kickers, textes de cartes.
- **Caractère** : Georgia Bold et Bold Italic (`georgiab.ttf`, `georgiaz.ttf`) — couverture et titre doré ; Segoe Print Bold (`segoeprb.ttf`) pour la main levée.

## Mouvement
Courbes : sortie `cubic-bezier(0.23, 1, 0.32, 1)`, entrée-sortie `cubic-bezier(0.77, 0, 0.175, 1)`, ressort `cubic-bezier(0.34, 1.56, 0.64, 1)`.
Premier mouvement visible moins de 0,2 s après le début du beat. Sortie en fondu de 0,32 s.

## Interdits
- Pas de panneau sombre en demi-bande qui réduit le présentateur.
- Jamais deux graphismes en même temps ; jamais un graphisme sur le visage.
- Aucun texte qui ne soit pas prononcé au même instant (sauf kicker et masthead décoratifs).
- Pas de logo, de nom de magazine ni de marque réels.
