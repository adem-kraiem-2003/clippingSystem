# Prompts pour l'image de la page

Les deux photos de ce dossier sont de vraies images de l'épisode, recadrées (le guide de chauffe veut une vraie photo, pas une image de stock ni un mème).
Les prompts ci-dessous servent à les retoucher dans un outil d'image qui accepte une photo en entrée (Flow, Gemini, etc.). Colle la photo, puis le prompt entier.

## Prompt 1 : photo de profil nette et propre (pour retoucher `profil_B_visage.jpg`)

```
Edit this photo. Keep the woman exactly as she is: same face, same expression, same hair, same earrings, same necklace, same floral top. Do not change her identity, age, skin tone, face shape or smile. Do not beautify, slim or retouch her face or body.

Only improve the technical quality: make the image sharper and cleaner, reduce compression noise and blur, correct the exposure slightly so her face is evenly and softly lit, and keep natural skin texture with no smoothing filter.

Keep the original warm peach curtain background and the green leaves, slightly softer and out of focus so the face stands out. Square 1:1 format, head and shoulders centered, face in the upper half, comfortable margin around the head so a circular crop keeps the whole face. No text, no logo, no border, no watermark, no added objects.
```

## Prompt 2 : version avec un fond rose du logo (pour retoucher `profil_A_plan_large.jpg`)

```
Edit this photo. Keep the woman exactly as she is: same face, same expression, same hair, same earrings, same necklace, same floral top. Do not change her identity or features, and do not retouch her face or body.

Replace only the background with a flat soft pink (hex #F2508B, slightly lighter near the edges, subtle gradient), with a clean natural edge around her hair. Keep realistic lighting on her so she looks photographed in front of the pink backdrop. Square 1:1 format, head and shoulders centered, margin around the head for a circular crop. No text, no logo, no border, no watermark.
```

## Prompt 3 : image de couverture de clip (verticale, optionnelle)

À utiliser avec une image fixe du clip (par exemple celle de `pret/01_copy-and-paste.mp4`).

```
Edit this vertical 9:16 frame from a podcast clip into a clean cover image. Keep the person exactly as she is, with no change to her face or expression. Make the image sharper and the lighting slightly brighter and warmer. Keep the background. Leave the upper third and the bottom quarter free of any detail so a title and the app interface can sit there. No added text, no logo, no watermark.
```

## À savoir
- **Sans retouche :** `profil_B_visage.jpg` suffit. Les prompts ne sont qu'une option.
- **Contrôle :** vérifie que le visage n'a pas changé. Si l'outil la transforme, garde la photo d'origine.
- **Taille :** les deux photos font 1080 × 1080, plus que ce qu'Instagram et TikTok demandent.
