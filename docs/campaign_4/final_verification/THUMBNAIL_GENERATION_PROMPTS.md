# Prompts des miniatures recommandées : campagne 4

**Date :** 8 nov. 2026. **Statut :** prompts prêts, **rien n'est généré**. La génération attend ton accord.

## Comment s'en servir

1. **Partir d'une image réelle du master.** La commande d'extraction est donnée pour chaque clip ; on ne l'a pas lancée. Exemple :
   ```bash
   ffmpeg -ss 0.8 -i finals/a14m_master.mp4 -frames:v 1 thumb_a14m_base.png
   ```
   (à lancer depuis `hyperframes-clipping/rawlaw-shorts/`)
2. **Utiliser un outil d'édition d'image**, pas une génération à partir de rien. Le visage, l'expression et les vêtements de John Morgan doivent rester ceux de l'image. Les prompts sont écrits pour un modèle qui modifie une image fournie.
3. **Option sans IA, recommandée pour la fidélité :** composer la miniature à la main (Figma, Photoshop ou une page HyperFrames de 1080 x 1920) avec la spécification « Montage manuel » de chaque clip. Le résultat est identique d'une miniature à l'autre et sans risque de visage altéré.
4. **Contraintes communes :**
   - à placer en fin de chaque prompt : « Keep the man's face, expression, hair and clothes exactly as in the source image. Do not add people. Do not change the logo. No extra text beyond the words specified. Vertical 1080x1920, important content inside the central 1080x1080 square, nothing important in the bottom 250 px. » ;
   - négatif commun : `different face, beautified face, extra fingers, extra people, fake brand logos, watermark changes, misspelled text, profanity, blurry text`.

Police conseillée pour le montage manuel : Impact (ou Anton, libre de droits), capitales, contour noir de 10 à 14 px, ombre portée noire à 35 %.

---

## 1. a14m · « MONEY »

- **Image de base :** `finals/a14m_master.mp4` à **0,8 s** (John de trois quarts, bloc vert MONEY derrière la tête).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the older man in the light blue shirt exactly as he is. Keep the green rectangular block with the word MONEY behind his head, make it slightly larger and crisper, color #2FA866 with black letters. Darken the background window light by 25% so the man stands out. Add a soft rim light on his right side. No other text.
- **Montage manuel :** image de base recadrée, MONEY en noir sur aplat `#2FA866` (hauteur 260 px, haut du bloc à y = 380), logo Raw Law en haut à gauche comme dans la vidéo.

## 2. f01 · « OUT OF BUSINESS »

- **Image de base :** `finals/f01_master.mp4` à **1,9 s** (tampon rouge déjà posé).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the man speaking exactly as he is. Enlarge the red rubber-stamp text "OUT OF BUSINESS" so it spans 80% of the width, tilted about 8 degrees, placed at chest height, with a worn ink texture. Slightly darken and desaturate the background. Remove the small subtitles. No other text.
- **Montage manuel :** tampon rouge `#E5392F`, cadre arrondi de 12 px, rotation −8°, largeur 860 px, centré à y = 1150.

## 3. f02 · « NOT A MILL » (après ton écoute)

- **Image de base :** `finals/f02_master.mp4` à **0,9 s** (image figée, « mill » au feutre barré).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the man in the lower half exactly as he is. Make the hand-written red word "mill" with its strike-through line much bigger, centered in the frame, like a marker drawing on paper. Add the words NOT A in bold condensed capitals, cyan #5FD3F3 with a black outline, just above the crossed-out word. Crop out the upper person so only the man is visible, keeping his face uncovered.
- **Montage manuel :**
  - « mill » en Ink Free rouge `#E8322A`, 300 px, avec un trait barré de 18 px ;
  - « NOT A » en capitales cyan, 150 px, au-dessus ;
  - photo de John recadrée sur la moitié basse de l'image de base.
- **À ne pas faire :** guillemets autour de « NOT A MILL ».

## 4. f03 · « ONE DIFFERENT TURN »

