# Améliorations globales proposées (campagne Juvon, tous les clips)

État au 29 oct. 2026 : 3 vidéos sources traitées (Spending $9,700, Cancún, Distractions), environ 25 Shorts montés dans
HyperFrames, plusieurs styles essayés (Pop du premier projet, sobre, pro 16 styles, Kinetic Type, motivation). Ce qui suit
vise à passer de « beaucoup de montages » à « une page qui gagne des vues », dans cet ordre de priorité.

## 1. Une identité fixe pour la page (priorité haute)
- **Un seul style maison**, celui que vous venez de choisir : sous-titres Pop du premier projet (capitales à contour, mot
  dit en vert, boîtes verte / rouge / dorée), barre de titre + progression verte, chiffres en serif doré.
- Les autres styles (Kinetic, 16 styles, sobre) deviennent des **accents** : 1 ou 2 par clip, jamais une démo.
- Même cadrage, même étalonnage, même position de sous-titres sur tous les posts : le spectateur reconnaît la page en
  une image (effet de simple exposition).
- À faire : un fichier `tools/house_style.py` unique que tous les montages importent, au lieu des CSS recopiés par clip.

## 2. Le hook, testé et non deviné
- Chaque clip a déjà son accroche en ouverture. Étape suivante : **2 versions d'accroche par clip** (texte de la barre du
  haut et phrase d'ouverture différents), publiées à quelques jours d'écart, et garder celle qui retient le mieux.
- Noter les accroches avec `hookscore.py` (skill `yt-script`) avant le rendu ; viser au moins « WORKABLE ».
- Les 3 premières secondes : visage + phrase forte + texte, sans plan de transition avant.

## 3. Boucle de retour sur les chiffres (priorité haute)
- Après 48 h de publication, relever pour chaque post : vues, durée moyenne regardée, % qui regarde jusqu'au bout,
  partages, enregistrements. Les noter dans un tableau (un fichier ou un tableau de bord).
- Le skill `yt-retention` lit un export de rétention et dit où les gens partent : corriger le montage suivant d'après ça.
- La campagne paie à la vue : les formats qui marchent sont à refaire, les autres à abandonner (règle 80/20).

## 4. Bibliothèque de B-roll de Juvon, indexée
- Le Drive de la campagne et ses vlogs contiennent beaucoup de plans de lui (voiture, jet privé, hôtel, jet-ski, travail).
- Créer un index `assets/broll_index.yaml` : fichier, instant, ce qu'on voit, mots-clés (« money », « work », « travel »,
  « family »), licence. Le montage choisit alors le plan qui illustre le mot dit en quelques secondes, et la règle des 75 %
  reste respectée puisque c'est lui à l'écran.
- Les gros fichiers restants (jet privé 384 Mo, hôtel 841 Mo, rushes 6,7 Go) valent le téléchargement si on garde la page
  sur la durée (votre accord fichier par fichier).

## 5. Le son
- Musique : la poser **dans TikTok / Instagram** au moment de publier (son tendance, licence de la plateforme). Exporter
  la voix + effets seulement, comme maintenant.
- Effets : 4 à 8 par clip, une banque restreinte et cohérente (les whooshes Pixabay validés), un seul gros impact sur la
  phrase forte.
- Contrôle automatique : niveau −14 LUFS et crête sous −1 dB (001 et 004 de la dernière série étaient à −0,3 / −0,6).

## 6. Règles de la campagne vérifiées par la machine
- Présence de Juvon ≥ 75 % : calculer à partir du suivi de visage + de l'index B-roll, et refuser le rendu sinon.
- Durée ≥ 10 s, pas de gros mot audible non bipé, pas de passage « négatif » (lexique : complaints, insultes, alcool).
- Un rapport d'une ligne par clip avant publication.

## 7. Publication
- Légendes écrites avec ses mots, `@dwnengine` / `@cantfindjuvon`, 2 à 3 hashtags (fiche `PUBLISH.md`).
- Cadence régulière (par exemple 1 à 2 posts par jour) plutôt que tout le lot le même jour ; varier les sujets
  (argent, discipline, voyage, sacrifice) pour ne pas lasser.
- Couverture (première image) lisible : visage + 3 mots.
- Mention `#ad` : décision FTC à prendre une fois pour toutes, pour tous les posts.

## 8. Production plus rapide
- Un seul script par série (comme `build_moti.py`) avec les clips décrits en données, et un rendu par lots en arrière-plan.
- Les vérifications (lint, images de contrôle, fichiers vides, niveaux) lancées automatiquement avant chaque rendu : le
  fichier B-roll vide du clip 001 aurait été attrapé avant.

## Ce que je propose de faire en premier
1. `house_style.py` (le style Pop validé) et l'appliquer aux clips Cancún pro pour harmoniser la page.
2. L'index B-roll + le contrôle automatique des 75 %.
3. Le tableau de suivi des chiffres, dès les premiers posts publiés.

## Avancement (29 oct. 2026, après « Confirmer »)
- Fait : style maison unique (`tools/house_style.py`) appliqué aux 5 clips Cancún pro (sous-titres Pop, barre de titre et progression verte, accroche, palette vert / rouge / or) ; les clips motivation l'utilisaient déjà.
- Fait : index du B-roll de Juvon (`assets/broll_index.json`, 28 plans dont 4 jamais téléchargés), recherche par mots-clés (`tools/broll_index.py`), plans posables par identifiant (`moti.broll_id`).
- Fait : contrôle automatique avant publication (`tools/check_rules.py`) : durée, fichiers, voix, gros mots écran et son, niveau, présence de Juvon, mots à relire.
- Fait : mastering corrigé (crêtes sous −2 dB), tableau de suivi `SUIVI.csv` et `tools/suivi.py`.
- Fait : le contrôle automatique couvre aussi la mise en page (aucun texte à l'écran sur la barre de titre : 14 cas corrigés dans pro_001b et moti_002 à 005) et le mastering vérifie la crête après l'encodage AAC (pro_001b était à −0,9 dBTP).
- À faire : deux accroches testées par clip, musique tendance ajoutée dans l'appli, cadence de publication, décision `#ad`.
