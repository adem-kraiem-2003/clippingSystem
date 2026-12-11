# Prompts : image de profil et bannière (Social Media Justice)

Écrits le 10 nov. 2026 d'après l'image de la campagne que tu as collée (la carte Whop « $20,000+ Social Media Justice Clipping Campaign »). Colle le prompt dans ton outil d'image (Flow, Gemini, etc.) avec cette image en pièce jointe comme référence de style.

## À lire avant

- Le brief exclut le contenu « AI-generated », avec **exclusion définitive de toutes les campagnes Reach** au premier manquement. Une photo de profil ou une bannière ne sont peut-être pas visées, mais ce n'est pas écrit : c'est la question 8 de `PACKAGING_CHAINE.md`. Pose-la sur le Discord avant d'utiliser une image faite par IA.
- La voie **sans IA** existe : avatar = simple recadrage de l'image officielle, bannière = texte posé en code sur le même fond. Dis « sans IA » et je les fabrique (pour un avatar net, il me faut l'original `thumb-mw5bl1pq-8bgh0u.jpg`, 486 Ko, dont je t'ai demandé le téléchargement).
- Dans tous les prompts : **aucun logo** (ni celui du cabinet, ni celui de Reach), **aucune personne générée**, texte exact. Le visage d'AJ ne doit jamais être généré par l'outil : seul le prompt A2 le touche, en recadrage seulement.
- Les outils d'image déforment souvent les lettres : vérifie l'orthographe de chaque mot avant d'utiliser le résultat.

## Tailles

| | Image de profil | Bannière |
|---|---|---|
| YouTube | 800×800 recommandé (98×98 minimum), affichée en rond | 2560×1440 recommandé, 2048×1152 minimum, 16:9, 6 Mo au plus ; texte et logos dans la zone sûre centrale de **1235×338** ; sans bordure ni ombre |
| Instagram | 1:1, affichée en rond (320×320 environ) | aucune |
| TikTok | 1:1, affichée en rond (200×200 au moins) | aucune |

Le même fichier carré sert aux trois plateformes.

## Style de la campagne (lu sur l'image)

Fond en dégradé gris clair vers blanc, quelques formes géométriques bleu ciel très pâles, lettres noires ultra-grasses, accent bleu vif (environ `#1E8BFF`).

## A. Image de profil

### A1. Monogramme, sans personne (le plus sûr si tu utilises l'IA)
```
Create a square 1:1 profile picture, 1024 x 1024 px.

Style: match the attached campaign banner. Soft gradient background from light gray (#C9D1D8) at the top-left to almost white (#F4F7FA) at the bottom-right, with two or three large, very pale sky-blue geometric shapes behind the lettering (angled panels, low contrast). Heavy, ultra-bold geometric sans-serif lettering. Vivid blue accent (#1E8BFF).

Content: the three letters "SMJ" only, centered and very large. "S" and "M" in near-black (#111418) with a subtle dark-gray gradient, "J" in vivid blue (#1E8BFF). Leave at least 18% empty space on every side so a circular crop keeps all three letters.

Flat, clean, crisp edges, high contrast, readable at 64 px. Spell the letters exactly: S, M, J.

Do not add any other text, any logo or symbol, any person or face, any phone, border, shadow, noise or watermark.
```

### A2. Photo officielle d'AJ, recadrage seulement (à n'utiliser que si Reach accepte l'IA)
Joindre l'image officielle (pas la carte Whop avec ses boutons, si tu peux).
```
Edit the attached image. It is the official campaign artwork. Produce a square 1:1 profile picture, 1024 x 1024 px, cropped tightly on the head and shoulders of the man on the right.

Keep the man exactly as he is: same face, same expression, same hair, same skin, same black t-shirt and necklaces. Do not regenerate, beautify, slim, smooth or reshape anything. Only crop, straighten slightly and make the image a little sharper.

Remove every text, logo, button and interface element, and replace the faded background behind him with a plain soft gray-blue (#DCE6EE). Head centered in the upper half, with enough margin around the head that a circular crop keeps the whole face and hair.

No text, no logo, no border, no watermark, no added objects.
```
Contrôle : compare avec l'original. Si le visage a changé, même un peu, jette le résultat : un simple recadrage fait sans IA vaut mieux.

## B. Bannière YouTube

### B1. Typographique, sans personne
```
Create a YouTube channel banner, 16:9, 2560 x 1440 px.

Style: match the attached campaign banner. Soft gradient background from light gray (#C9D1D8) on the left to almost white (#F4F7FA) on the right, with a few large, very pale sky-blue geometric shapes (angled panels). On the far left and far right edges only, add faint, low-contrast outlines of a smartphone and a few small notification-dot circles in pale blue. Heavy, ultra-bold geometric sans-serif lettering. Vivid blue accent (#1E8BFF).

All text must stay inside a central area of 1235 x 338 px, centered in the image. Inside it, left-aligned, three lines:
1. "SOCIAL MEDIA": very large, ultra-bold, near-black (#111418).
2. "JUSTICE" in near-black followed on the same line by "CLIPS" in vivid blue (#1E8BFF), same size, ultra-bold.
3. "Social media addiction and the lawsuits against Big Tech": small, regular weight, dark gray (#4A5560).

Spell every word exactly as written above. Do not add any other text, any logo of any kind (no law-firm logo, no Reach logo, no social network logo), any person or face, border, shadow, frame or watermark.
```
Contrôle : la zone sûre de 1235×338 contient tout le texte ; aucune lettre déformée ; aucun logo ajouté par l'outil. Si l'orthographe est fausse, demande à l'outil de faire le fond **sans texte**, puis ajoute le texte dans un éditeur.

## C. Avant de les utiliser

- [ ] Aucun logo, aucun texte en trop, orthographe exacte.
- [ ] Le visage d'AJ est inchangé (A2), ou il n'y a pas de visage (A1, B1).
- [ ] Dans un cercle, tout reste visible (profil).
- [ ] Tout le texte tient dans 1235×338 (bannière), sans bordure ni ombre.
- [ ] La question 8 est posée, ou l'image est faite sans IA.