- **Image de base :** `finals/f03_master.mp4` à **28,5 s** (John qui sourit, ULTIMA en aplat rose).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the smiling man exactly as he is. Keep the pink block with the name ULTIMA behind his head. Add the words ONE DIFFERENT TURN in bold condensed white capitals with a black outline, on two lines, across the lower middle of the frame. Warm up the light slightly. No other text.
- **Montage manuel :** texte blanc 170 px, contour noir, sur deux lignes à y = 1100 et 1270 ; aplat `#FF5FA2` d'origine.

## 5. f04 · « BORN LUCKY? »

- **Images de base :** `finals/f04_master.mp4` à **5,0 s** (paresseux animé) et **17,5 s** (lion couronné) ; visage de John à **25,0 s** pour le médaillon.
- **Prompt :**
  > Create a vertical YouTube Shorts thumbnail from the provided images. Place the cartoon sloth on the left and the cartoon lion with a crown on the right, both on a flat cream background #EFE8DA, the same size, facing each other. Add a small circular cut-out of the real man's face from the third image at the bottom right, unchanged. Write BORN LUCKY? in bold condensed capitals, green #2FA866 with a black outline, across the top third. Do not redraw the animals, use them as provided.
- **Montage manuel :** fond `#EFE8DA` ; paresseux et lion à 520 px de haut chacun ; médaillon de 300 px ; texte 190 px.
- **Licence :** les émojis Noto (CC BY 4.0) sont crédités dans la description.

## 6. f06 · « NOT LUCK »

- **Images de base :** `finals/f06_master.mp4` à **9,0 s** (terrain dessiné, trajet du ballon) et à **0,5 s** (visage de John).
- **Prompt :**
  > Create a vertical YouTube Shorts thumbnail from the provided images. Use the dark basketball court drawing with the dotted ball path as the background, enlarged so the dotted line runs diagonally across the frame. Place the real man from the second image on the right side, cut out cleanly, unchanged. Write NOT LUCK in huge bold condensed capitals, orange #FF7A1A with a black outline, upper left. No team logos, no real players.
- **Montage manuel :** terrain sur toute l'image ; John détouré à 1 000 px de haut à droite ; texte 230 px en haut à gauche.

## 7. f07 · « DON'T HATE THE PLAYER »

- **Images de base :** `finals/f07_master.mp4` à **1,6 s** (affiche rouge) et à **5,0 s** (visage de John).
- **Prompt :**
  > Edit the first image, a red poster with black text, into a YouTube Shorts thumbnail. Keep the words DON'T HATE THE PLAYER large and black on red #E5392F, tighten the line spacing so they fill the central square. Add a cut-out of the real man from the second image at the bottom right, shoulders up, unchanged, with a thin cream outline. No other text.
- **Montage manuel :** fond `#E5392F`, texte noir 210 px sur trois lignes, John détouré à 700 px de haut en bas à droite.

## 8. f08 · « KEEP CIRCLING » (après l'écoute du montant)

- **Image de base :** `finals/f08_master.mp4` à **1,5 s** (image figée, cercle rouge au feutre).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the man and the hand-drawn red circle around his face exactly as they are, make the circle line slightly thicker. Add the words KEEP CIRCLING in bold condensed capitals, cyan #5FD3F3 with a black outline, below his chin. Darken the background by 20%. No numbers, no other text.
- **Montage manuel :** cercle au feutre `#E8322A` de 16 px ; texte 180 px à y = 1150.

## 9. f09 · « WHICH JAR? »

- **Images de base :** `finals/f09_master.mp4` à **24,0 s** (bocal plein), **27,5 s** (bocal noir bloqué) et **1,2 s** (visage de John).
- **Prompt :**
  > Create a vertical YouTube Shorts thumbnail from the provided images. On a cream background #EFE8DA, place the jar full of colorful candies on the left and the black blocked jar on the right, same size, side by side. Place the real man from the third image at the bottom center, shoulders up, unchanged. Write WHICH JAR? in bold condensed capitals, gold #F6B90F with a black outline, at the top. No brand names.
- **Montage manuel :** bocaux à 560 px de haut ; John détouré à 650 px ; texte 200 px.

## 10. f10 · « BE THE ONLY ANT »

