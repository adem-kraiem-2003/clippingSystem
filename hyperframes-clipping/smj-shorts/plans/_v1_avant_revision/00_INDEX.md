# Plans de montage : Social Media Justice (10 clips)

11 nov. 2026. Un fichier par clip, séquence par séquence. **Ce sont des plans : rien n'est monté d'après eux.** Le style est celui de la campagne John Morgan (Raw Law Media), repris comme inspiration et non copié : même grammaire, autres traitements, parce que le sujet et les règles changent.

## Ce qu'on reprend de la campagne John Morgan

- **Sous-titres** : ceux d'`a14s_v1`, minuscules grasses (`cap`), mots-clés dans la couleur d'accent du clip. Emphase par la forme du mot : `gros` (mot ordinaire à faire ressortir), `brut` (mot dur), `espace` (mot calme). Au plus 2 lignes en serif italique (`it`) par clip.
- **Rythme** : phrase la plus forte dans la première seconde ; un événement visuel toutes les 1,5 à 2 s ; un grand changement toutes les 4 s au plus ; pauses coupées à 0,2 s ; 25 à 45 s.
- **Caméra** : zoom à paliers (1,00 / 1,07 / 1,14), `punch` sur une phrase-choc, `poussee` lente vers une phrase importante, `humour` sur une chute drôle, « aucune » quand le plan suffit. Cadre serré pour un aveu, plan d'un hôte seulement pour une vraie réaction.
- **Grammaire anti-formule** : chaque clip a une ouverture, une couleur d'accent et une transition que son voisin n'a pas. Un seul mot chromé pour tout le lot (clip 8).
- **Éléments de la bibliothèque** : mot géant derrière la tête (`contour`, `aplat`, `feutre`, `decoupe`, `tampon`, `barre`, `chrome`), mot posé sur l'image (`mot_geant`), affiche plein écran, image figée annotée au feutre (`fige`), puces de verre, carte de verre avec courbe, panneau strié avec chemin de nœuds ou nuée de points, monde papier avec scène dessinée ou animation Noto.
- **Les 16 animations** (`pro.py`) citées quand elles conviennent : `checklist` (clip 10), `chart` (clip 8), `ui_card` et `phone` génériques (clips 1 et 9), `pull_back` (clip 5), `doodle` (clips 2 et 3), `frame_break` (aucun : rien ne le justifie).
- **Réserve** (Refs 4 et 5) sortie seulement là où un clip la demande : cadran gradué (clip 4), carte calme (clip 5), calendrier barré (clip 6).
- **Son** : un son par événement visuel, jamais plus de 3,8 s sans son, son de fin 1,3 s avant la fin, un silence juste avant la chute. Bibliothèque des campagnes précédentes, sans le « faah ». Pas de musique.

## Ce qui change à cause du brief Reach

