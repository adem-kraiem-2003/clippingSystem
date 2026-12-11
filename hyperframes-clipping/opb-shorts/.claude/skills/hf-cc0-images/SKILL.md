---
name: hf-cc0-images
description: Find and add free images (CC0 / public domain) to a Short with the Playwright MCP and the Wikimedia Commons API, with per-file consent before any download. Use when the user asks for photos instead of text cards (dauphin, voiture F1, piña colada...). Logos and brands are not free.
---

# Images libres pour les Shorts

## Mise à jour du 29 oct. (décisions de l'utilisateur)
- **Logos** : autorisés pour une marque **citée** par Juvon (ex. YouTube dans 002 et 003), affichés au moment où il la nomme (`pro.logo`). Source : Wikimedia Commons (domaine public pour le droit d'auteur, marque déposée). Accord par fichier, comme les images. Fichiers dans `assets/logos/`.
- **Sons** : licence Pixabay acceptée (gratuit en commercial, sans attribution, pas du domaine public). Recherche avec le MCP Playwright sur `pixabay.com/sound-effects/search/<mot>/` (le lien mp3 est dans la page de chaque son : `cdn.pixabay.com/download/audio/...mp3`). Téléchargement avec `curl -A <navigateur> -e https://pixabay.com/` dans `assets/sfx_web/src/`, conversion en WAV 48 kHz dans `assets/sfx_web/`, licence notée dans `assets/sfx_web/LICENSES.md`. `S.sfx_tags` lit d'abord `assets/sfx_web/`.
- **Sons de mèmes** (« faah » de Myinstants, licence inconnue) : refusés par l'utilisateur ; ne pas les proposer à nouveau sans fichier fourni par lui.

## Règles (de l'utilisateur)
- **Domaine public ou CC0 uniquement** (pas de CC BY). Logos et marques (NBA, Red Bull, Ferrari...) **ne sont pas libres** : seulement si l'utilisateur fournit lui-même le fichier. Préférer les photos sans logo visible.
- **Aucun téléchargement sans accord explicite pour chaque fichier** : donner nom du fichier, source, auteur, taille d'origine (et taille réduite estimée) puis attendre le « oui ». Chercher et regarder les résultats ne demande pas d'accord.
- Local uniquement ; ne pas affirmer qu'un montage est « libre de droits ».
- D'abord regarder la bibliothèque locale `D:\clipping-system\assets\broll\library.yaml` (dauphin, singe, pain perdu, pyrite, match NBA y sont déjà, avec licence) : rien à télécharger si l'image existe.

## Recherche (Playwright MCP, `mcp__playwright__browser_evaluate` sur une page commons.wikimedia.org)
```js
const q = 'Formula One car incategory:CC-Zero';   // ou incategory:Public_domain
const r = await (await fetch('https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrlimit=12&prop=imageinfo&iiprop=size|extmetadata&iiextmetadatafilter=LicenseShortName|Artist&format=json&origin=*&gsrsearch=' + encodeURIComponent(q))).json();
```
Vérifier `LicenseShortName` (CC0 / Public domain) et l'auteur. Pour **voir** les candidats : ouvrir `https://commons.wikimedia.org/w/index.php?search=<requête>&title=Special:MediaSearch&type=image` et prendre une capture (`browser_take_screenshot`, fichier dans `refs/` ; le MCP écrit dans le dossier de travail de la session). Les vignettes injectées par script sont bloquées : utiliser la vraie page de recherche.

## Téléchargement (après accord)
```bash
cd /d/hyperframes-clipping/juvon-shorts/assets/img
curl -sSL -A "clip-edit-research/1.0 (personal project)" -o nom.jpg \
  "https://commons.wikimedia.org/wiki/Special:FilePath/<titre-encodé>?width=1280"
```
Version réduite à 1280 px (≈ 0,1–0,4 Mo). Contrôler le fichier (taille, `cv2.imread`, planche) avant de l'utiliser.

## Intégration
- Copier l'image dans `clips/<clip>/assets/img/` depuis `build()` (`write_bytes`), carte `.photo` (cadre doré, `pop`) posée à droite, sous le titre, sans cacher le visage ; badge texte éventuel par-dessus.
- Ne pas modifier `D:\clipping-system\assets\broll\library.yaml` sans l'accord de l'utilisateur (une autre session édite ce dépôt) ; proposer d'y enregistrer licence, auteur et source.
- Images déjà téléchargées : F1 Zandvoort (001), piña colada, plongeon, plage de Porto Rico (002).
