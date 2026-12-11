# Audit de la version 2 (6 nov. 2026)

But : passer du style mixte noté comme joli à 9,5/10. Audit fait image par image toutes les 0,5 s sur `a14s`, `f01`, `f02`, `f04`.

## Corrections valables pour tous les clips

| Défaut trouvé | Correction |
|---|---|
| Transition faible entre la vidéo et les images (remarque de l'utilisateur) | Balayage diagonal de 0,42 s avec trait de lumière et souffle, à l'entrée et à la sortie de chaque image, dessin et panneau |
| Texte blanc illisible sur le ciel en écran partagé et sur la chemise claire | Voile sombre doux derrière le texte, petites capitales de 42 à 46 px |
| Son trop pauvre : `f02` avait 3 sons pour une quarantaine d'événements | Un son par événement, tirés de la bibliothèque (Kenney CC0, originaux, Pixabay, Openverse CC0), jamais le « faah » |
| Ruban brun sans rapport avec la phrase | Retiré, remplacé par un élément qui dit la phrase |
| Écran noir pur sur les trous du master | Panneau strié sous le mot chromé |
| Mots en arc et puces trop petits | 52 à 62 px et 36 à 42 px |
| Étiquettes du cadre de suivi peu lisibles | Étiquette en verre sombre, 44 px |

## Corrections par clip

| Clip | Défaut | Correction |
|---|---|---|
| `a14m` (premier clip) | Mots or sur ciel clair | MONEY en or chromé, fond assombri |
| `a14m` | Silhouette qui cache l'iceberg | Iceberg seul, la masse se dévoile au mot iceberg |
| `a14m` | Ruban brun sur « thick skin » | Carte de verre : la courbe monte avec les années |
| `a14m` | Ruban vert sur « thick and green » | La silhouette se remplit de vert jusqu'au mot green |
| `a14m` | Coup sec sur le second MONEY | Son de caisse enregistreuse |
| `f01` | 5 à 9 s de petit texte seul | HOW LONG géant sur la question |
| `f01` | 24 à 26 s sans événement | Cadre de suivi sur le regard au mot seen |
| `f02` | « mill » incompréhensible sans contexte | La vraie question de l'hôte ouvre le clip, et « numbers » annonce la chute |
| `f04` | 8 à 15 s sans image | Vignette : le paresseux descend de l'arbre et remonte sur les mots de John |
| `f04` | Ruban sur « turns and twists » | Chemin lumineux autour de John, posé sur lui au mot here |
| `f04` | Aucun son sur la couronne | Carillon au mot king |

## Reste à décider

- Images IA : tout est dessiné par code pour l'instant. ComfyUI est installé sans modèle et vidIQ ne fait que des miniatures.
- Gros mots à l'écran.
- Montant de la fiche 08.
