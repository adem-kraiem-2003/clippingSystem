# Fiche de style : Ref 3 (reel « Everything will just work out », démonstration d'un projet After Effects)

Source : [instagram.com/reel/DbL2b25tVqV](https://www.instagram.com/reel/DbL2b25tVqV/), 23,7 s, donné par l'utilisateur le 8 nov. 2026.
**Lecture indirecte :** la vidéo n'est pas dans la collection ; cette fiche vient de l'analyse scène par scène de vidIQ (10 crédits), pas d'un visionnage image par image. À confirmer si l'utilisateur fournit le fichier. Catalogue : R35.

## Ce qui se passe

| Temps | Mots | Ce qu'on voit |
|---|---|---|
| 0-2 | « everything will just work out » | monde blanc puis noir et blanc : homme en costume sur un sommet low-poly en 2,5D, cône de lumière, particules ; « everything » fin et lisible, « will just » penché de −15°, « work out » en capitales condensées rouge néon avec lueur et aberration chromatique **derrière la tête** ; impact grave et souffle |
| 3-7 | « you might be a little lost… » | personne à son bureau, fond or ; poussées de 10 à 15 % sur les temps accentués ; sous-titres blancs en bas, et trois mots d'emphase de forme différente : « lost » en serif italique, « WHAT'S HAPPENING » en capitales espacées, « headed » étiré |
| 8-9 | « but if you keep getting up » | collage de papier découpé : montagne aux bords déchirés, pointillés d'itinéraire ; « getting up » en gras qui rebondit depuis le bas |
| 10-12 | « working hard on your craft » | vue de dessus sur fond bleu cobalt : personne découpée à son bureau, polaroids, cibles qui pulsent ; mélange sans-serif et script ; « ON YOUR CRAFT » en capitales géantes bleues |
| 13-14 | « you obsess with making it perfect » | retour sur la personne, poussée sur « perfect » en **serif italique de luxe, espacé** |
| 15-17 | « on the days where it's easy… and it's hard » | prairie vue de dessus, vert pâle, bokeh, cœur en pointillés ; puis portrait rouge sombre, « IT'S HARD » en capitales **abîmées, rouges, avec secousse et aberration** ; basse sourde |
| 18-23 | « …taking steps in the right direction » | personne, sous-titres à trois niveaux (capitales espacées, serif italique, sans-serif italique), poussée finale et vignette |

## Les règles du style
1. **La forme du mot suit son sens** : « perfect » fin et espacé, « hard » rouge, abîmé, tremblant. C'est la leçon retenue (tailles `brut`, `espace`, `gros`).
2. **La couleur suit l'émotion** (vert pâle pour la facilité, rouge sombre pour la difficulté).
3. **Des décors graphiques bâtis pour le propos** (sommet, collage de montagne, bureau vu de dessus) plutôt que des vidéos de banque d'images.
4. **Zoom de 10 à 15 % sur les syllabes accentuées**, pas à intervalle fixe.
5. **Un petit son par apparition** (déclic, papier qui glisse, coup sourd) et courbes d'animation qui varient (amorti lent, rebond sec).
6. Un changement visible toutes les 0,6 à 1,1 s.

## Déjà chez nous, à construire
| Élément | État |
|---|---|
| Forme du mot selon son sens | **en service** : `gros`, `brut`, `espace` (`variete_rl.py`) |
| Mot de fond derrière la tête | en service (mot géant) |
| Sons par événement | en service (`montage_rl.plan_sounds`) |
| Collage de papier découpé, bord déchiré | existe en esprit (style `decoupe`) ; le papier déchiré n'est pas fait |
| Décors vus de dessus avec personne découpée | à construire (coût L) |
| Cône de lumière, particules, aberration chromatique sur un mot | à construire, avec parcimonie (S à M) |
