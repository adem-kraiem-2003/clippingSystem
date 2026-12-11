# Plan : le son « faah » dans les clips LHM, rare, sur les vrais chocs

## Contexte
Tu demandes le son de mème « faah » dans les contextes qui s'y prêtent.

Tes trois réponses :
- **source :** le lien Myinstants que j'avais ouvert le 29 oct. avec Playwright ;
- **contextes :** rare, sur les vrais chocs ;
- **volume :** présent mais sous la voix.

Le 29 oct., tu avais refusé ce son parce que sa licence est inconnue. Tu le demandes maintenant pour LHM : je le note, avec le risque de réclamation.

**Ce que j'ai vérifié :**
- **Fichier :** aucun « faah » n'est sur le disque.
- **Pauses :** le montage raccourcit à 0,32 s toute pause de plus de 0,77 s (`GAP_S` 0,45, `PAD` 0,16 dans `tools/build_lhm.py`). Un « faah » d'environ 1 s n'a donc jamais de place si on ne garde pas la vraie pause.
- **01f2 :** pas d'endroit possible. Après « the bottom 95 are subhuman to women » (187,86 s), James enchaîne aussitôt avec « it's very true ». La seule vraie pause (0,56 s) suit « truly what she wants. », une phrase sincère qu'un « faah » tournerait en moquerie.

## Règles du son (validées)
- **Quand :** au plus 1 par clip, et pas dans tous les clips (environ 1 clip sur 3, pour qu'il ne devienne pas une signature).
- **Sur quoi :** uniquement après une phrase réellement choquante ou folle. Jamais pour se moquer d'une personne, jamais sur une phrase sincère ou émouvante.
- **Où :** dans la **vraie pause** de la source qui suit la phrase, souvent un plan de réaction. Jamais par-dessus une parole ; si la source n'a pas de pause, pas de « faah ». Rien n'est inventé, ni silence ni parole.
- **Volume :** au moins 6 dB sous la voix locale, comme les autres sons, contrôlé par `qa_sfx_lhm.py`.
- **Avec les autres sons :** il remplace le son d'affirmation à ce moment, il ne s'y ajoute pas. Le total reste de 6 sons au plus par clip.

## Étapes
1. **Récupération** (ton accord vaut pour ces 3 fichiers, 166 Ko au total) :
   - Playwright ouvre `https://www.myinstants.com/en/search/?name=faah` et vérifie que les 3 liens existent toujours :

     | Titre | Fichier | Taille |
     |---|---|---|
     | FAH PERFECT SYNC | `fah-perfect-sync.mp3` | 39 Ko |
     | Faahhh!!! | `faahhh.mp3` | 48 Ko |
     | FAAAHHH! | `faaahhh_771BFVE.mp3` | 79 Ko |

   - Téléchargement dans un dossier neuf, `assets/sfx_web/src/myinstants/`, puis conversion en WAV 48 kHz `assets/sfx_web/fah_1.wav`, `fah_2.wav` et `fah_3.wav`. Les fichiers ne sont lus que par ffmpeg.
   - Mesures : durée, crête, nombre d'attaques, musique de fond éventuelle. Je propose le plus net et je t'envoie `review/proto/faah_3_versions.wav` (les 3 à la suite) pour que tu choisisses à l'oreille.
   - Une ligne dans `assets/sfx_web/LICENSES.md` : « Myinstants, licence inconnue, demandé par l'utilisateur le 3 nov. 2026 ; si une plateforme le signale, retirer le son du clip et refaire le rendu ».
2. **Branchement** (petites additions, la version 1 et la typographie ne bougent pas) :
   - `tools/beats_lhm.py` : nouvelle nature de moment « shock » (docstring).
   - `tools/sfx_lhm.py` :
     - `RECIPES["fah"] = ("fah_N", 120, 10000, durée gardée)` ;
     - `ROLES_V2["fah"] = (["fah"], 6, 1, 1)` ;
     - dans `plan_v2`, le son de rôle « fah » démarre à l'instant donné (après le dernier mot) au lieu d'être calé sur sa crête. Il est **sauté**, avec une ligne d'explication dans `review/sfx/<clip>.txt`, si la voix est présente pendant le son.
   - `tools/build_lhm.py` :
     - `sfx_candidates` : un moment « shock » propose `("fah", fin de phrase + 0,08 s)` à la place de « statement » ;
     - `segments()` / `keep_segments()` : pour chaque phrase « shock » (retrouvée dans les mots de la source avec `BT.resolve`), la pause qui suit est gardée sur `FAH_ROOM = 0,9 s` au lieu d'être réduite à 0,32 s.
3. **Repérage** (lecture seule) : un script liste, pour les 19 clips, les fins de phrase suivies d'au moins 0,6 s sans parole (cache des silences + niveau sonore), avec le texte. Je retiens au sens les vrais chocs, environ 4 à 6 clips, et je te montre la liste avant tout rendu.
4. **Prototype faah** : 01f2 n'ayant pas d'endroit possible, je prends le meilleur choc du repérage et je monte ce clip en version 2 comme 01f2. C'est le **prototype 2**, et il sert aussi à valider la version 2 sur un second clip. Je fais deux rendus, avec et sans « faah », et je les passe au contrôle des sons et à la notation. Les 17 autres clips attendent ta validation.
5. **Mémoire** : `clipping_campaign_lhm.md` notera « faah accepté pour LHM le 3 nov. : rare, vraie pause, sous la voix ». Les fichiers des autres campagnes ne sont pas touchés.

## Vérification
- **Contrôle des sons :** `qa_sfx_lhm.py <clip>` donne une marge d'au moins 6 dB, y compris pour le « faah ».
- **Rapport des sons :** `review/sfx/<clip>.txt` montre le « faah » posé dans la pause, ou sauté avec sa raison.
- **Notation :** `score_lhm.py <clip>` sur les deux versions. La typographie reste conforme (empreinte `bbbc970b`).
- **Planche d'images :** elle montre l'instant du « faah », sur un plan de réaction ou de pause.
- **Aperçus 720p :** avec et sans « faah », envoyés pour que tu juges à l'oreille. Rien n'est publié ni commité.