- **Image de base :** `finals/f10_master.mp4` à **1,2 s** (fourmis animées sur le cube) ; visage de John à **4,0 s**.
- **Prompt :**
  > Edit the first image into a YouTube Shorts thumbnail. Keep the cartoon sugar cube with two ants on top, enlarged to fill the center. Add a small circular cut-out of the real man from the second image at the bottom right, unchanged. Write BE THE ONLY ANT in bold condensed capitals, pink #FF5FA2 with a black outline, on two lines above the cube. Cream background #EFE8DA. No other text.
- **Montage manuel :** cube à 700 px ; texte 170 px ; médaillon de 300 px.
- **Licence :** fourmis Noto, CC BY 4.0, créditées en description.

## 11. f11 · « HIRE THEM AGAIN? »

- **Images de base :** `finals/f11_master.mp4` à **30,0 s** (presse-papiers avec coches et croix) et **1,9 s** (John).
- **Prompt :**
  > Create a vertical YouTube Shorts thumbnail from the provided images. Put the clipboard with the list of green check marks and red crosses on the left half, slightly tilted. Put the real man from the second image on the right half, cut out, unchanged, looking toward the clipboard. Write HIRE THEM AGAIN? in bold condensed capitals, violet #A58BFF with a black outline, across the top. Dark striped background like the source.
- **Montage manuel :** presse-papiers à 800 px, rotation −4° ; John à 1 000 px ; texte 170 px.

## 12. f12 · « NOT SMART? »

- **Image de base :** `finals/f12_master.mp4` à **1,0 s** (SMART en lettres découpées derrière la tête).
- **Prompt :**
  > Edit this real video frame into a YouTube Shorts thumbnail. Keep the man exactly as he is and keep the ransom-note style letters SMART behind his head. Add the word NOT in the same cut-out paper letter style, red #E5392F, just before SMART, and a question mark after it. Darken the background slightly. Remove the small subtitles. No other text.
- **Montage manuel :** lettres découpées comme dans le clip ; NOT en papier rouge, 200 px ; point d'interrogation en papier noir.
- **À ne jamais utiliser :** l'image de 13,1 s, qui contient le tampon avec un gros mot.

## 13. f13 · « RISK = LUCK? »

- **Images de base :** `finals/f13_master.mp4` à **3,6 s** (balance, RISK rouge et LUCK doré) et **8,0 s** (John).
- **Prompt :**
  > Create a vertical YouTube Shorts thumbnail from the provided images. Use the drawing of the balance scale with a red weight labeled risk and a gold weight labeled luck as the main subject, centered and enlarged, on a dark striped background. Place the real man from the second image at the right edge, cut out, unchanged. Write RISK = LUCK? in bold condensed capitals, orange #FF7A1A with a black outline, at the top. No other text.
- **Montage manuel :** balance à 900 px de large ; John à 900 px de haut à droite ; texte 200 px.

## 14. f15 · « MONEY VS FAMILY »

- **Images de base :** `finals/f15_master.mp4` à **1,2 s** (John, I HUNT MONEY) et **21,0 s** (personnage et cœurs de la famille).
- **Prompt :**
  > Edit the first image, a real video frame, into a YouTube Shorts thumbnail. Keep the man exactly as he is. Replace the subtitle with MONEY VS FAMILY in bold condensed capitals, lime #C6F432 with a black outline, on two lines in the middle. Add the small cartoon of a figure with three hearts from the second image at the bottom left, unchanged. No other text.
- **Montage manuel :** texte 190 px ; dessin des cœurs à 380 px de large.
- **Licence :** cœurs Noto, CC BY 4.0, crédités en description.

## 15. f16 · « FOOL'S GOLD? »

- **Images de base :** `finals/f16_master.mp4` à **1,2 s** (GOLD chromé doré derrière la tête) et **35,0 s** (lingot en bois peint).
- **Prompt :**
  > Edit the first image, a real video frame, into a YouTube Shorts thumbnail. Keep the man and the gold chrome word GOLD behind his head exactly as they are. Add the drawing of the wooden ingot painted yellow from the second image at the bottom left, enlarged. Write FOOL'S GOLD? in bold condensed capitals, gold #F6B90F with a black outline, across the lower middle. No other text.
- **Montage manuel :** lingot à 450 px de large ; texte 190 px à y = 1180.