- **Aucun logo** : pas de filigrane, pas d'icône d'application ; les noms de marques dits (Twitter, Snapchat, TikTok, Meta) s'écrivent en texte seulement.
- **Rien de généré par IA** : le monde papier ne reçoit que des dessins faits en code ou des animations Noto (licence CC BY 4.0, ligne d'attribution dans la description). Aucune image, voix ni vidéo générée.
- **Jeune public** : aucun gros mot dans les dix passages ; aucun passage sur le suicide ; rien qui se moque ou fasse honte.
- **Message** : chaque clip doit dire clairement que ces produits sont conçus pour rendre accro. Le clip 10 est le plus faible sur ce point (voir son plan).
- **Texte affiché = mots dits.** Un chiffre ou un nom qui n'est pas prononcé ne s'écrit pas à l'écran.
- Les **scènes dessinées** de la campagne John Morgan (banque, parking, bocal…) ne conviennent pas : celles de ces plans sont **à dessiner**, et chaque plan le dit.

## Le lot, dans l'ordre de publication

| # | Clip | Durée visée | Ouverture | Accent | Transition | Familles |
|---|---|---|---|---|---|---|
| 1 | Users | 30 s | USERS en aplat derrière la tête | rouge | coupe | G + B |
| 2 | Le bouton « like » | 30 s | image figée, « like » entouré au feutre | cyan | flash | E + A |
| 3 | Les documents internes | 35 s | phrase plein écran sur aplat or (ouverture à froid) | or | balayage | C + D |
| 4 | Les trois cadrans | 28 s | scène dessinée d'abord : le cadran qui manque | orange | iris | S + F |
| 5 | It's not your fault | 22 s | caméra seule, la phrase en capitales | vert | poussée | R + C |
| 6 | Ses trois filles | 37 s | « holding out » écrit au feutre sur l'image | violet | coupe | T + B |
| 7 | Le produit, pas le contenu | 34 s | « content » barré, PRODUCT en lettres découpées | rose | balayage | D + S |
| 8 | Le premier verdict | 26 s | LOST chromé (le seul chromé du lot) | lime | poussée | C + B |
| 9 | Les enfants d'abord | 25 s | KIDS en contour derrière la tête | cyan | flash | G + A |
| 10 | Pub contre Meta, sur Meta | 27 s | réaction : l'hôte en plein cadre, mot tamponné | or | iris | F + B |

Codes : G mot derrière la tête, T mot posé sur l'image, E image figée annotée, C typographie plein écran ou chromée, S scène dessinée, R caméra seule, D collage, F réaction, A papier, B verre.
Aucun voisin ne partage son ouverture, sa couleur ni sa transition.

## Contrôle des accroches

J'ai passé les dix premières phrases dans l'outil de notation d'accroches de la skill `ig-reel` (`hookscore.py`, note sur 100, calculée sur le texte seul). L'outil prévient lui-même qu'il repère bien une mauvaise accroche, mais qu'il départage mal deux accroches correctes : je m'en sers comme alerte, pas comme juge.

| Clip | Accroche | Note |
|---|---|---|
| 1 | The only two industries that use the word users are drug dealers and software. | 55,5 |
| 5 | It's not your fault. | 49,8 |
| 4 | What you don't notice is a dial that says be healthy for your kids. | 48,1 |
| 10 | I asked you, how are you marketing this lawsuit against Meta? | 45,6 |
| 8 | YouTube and Meta went to court and lost. | 38,8 |
| 9 | If you get the kids, you get the adults. | 37,8 |
| 2 | I was talking to the guy that invented the like button. | 34,2 |
| 3 | You're literally reading their own material to them in court. | 26,8 |
| 6 | So I got her on the platform early. (première idée) | 24,6 |
| 7 | This isn't about the content itself, it's about the product. | 20,4 |

Ce que j'en ai fait :
- **Clip 6** : accroche changée pour « even at 12 and 13, which all their friends do, but we still are holding out » (la phrase entière note 58,5). L'ancienne était incompréhensible sans contexte.
- **Clip 7** : une variante note 62,2, « you get that addictive behavior before the age of 15 ». Je ne l'ai **pas** retenue en ouverture : elle mettrait en première seconde une affirmation scientifique que je n'ai pas vérifiée. Si tu la confirmes, elle peut ouvrir le clip à froid (elle revient à la séquence 6).
- **Clips 2 et 3** : notes basses parce que l'outil cherche des chiffres ; ce sont des accroches de curiosité, dont la force vient de l'arrêt sur image et de l'affiche. Je les garde.
- Les accroches sont des mots dits : je ne peux pas les réécrire, seulement choisir une autre phrase de l'interview.

## Comment lire un plan

- **Découpage** : les plages de la source à garder, dans l'ordre du montage, et ce qu'on retire. Les temps sont ceux de l'alignement forcé (`source/words_aligned.json`).
- **Séquences** : le temps monté est approché à 0,3 s près ; il se recalcule au montage.
- **À dessiner** signale une scène qui n'existe pas encore dans la bibliothèque.
- **À l'écoute** signale ce que je ne peux pas vérifier, puisque je n'entends pas le son.

## Ordre de travail conseillé

1. Clip 1 (prototype validé), puis ta note.
2. Trois par trois : 2, 3, 4 ; puis 5, 6, 7 ; puis 8, 9, 10.
3. Avant toute publication : réponses des organisateurs sur l'IA et sur la promotion payante (`packaging/PACKAGING_CHAINE.md`, §9).

## État du prototype déjà rendu

Avant ta consigne, j'avais monté le clip 1 dans une autre direction (interface de téléphone dessinée) : `finals/u01_master.mp4`, 30,6 s. Ce n'est pas le style demandé. Je le laisse en place pour comparaison, sans y toucher ; le plan `01_users.md` décrit la version au style John Morgan.
