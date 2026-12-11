# Prototype 01f : version 1 contre version 2 (mêmes sources)

Fichiers (720p pour regarder sur téléphone) :
- `lhm_01f_v1_720p.mp4` : version actuelle (54 s) ;
- `lhm_01f2_A_720p.mp4` : version 2, sons au niveau A (43 s) ;
- `lhm_01f2_B_sons_moins4dB_720p.mp4` : version 2, mêmes images, bruitages 4 dB plus bas ;
- `comparaison_01f_v1_v2.jpg` : les deux versions aux mêmes paroles.

Typographie : **strictement identique** (même code de sous-titres, même CSS, empreinte `bbbc970b` avant et après).

## Ce qui change

| | Version 1 | Version 2 |
|---|---|---|
| Ouverture à froid | « the bottom 95 are subhuman to women », qui revient 4,7 s plus tard | « they're trying to get to the one man at the top », qui ne revient que 40 s plus tard |
| Accroche écrite | « The top 5% vs the other 95% / Lily Kate's theory » (rédigée) | « The top 5% of men / The other 95% » (paroles prononcées) |
| Fin | coupée sur « 5% », carte de fin par-dessus la chute | phrase complète, carte de fin après, dernière image tenue 1,4 s |
| Digression du restaurant | 10,2 s de plan large en bandeau | raccourcie, 4,5 s de plan large |
| Sous-titres justes | « no » manquant (Whisper décalé) | recalés sur les silences, « no regard » présent, aucun mot parasite |
| Caméra | saut 1,00/1,07 à chaque coupe, même zoom de mot, même poussée finale | plan moyen et plan rapproché selon la personne et l'intensité ; poussée lente jusqu'à « subhuman » puis respiration ; punch sur « one man at the top » et sur la chute ; punch court sur « giga chad » ; micro-zoom sur les 3 réactions de James ; glissement lent sur le plan de 16 s ; suivi de la tête |
| Flash | 1 plan de 0,3 s | aucun (image tenue) |
| Sons | 10 sons (9,9/min), glissés sur les coupes, houle + tintement comme partout | 5 sons liés au sens : souffle de transition, basse discrète sur « subhuman », impact doux sur « one man at the top », courte montée puis impact sur la chute ; rien sur les coupes ; fin muette (la voix suffit) |
| Niveau des sons | 6 à 16 dB sous la voix locale | 6 à 10,7 dB sous la voix locale : plus présents, toujours dessous |
| Motion | aucune | « top 5% · bottom 95% » au moment où c'est dit, dans la police et les couleurs des sous-titres |
| Durée | 54,4 s | 43,1 s |

## Notation (indicateurs mesurés, plafond 8 sans ta validation)

| Critère | Poids | v1 | v2 |
|---|---|---|---|
| Zooms et cadrages | 20 % | 6,9 | 8,0 (plafond) |
| Sound design et synchronisation | 20 % | 5,4 | 8,0 (plafond) |
| Hook et structure narrative | 20 % | 4,9 | 8,0 (plafond) |
| Rythme et fluidité | 15 % | 6,5 | 8,0 (plafond) |
| Images et motions | 15 % | 5,0 | 6,5 |
| Cohérence | 10 % | 8,0 | 8,0 |
| **Note pondérée** | | **6,0** | **7,8** |

Les notes de v2 ne peuvent pas dépasser 8 sur des mesures seules. Pour aller au-delà, il faut ta note à l'œil et à l'oreille,
critère par critère, enregistrée dans `review/score/human_lhm_01f2.json` (par exemple `{"zooms": 8.5, "son": 9}`).

## Limites connues de la version 2

- Le plan large reste en bandeau, mais 4,5 s seulement : la source n'a pas d'autre angle à ce moment.
- James n'a pas de cartouche : aucun de ses plans ne dure 1,5 s.
- Je n'ai ni vu les mouvements en continu ni écouté : ils sont réglés et vérifiés par les mesures, pas par l'œil.

## Ce qu'il faut regarder et écouter
1. Les mouvements de caméra : naturels ou trop visibles ? (« subhuman » vers 8,5 s, « one man at the top » vers 21 s, plan de 16 s à la fin)
2. Le niveau des sons : A ou B ?
3. L'ouverture « they're trying to get to the one man at the top » : est-ce qu'elle accroche ?
4. Le graphisme « top 5% · bottom 95% » : utile ou de trop ?
