# Miniature opb_02

## La séance (concept)
- **Titre YouTube** : What DJ Drama heard in a Philly arcade at 13 came true @masterclass Other People's Business
- **Scène** : image réelle du fichier officiel opb_02 à 107.6 s (`frame_source.png`), personne détourée
  (`person_cutout.png`), visage intact, contour blanc façon autocollant, ombre portée.
- **Texte** : « HE CALLED IT » ; mot clé « CALLED » en #183CBE, le reste en blanc, contour noir épais. 3 mots au plus, aucun mot du titre
  (vérifié avec `title.py`, skill yt-package).
- **Couleurs** (paire complémentaire) : fond #F67A18, mot clé #183CBE ; motif de fond : radial light rays.
- **Mise en page 1080×1920** : signe de la page en haut à gauche ; titre dans le haut-milieu (290-700 px) ; tête à 760 px, buste
  jusqu'en bas. Tout l'essentiel entre 285 et 1250 px (grille 3:4 d'Instagram, recherche TikTok).
- **Fichier prêt** : `opb_02.png`.

## Modifier avec moi (le plus sûr)
Exemple : « miniature 02 : texte "XXX YYY", YYY en jaune, fond bleu, image à 12,5 s ». Je change la ligne `'02'` de `THUMBS`
dans `tools/thumbs_opb.py` et je relance `python tools/thumbs_opb.py 02` (15 s).

## Modifier avec un générateur d'images, en deux étapes
Générer « une miniature avec son visage » invente un visage qui lui ressemble : on fait d'abord le fond et le texte sans personne,
puis on pose le vrai détourage. Recommandés : Ideogram 3 (texte le plus fiable) pour l'étape 1, Gemini « Nano Banana » ou
ChatGPT Images pour l'étape 2.

**Étape 1 : fond et titre, sans personne** (aucune image jointe)
```
Vertical 9:16 social video cover, 1080x1920 pixels, no people, no faces.
Background: bold saturated solid color #F67A18 with a soft lighter radial glow in the middle, and a few large, semi-transparent
radial light rays in #183CBE near the edges, flat graphic style, clean and high contrast.
Headline text, centered horizontally, placed between 15% and 37% of the image height, exactly: "HE CALLED IT"
written on 1 line(s) as: HE CALLED IT.
Font: extra-heavy sans-serif capitals like Arial Black, white letters with a thick black outline and a soft drop shadow;
the word(s) "CALLED" in #183CBE instead of white.
Leave the lower 60% of the image empty except for the background color (a person will be added later).
No other text, no logos, no watermark, no brand names.
```

**Étape 2 : poser la vraie personne** (joindre l'image de l'étape 1 et `frame_source.png`)
```
Place the second image onto the first one as a rounded photo card (white border, slight -3 degree tilt), in the lower 60% of the image; do not cut the person out.
Use the second image as a photographic cutout only: keep the face, expression, beard, cap, clothes and skin tone exactly
identical, pixel for pixel. Do not redraw, retouch, beautify, age, slim or replace the person; this is a real podcast guest.
Place the person centered, top of the head at about 40% of the image height, shoulders and chest going off the bottom edge,
same size as in the original photo. Add a thick clean white sticker outline around the person and a soft dark drop shadow.
Keep the first image exactly as it is: same background, same headline, same colors, nothing moved or rewritten.
Do not add any text, logo, watermark, or extra people. Output 1080x1920.
```

Après génération : vérifier le visage contre `frame_source.png` (les générateurs dérivent parfois), puis remettre le signe de la page
(ou me demander de l'ajouter). Jamais le logo MasterClass, jamais de visage modifié (règles de la campagne).
