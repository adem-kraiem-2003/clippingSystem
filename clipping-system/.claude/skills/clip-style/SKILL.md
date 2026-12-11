---
name: clip-style
description: Change le style global d'un projet de clipping (stratégie de montage et/ou profil de couleur de tous les clips ou de certains), puis revalide. Utiliser pour « tout en plus sobre », « passe tout en DRAMATIC », « profil DARK pour clip_004 ».
argument-hint: <projet> <style> [clip_001 …]
---

# /clip-style

Projet, style et clips : $ARGUMENTS

1. Traduire la demande en noms du vocabulaire :
   - stratégies : FAST_PACED, CLEAN_PODCAST, STORYTELLING, DRAMATIC, EDUCATIONAL, MEME, MINIMAL, HIGH_ENERGY ;
   - profils : DEFAULT, DRAMATIC, EDUCATIONAL, ENERGETIC, DARK, CLEAN.
   DRAMATIC et EDUCATIONAL existent dans les deux : demander si ce n'est pas clair (montage ou couleurs ?).
2. `.venv\Scripts\clipper.exe edit style <projet> [clips] --strategy <S> --profile <P>` (l'un ou l'autre).
3. La commande revalide. Une stratégie impose ses limites (presets de sous-titres, nombre de zooms, d'effets, de
   textes, transitions, musique) : corriger les ERREURS dans chaque `edit/<clip>.edit.json` en gardant l'intention
   du clip, puis `clipper edit validate`.
4. Pour changer l'identité de toute la chaîne (police, position, couleurs, zones sûres) : c'est
   `config/styles.yaml`, et cela vaut pour tous les projets. Le dire avant de le modifier.
5. Les aperçus deviennent périmés : proposer `/clip-preview`.
