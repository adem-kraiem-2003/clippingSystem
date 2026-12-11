# Choix des images d'illustration

## Principe

On décrit le besoin avant de chercher. Une image qui ne correspond pas au passage vaut moins que pas d'image.
Sans image pertinente, on garde le présentateur, avec une animation de texte simple ou rien.

## Étape 1 : la fiche visuelle (à écrire avant toute recherche)

Pour chaque besoin, noter :

- le passage exact (mots et temps du clip monté) ;
- le concept à illustrer (une idée, pas un mot-clé) ;
- le type d'image : photo, capture d'écran, interface, graphique, illustration, plan du vlog ;
- les détails qui doivent apparaître, et ceux qui ne doivent pas apparaître ;
- l'époque, le lieu et le sujet attendus (cohérence avec le reste du clip) ;
- la durée d'affichage (au moins 1,5 seconde pour une photo) ;
- la source et les licences acceptables.

> **Pas encore implémenté** : la fiche n'est pas encore un fichier validé (`visuals.yaml`). En attendant, l'écrire dans la
> raison du plan ou dans une note du projet.

## Étape 2 : la bibliothèque locale d'abord

`assets/broll/library.yaml` contient les vidéos du projet (droits `licensed` ou `own`), les cartes générées (`original`)
et les photos CC0 ou domaine public. Pour chaque candidat, vérifier :

- le sujet ;
- le contexte (un plan du vlog ne doit pas servir à illustrer une autre époque ou un autre lieu) ;
- la redondance (une même image ne revient pas dans le même clip, ni deux fois dans un court laps de temps) ;
- la lisibilité en 9:16 (résolution, sujet dans la zone centrale).

## Étape 3 : recherche en ligne (sur accord seulement)

Sources acceptables : Wikimedia Commons et Openverse, en domaine public ou CC0 de préférence. Ne récupérer que les
métadonnées et une vignette. **Aucun fichier n'est téléchargé sans accord explicite, fichier par fichier** (nom, source,
taille, licence). Une fois accepté, le fichier va dans `assets/broll/`, avec sa ligne dans `library.yaml`.

> **Pas encore implémenté** : la recherche automatique. Aujourd'hui, les images sont choisies à la main, puis déclarées.

## Étape 4 : contrôles avant de retenir

Refuser :

- les logos, les marques et les captures d'écran avec du texte tiers ;
- une personne réelle sans droits ;
- un plan d'un autre jour ou d'un autre lieu présenté comme réel ;
- une image qui répète celle d'un autre clip du même lot ;
- une image sans licence vérifiée.

Retenir seulement si l'image illustre le passage au moment où il est dit, et reste lisible en 9:16.

## Cas du halo

Une photo peut être rendue en carte à halo vert (`clipper assets motion-image`), posée en `top_half` sur la fenêtre du mot.
La vidéo garde la licence de la photo. Le halo ne rend pas une image pertinente : seul le choix de l'image compte.

## Repli

Sans image pertinente : le présentateur seul, un texte simple (`headline_text` ou `stat_text`), ou aucune animation.
