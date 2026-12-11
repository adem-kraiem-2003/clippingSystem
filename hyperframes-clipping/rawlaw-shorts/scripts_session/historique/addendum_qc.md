

## Corrections appliquées le 8 nov. 2026 (f06, f07, f12)

**Accord reçu :** « Go ahead and… » (message coupé), lu comme le feu vert pour les corrections de la table « Corrections proposées ». Les miniatures, f02, f08 et les gros mots n'ont **pas** été touchés.

**Sauvegardes (rien d'écrasé) :**
- `finals/<id>_v4_avant_correction.mp4` et `preview/<id>_v4_avant_correction.mp4` ;
- `cartes/<id>.yaml.v4_avant_correction` et `clips/<id>/state.json.v4_avant_correction` ;
- `tools/framing_rl.py.bak_avant_correction` et `tools/montage_rl.py.bak_avant_correction`.

**Cause trouvée (la même famille de défaut dans les trois cas) :** une coupe de caméra de la source tombe à 0,07-0,15 s d'une coupe du montage. Les quelques images concernées recevaient le cadrage de l'autre caméra, d'où le meuble, le livre ou la pièce vide.

| Clip | Mécanisme exact | Correction |
|---|---|---|
| f06 | un bloc de 0,15 s (872,49-872,64 s de la source) : `median_eyes` mesurait les yeux 0,2 s après le début du bloc, donc après la coupe, sur le plan large | `tools/framing_rl.py` : un bloc court se mesure en son milieu, jamais après sa fin |
| f07 | `exact_cut` place la coupe plan large vers plan seul à 1153,317 s au lieu de 1153,283 s ; le bout de 0,107 s était absorbé par le bloc d'avant | carte : `coupes: {1153.317: 1153.283}` ; `tools/montage_rl.py` : un bout d'une autre caméra de 0,06 s ou plus reste un bloc au lieu d'être absorbé |
| f12 | même cause : la coupe solo vers plan large est à 2097,442 s au lieu de 2097,484 s | carte : `coupes: {2097.484: 2097.442}`, même règle de bloc |

**Résultats mesurés sur les nouveaux masters :**

| Clip | Durée | Volume / crête | Son vs ancien | Plans de moins de 0,3 s | Intégrité |
|---|---|---|---|---|---|
| f06 | 43,917 s (inchangée) | −14,5 / −2,9 | corrélation 1,00000 | l'image parasite à 33,083 s a disparu ; reste l'éclair voulu à 38,125 s | 0 erreur, 0 image noire |
| f07 | 26,000 s (inchangée) | −14,4 / −3,0 | corrélation 1,00000 | le plan de 0,083 s à 19,75 s a disparu ; plus aucun | 0 erreur, 0 image noire |
| f12 | 36,600 s (inchangée) | −14,6 / −2,8 | corrélation 1,00000 | le plan de 0,083 s à 7,792 s a disparu ; restent les flashs voulus du livre (8,25 et 11,71 s) et l'écran partagé de 0,29 s à 12,71 s | 0 erreur, 0 image noire |

Le son n'a pas bougé. Contrôles relancés sur les 15 : anomalies aucune, `check_pacing_rl` ok, `check_variete_rl` aucune règle cassée, nom de l'hôte absent.

**Effets de bord, vérifiés à l'image :**
- f07 : un bloc de plus (24 au lieu de 23) ; les zooms des blocs suivants avancent d'un palier (1,07 / 1,14 au lieu de 1,0 / 1,07).
- f12 : un bloc de plus (40 au lieu de 39) ; deux zones voisines changent de cadrage (10,97-12,71 s et 14,56-16,16 s : plan seul serré ou moyen échangés) ; tout le reste est identique.
- f06 : aucun bloc ajouté ; seul le cadrage du bloc court change.
- L'écran partagé de 0,29 s de f12 à 12,71 s (option) n'a **pas** été retiré : c'est une vraie coupe de la source, juste avant la réaction de l'hôte.
- Les deux fichiers d'outil modifiés ne s'appliquent qu'aux futurs rendus complets. Les 12 autres clips n'ont pas été re-rendus et gardent leurs blocs actuels.
