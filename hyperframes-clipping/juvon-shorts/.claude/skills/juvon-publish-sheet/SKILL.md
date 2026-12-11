---
name: juvon-publish-sheet
description: Write the publication sheet for the Juvon clips (campaign Clingman Clips) — Juvon accounts, mandatory bio, and a title + description/caption per clip for YouTube Shorts, TikTok and Instagram Reels. Use when the user asks for titres, descriptions, légendes or posting copy for the Juvon Shorts.
---

# Fiche de publication Juvon

Source des règles : `C:\Users\Gigabyte\Downloads\Juvon Clips Requirements.docx` (lire le texte avec `zipfile` + `word/document.xml`, sortie `PYTHONIOENCODING=utf-8`). Fiche existante : `D:\hyperframes-clipping\juvon-shorts\PUBLISH.md`.

## Faits de la campagne
- Comptes de Juvon : YouTube `@CantFindJuvon` (https://www.youtube.com/@CantFindJuvon), Instagram `@dwnengine`, TikTok `@dwnengine`.
- Paiement 3 $ / 1 000 vues, min 4,5 $, max 150 $ par post ; plateformes : TikTok, YouTube Shorts, Instagram Reels. Page dédiée à Juvon obligatoire, approbation sur https://whop.com/clingman-clips.
- Bio de la page : IG et TikTok `Follow @dwnengine for more` ; YouTube `Follow @cantfindjuvon for more` + le lien de la chaîne dans chaque description.
- Chaque légende / description tague le compte principal de la plateforme ; Juvon à l'écran 75 % ; 10 s minimum ; pas d'image négative, pas de voix off IA ; posts en ligne 30 jours ; conformité FTC (mention `#ad` : décision de l'utilisateur, ne pas l'ajouter d'office).
- Le nom de la page de l'utilisateur n'est pas fixé (idées du document : `juvon.reels`, `cantfindjuvonclips`, `juvon_clips`) : ne pas l'inventer.

## Gabarit par clip
- **YouTube — titre** (< 100 caractères, finir par `#Shorts`), **description** : 1–2 phrases fidèles au contenu parlé + `@cantfindjuvon` + `Follow @cantfindjuvon for more` + `https://www.youtube.com/@CantFindJuvon` + 3 hashtags.
- **TikTok — légende** : 1 phrase avec `@dwnengine` (formules du document : « How @dwnengine makes his money », « didn't know @dwnengine was this locked in 😭 »), 2–3 hashtags.
- **Instagram — légende** : même idée, ton plus décontracté, `@dwnengine`, 2–3 hashtags.
- Écrire à partir de `clip_00X_words.json` (ce qui est dit), sans gros mots ni promesse exagérée ; indiquer le fichier final 1080p et rappeler qu'on n'a pas écouté le clip.
- Variantes d'un même clip (003 / 003b) : une seule par plateforme.
- Clips Cancún (`cancun_001` à `cancun_004`, style sobre) : section dédiée de `PUBLISH.md`, avec le rappel de ce qui a été fait pour la règle « pas d'image négative » et la part de présence de Juvon à l'écran.
- Avant de rédiger : vérifier la liste de contrôle du skill `hf-short-edit` (image négative, Juvon qui parle, 75 %, 10 s).
