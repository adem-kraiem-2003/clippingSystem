# Sons SFX 2026 (Openverse / Freesound, CC0 1.0)

Téléchargés le 13 nov. 2026 avec l'accord de l'utilisateur (« Oui, les 14 »), pour la passe son du clip 9 de la campagne Social Media Justice.
Source : fiches Openverse (https://openverse.org/audio/<id>) → aperçus MP3 haute qualité de Freesound (`cdn.freesound.org/previews/…-hq.mp3`), conservés dans `src/openverse/` (tailles vérifiées : identiques à celles de l'API). Les WAV 48 kHz de ce dossier en sont la conversion directe (`ffmpeg -ar 48000 -c:a pcm_s16le`), sans autre traitement.

Licence : CC0 1.0 (domaine public), confirmée sur la fiche Openverse de « sub __ » et indiquée par l'API pour les 14 fichiers. Aucune attribution requise ; les auteurs sont cités ici pour la traçabilité. Aucun de ces sons n'a été écouté par Claude.

| Fichier | Titre et auteur | Fiche Freesound | Id Openverse | Durée | Pic / moyenne (dBFS) |
|---|---|---|---|---|---|
| sub_a_201526 | « sub __ », waveplaySFX | https://freesound.org/people/waveplaySFX/sounds/201526 | 1c46b279-3f91-4841-a82c-861efb9889d8 | 1,00 s | −4,6 / −7,6 |
| sub_b_63138 | « SUB A# 2 secs.wav », uzerx | https://freesound.org/people/uzerx/sounds/63138 | 244b0713-eed9-4dc1-8b05-cc3df10da93c | 1,99 s | −0,3 / −3,8 |
| bass_drop_212768 | « Bass Drop », qubodup | https://freesound.org/people/qubodup/sounds/212768 | af807b88-5d74-48e6-9a8d-cb579aac9ecd | 4,80 s | −0,4 / −6,6 |
| stamp_office_514486 | « Office stamp », whammy | https://freesound.org/people/whammy/sounds/514486 | e247be1f-62da-494c-a141-df6426000093 | 4,51 s | 0,0 / −28,8 |
| stamp_selfink_683155 | « Self inking stamp », sellos-empresa | https://freesound.org/people/sellos-empresa/sounds/683155 | 7fa34e6e-ca74-44dc-913e-fcef4f23b786 | 4,76 s | −2,0 / −33,1 |
| stamp_short_362624 | « Stamp », kermite607 | https://freesound.org/people/kermite607/sounds/362624 | bb6f404c-d98b-4181-836e-cc216c845c53 | 0,58 s | −0,6 / −26,5 |
| hole_puncher_460352 | « OfficeHolePuncher.wav », Tycoh | https://freesound.org/people/Tycoh/sounds/460352 | 27e4d1ce-2529-4e99-9569-fa324e50a026 | 0,60 s | 0,0 / −12,2 |
| paper_slide_a_352914 | « Paper slide », Kingofgamers_cz | https://freesound.org/people/Kingofgamers_cz/sounds/352914 | 7092906e-188e-4593-88b8-882b7e1fd4a1 | 1,18 s | −12,6 / −46,6 |
| paper_slide_b_154403 | « paper slide.wav », semccab | https://freesound.org/people/semccab/sounds/154403 | 05745fd2-cbfe-4677-a67c-348712d7adc7 | 1,39 s | −34,5 / −47,1 |
| phone_vibration_515295 | « Phone vibration », Breviceps | https://freesound.org/people/Breviceps/sounds/515295 | b9eb1705-3921-4989-b5b0-0521c10dac02 | 1,06 s | −11,5 / −22,4 |
| ping_supershort_495650 | « Supershort Ping, Or Short Notification.wav », MATRIXXX_ | https://freesound.org/people/MATRIXXX_/sounds/495650 | 46a73cd1-2957-4145-8285-0d506623fd58 | 0,17 s | 0,0 / −17,3 |
| phone_ping_638851 | « Phone Ping.wav », TimmyManfg | https://freesound.org/people/TimmyManfg/sounds/638851 | b6565767-cd66-437d-832c-c87dc1dad6fc | 4,57 s | −29,5 / −51,7 |
| shutter_click_271010 | « Camera Shutter Click », Kodack | https://freesound.org/people/Kodack/sounds/271010 | 3b3d0256-4d25-442b-9d84-dc0bb191ede0 | 1,56 s | −1,2 / −27,0 |
| shutter_fast_391518 | « Camera shutter fast », ToxicFilmzSRsounds | https://freesound.org/people/ToxicFilmzSRsounds/sounds/391518 | b924dd19-a822-49f6-ac93-685655ac9ea1 | 0,88 s | −0,5 / −21,3 |

À savoir avant de les utiliser : les deux « paper slide » et « Phone Ping » sont très faibles (pic de −12 à −35 dBFS) et les trois tampons longs (4,5 s) contiennent surtout du silence après le choc : il faudra les couper et les niveler (le pipeline les recale via `_levels.json`). Les sons « sub » sont probablement synthétisés (pas de l'IA). Rappel de la règle 15 de Reach : aucun contenu généré par IA ; à signaler dans la question 6 aux organisateurs.

## Fichiers dérivés (13 nov. 2026, clip 10)
- `end_ping_638851.wav` : extrait de `phone_ping_638851.wav` (de 1,46 s à 2,46 s : le « ping » est au milieu d'un fichier de 4,6 s presque silencieux), remonté de +26,5 dB (pic à −3 dBFS), fondu de 4 ms en entrée et de 250 ms en sortie. Même licence (CC0 1.0), même auteur (TimmyManfg). Les fichiers d'origine ne sont pas modifiés.
