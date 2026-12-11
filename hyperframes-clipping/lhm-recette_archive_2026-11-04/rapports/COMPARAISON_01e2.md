# Prototype 2 : 01e en version 2, avec le « faah » (3 nov.)

Fichiers (720p pour regarder sur téléphone, même image, seul le son change) :
- `lhm_01e2_sans_faah_720p.mp4` : version 2 sans « faah » (pour comparer) ;
- `lhm_01e2_faah_A_sous_la_voix_720p.mp4` : version 2, « faah » **6 dB sous la voix** de la phrase (la règle choisie) ;
- `lhm_01e2_faah_B_niveau_de_la_voix_720p.mp4` : version 2, « faah » **au niveau de la voix** (+6 dB, plus mème) ;
- `planche_01e2.jpg` : images aux instants clés.

Typographie : **strictement identique** (même code de sous-titres, même CSS, empreinte `bbbc970b`).
Version 1 pour référence : `finals_lhm/lhm_01e_master.mp4` (43,4 s, 7 sons).

## Le « faah »
- **Où :** une seule fois, à **15,05 s**, juste après « …another lip filler place and I'll find exactly you, copy and paste ». La phrase est suivie d'une **vraie pause de 0,84 s** dans la source (Lily s'arrête, James sourit). Le montage la garde entière (il la raccourcissait à 0,32 s) ; le « faah » tombe dedans, puis l'image passe sur la réaction de James à 15,4 s.
- **Jamais sur la voix :** le son démarre quand la voix est sous −45 dB pendant 0,6 s ; sinon il est sauté, avec la raison dans `review/sfx/lhm_01e2.txt`. Rien n'est ajouté ni inventé.
- **Niveau :** la règle des 6 dB se mesure sur la partie forte du son (300 ms), pas sur sa moyenne, parce que le « faah » décroît : la moyenne le faisait paraître 5 dB plus faible qu'il n'est. Mesuré dans le master : A à ~7 dB sous les 300 ms les plus forts de la phrase, B à ~1 dB.
- **Fichier :** « FAH PERFECT SYNC » (Myinstants, 1,25 s gardées). **Licence inconnue** : risque de réclamation d'une plateforme ; si cela arrive, on retire le son du clip (un seul moment, une ligne à changer) et on refait le rendu. Noté dans `assets/sfx_web/LICENSES.md`.
- **Pas pour se moquer d'une personne :** c'est la pique de l'animatrice elle-même sur un cliché (« copy and paste »). C'est toi qui juges si cela passe.

## Ce qui change dans le clip (version 1 → version 2)

| | Version 1 | Version 2 |
|---|---|---|
| Ouverture | ouverture à froid « you're never going to find another woman like me », qui revient 7,4 s plus tard | pas d'ouverture à froid : le clip part de « every woman thinks she is so unbelievably unique » |
| Accroche écrite | « "You'll never find a woman like me" / Copy and paste » | « "I'll find exactly you" / Copy and paste » (mots réellement dits : 100 %) |
| Flash | 1 plan de moins de 0,35 s au début | aucun |
| Fin | la carte de fin apparaît à 40,9 s, par-dessus la dernière phrase (« …I'm so unique and different ») | la carte apparaît à 41,4 s, quand la phrase se termine ; dernière image tenue 1,4 s |
| Caméra | saut de 1,00/1,07 à chaque coupe, même zoom de mot | plan moyen / rapproché selon la personne et le moment ; poussée sur « unbelievably unique » ; punch court sur la pique ; punch sur la chute (« I deserve a guy like that ») ; micro-zoom sur James ; suivi de la tête |
| Sons | 7 sons (9,7 par minute), certains sur les coupes, houle et tintement de fin | 4 sons, aucun sur les coupes : souffle d'entrée, **« faah »**, courte montée puis impact doux sur la chute ; fin muette |
| Durée | 43,4 s | 43,2 s |

## Notation (indicateurs mesurés, plafond 8 sans ta validation)

| Critère | Poids | v1 | v2 |
|---|---|---|---|
| Zooms et cadrages | 20 % | 7,9 | 8,0 (plafond) |
| Sound design et synchronisation | 20 % | 5,4 | 8,0 (plafond) |
| Hook et structure narrative | 20 % | 7,0 | 8,0 (plafond) |
| Rythme et fluidité | 15 % | 7,5 | 8,0 (plafond) |
| Images et motions | 15 % | 5,0 | 5,0 |
| Cohérence | 10 % | 8,0 | 8,0 |
| **Note pondérée** | | **6,7** | **7,6** |

Les notes de v2 ne peuvent pas dépasser 8 sur des mesures seules : elles attendent ta note à l'œil et à l'oreille (`review/score/human_lhm_01e2.json`).

## Limites connues
- **Plan large de 9,1 s en bandeau** (21 à 30 s) : la source n'a pas d'autre angle à ce moment, et le couper changerait le sens de la phrase.
- **Aucun graphisme :** il n'y a pas de chiffre à montrer, et « copy and paste » à l'écran répéterait les sous-titres. C'est pourquoi « Images et motions » reste à 5,0.
- **Je n'ai pas écouté :** les niveaux sont réglés et vérifiés par mesure dans les fichiers finaux, pas à l'oreille.
- **Mastering :** il normalise en mode dynamique sur ce clip (voix trop crêtée pour un gain fixe). Il remonte un peu les passages calmes, donc le « faah » dans la pause, de ~3 dB. C'est déjà compté dans les mesures ci-dessus.

## Ce qu'il faut écouter
1. **Sans, A ou B ?** Le « faah » apporte-t-il quelque chose, et à quel niveau ?
2. **Le placement :** tombe-t-il juste après « paste », avant la réaction de James ?
3. **Le clip :** la poussée sur « unbelievably unique », le punch sur la pique, la chute à 39 s.
