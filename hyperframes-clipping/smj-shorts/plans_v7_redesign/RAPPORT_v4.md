# Rapport v4 : de la planification au prototype (clip 2)

12 nov. 2026. Tu m'as dit de **suivre le document** et de **commencer le code après le planning, la recherche et la collecte de références**. Voici ce qui a été fait, dans cet ordre, puis le prototype, ses contrôles et ce qui reste faible. Le clip 1 étant déjà publié (v6), la refonte porte sur les clips 2 à 10 ; **un seul clip a été construit : le 2**. Aucun autre n'est lancé avant ta note (protocole, `06_PROTOCOLE_COMPARAISON.md`).

## 1. Fichiers analysés

| Pour quoi | Fichiers |
|---|---|
| Le document de départ | ton brief « Campaign creative redesign » (relu en entier dans la conversation) |
| Références que tu m'avais fournies | `motion-library/evidence/refs/33` à `37` (Ref 1, 2, 4, 5 : planches regardées), `STYLE_REF1` à `5`, `STYLE_MIXTE.md`, niveau `a14s`, vrais Shorts R07 et R08 |
| Technologie existante | `~/.claude/skills/hyperframes-animation/` (48 recettes, 22 gabarits, catalogue de transitions), moteur `signal_smj.py`, `style_rl.py`, `montage_rl.py`, `fx_rl.py`, `sfx_lhm.py`, le moteur de rejeu de HyperFrames (`hyperframe-runtime.js`) |
| Source du clip 2 | `cartes/s02.yaml`, `clips/s02/` (lecture seule), `review/verif_s02/` |
| Plans des clips 5 à 10 | `plans/05` à `10` (extraits sources) |

## 2. Fichiers créés (rien d'existant n'a été modifié)

**Documents** (`plans_v7_redesign/`), dans l'ordre du document : planning, recherche, collecte.
| Fichier | Contenu |
|---|---|
| `10_AUDIT_REFERENCES_FOURNIES.md` | **les six questions pour chaque référence que tu avais fournie** ; tempo ; sept propositions D8 à D14 |
| `11_RESSOURCES_EXISTANTES.md` | pour chaque geste, la recette HyperFrames qui existe déjà ; ce que j'ai dû corriger ; ce qui n'existe pas tout fait |
| `12_SELECTION_REFERENCES_SMJ.md` | la sélection pour cette campagne (humain d'abord), le registre R01 à R76, la couverture de Prompt Motion |
| `13_REFERENCES_PAR_SCENE.md` | chaque scène des clips 2 à 10 : source exacte, référence d'inspiration, recette, entrée / sortie, son |
| `14_PLAN_DE_CONSTRUCTION_S02.md` | le plan du prototype, puis (§9) les écarts constatés |
| `references_visuelles/prompt_motion/` | **les 40 planches de recherche, conservées dans le projet** (elles étaient dans un dossier temporaire) |
| `bibliotheque/CATALOGUE_REFERENCES_v2.md` | catalogue complété (R73 à R76 ajoutées) |
| `RAPPORT_v4.md` | ce rapport |

**Code et rendus** (tous nouveaux ; les originaux n'ont pas bougé : leurs dates sont celles du 11 nov.).
| Fichier | Rôle |
|---|---|
| `cartes/s02_v7.yaml` | copie de la carte, sans émoji ni feuille, avec `histoire: like_v7` |
| `tools/signal_smj_v7.py` | copie de la page du moteur + le module du point rouge (`Timeline`, `like_v7`, `v7_roles`) |
| `tools/render_smj_v7.sh` | copie du script de rendu |
| `scripts_session/comparer_v7.py`, `bandes_v7.py` | comparaison v6 / v7 et bandes d'images du mouvement |
| `clips/s02v7/` | dossier neuf (montage recalculé par la chaîne existante, détourage de la personne) |
| **`finals/s02_v7_prototype.mp4`** | **le prototype** (point de 40 px) ; `preview/s02v7.mp4` en 720 px |
| `finals/s02_v7_prototype_v1_point28px.mp4` | le premier rendu (point de 28 px), gardé |

## 3. Ce que j'ai fait, dans l'ordre

1. **Planning** : audit de ce qui manquait par rapport au document : je n'avais pas regardé tes références, mes fiches n'avaient ni « référence d'inspiration » ni extrait source par scène. Corrigé (`10`, `13`).
2. **Recherche** : lecture de la bibliothèque d'animations de HyperFrames, qui contient déjà une recette pour presque chacun de mes gestes (`11`). Résultat utile : sa règle « le rebond est le premier motif de rejet » contredisait mon propre M1.
3. **Collecte** : sélection, registre, planches conservées dans le projet (`12`).
4. **Code** : seulement ensuite.

## 4. Ce que j'ai trouvé en construisant (et corrigé)

| Problème | Comment je l'ai trouvé | Correction |
|---|---|---|
| **Le montage avait changé** (21 blocs sur 26) | comparaison bloc par bloc avec `clips/s02/state.json` | `cadre: solo_ms` remis ; 26 blocs identiques |
| **Le point était décalé dans le temps** (au centre dès 1,5 s) | images fixes, puis mesure du centre et du diamètre du rouge à chaque instant, puis un test isolé | la cause est dans le moteur de HyperFrames : **il ne rejoue pas les éléments SVG**. Point refait en `div` ; positions mesurées = positions attendues à 1 px |
| Point de 28 px = **poussière** (1,8 mm sur téléphone) | regard sur la planche dense | 40 px |
| L'anneau final **tombait sur le N** de BROKEN | image fixe à 25,5 s | maison du point déplacée à (972, 330) |

Le piège du SVG est noté dans ma mémoire de projet : il explique aussi l'ancien problème « les traits SVG ne s'animent pas » du clip 1.

## 5. Résultats

| Mesure | v6 (publié) | v7 (prototype) | Seuil |
|---|---|---|---|
| Durée | 26,74 s | 26,74 s | identique ✔ |
| Montage (blocs, cadres, mots, temps) | 26 blocs | **identique** | ✔ |
| Sonie / crête | −14,3 LUFS | −14,3 LUFS, −2,8 dBFS | −14 ± 1 ✔ |
| Sous-titres contre l'audio final (Whisper) | 0,986, 2 écarts | 0,986, **les mêmes 2 écarts** (« and » à 4,0 s ; « is » / « it's » à 12,5 s) | ≥ 0,98 ✔ |
| Décodage, images noires, images figées | — | aucune erreur | ✔ |
| Contrôle de rythme de la chaîne | passe : 11 grands changements, 101 évén./min | **passe** : 13 grands changements, **109,9 évén./min** | pas d'échec ✔ |
| Image couverte par une feuille | 4,96 s (**81,5 % de visage**) | 0 s (**100 %**) | ≥ 85 % ✔ |
| Sons d'effets | 9 | **7** (4 tics, 1 tic grave, 1 coup sourd, 1 note de fin) | ≤ 9 ✔ |
| Objets graphiques | 8 émojis + 1 feuille | 1 point + 5 lettres + 1 mot d'affiche | — |
| Plans propres de plus de 2,5 s sans graphisme dans le bandeau | 0 | **1** (14,4 → 20,8 s) | ≥ 2 ✘ (écart assumé, voir §6) |
| Un seul rouge à l'écran à la fois | non (jaune, rose, vert des émojis) | oui, sauf 200 ms quand le point se vide | ✔ |

**Une prédiction que je me suis faite s'est révélée fausse** : j'avais écrit que la v7 ferait baisser le rythme mesuré (moins d'effets). Il monte (109,9 contre 101) : les 13 moments du bandeau comptent comme événements.

Je n'ai **entendu aucun son** : les niveaux sont ceux du planificateur (tics de 7 à 14 dB sous la voix, coup sourd de BROKEN à 6 dB, note de fin à 13 dB).

## 6. Ma lecture critique, sans note

**Ce qui marche.** Un seul objet raconte le clip : il arrive (1,4 s), devient le O de JOY, se vide en C de LACK (les lettres s'écartent), redevient un anneau, descend, monte et reste vide, revient à « clickbait », se vide à « broken ». JOY → C → LACK se lit sur chaque image de la bande (6,2 à 6,7 s). Plus un seul émoji, plus une seule feuille, un visage qui n'est jamais couvert. Le mot BROKEN derrière la tête est celui de Ref 1 et de `a14s`.

**Ce qui est faible, à ton œil de trancher.**
1. **9,1 → 14,4 s : presque rien.** Le seul mouvement est le petit anneau qui descend puis monte (11,7 et 13,7 s). C'est volontaire (le « like » absent) mais c'est le passage le plus calme ; si tu t'y ennuies, c'est là qu'il faut agir.
2. **Pas de métaphore dessinée.** Les 8/10 de `a14s` viennent aussi d'un iceberg et d'un téléphone avec silhouette. La v7 mise sur un objet unique chargé de sens à la place. **Je ne peux pas savoir si ça passe 8,5.**
3. **Un seul grand plan propre au lieu de deux** : le point reste de 20,8 à 25,0 s.
4. **Le C est plus fin que les lettres** (anneau de 16,6 px contre des traits de lettre d'environ 30 px) : voulu (il est « vide »), mais un typographe le verrait.
5. **L'entrée du point est discrète** (échelle de 0,6 à 1 en 220 ms, sans dépassement, conformément à la recette HyperFrames). Si elle te paraît trop sèche, c'est la valeur à reprendre.
6. **Le tic à 1,37 s** passe à 7 dB sous la voix : à écouter.

## 7. Ce que j'attends de toi (protocole §3)

1. Regarde **`preview/s02v7.mp4`** sur téléphone, son allumé, une fois, sans pause ; note un mot.
2. Puis le clip publié (`preview/s02.mp4`), puis `review/v7_s02/comparaison_v6_v7.png`.
3. Réponds aux six questions du protocole, **et donne ta note sur 10**.
4. Règle de décision : ≥ 8,5 → clips 3 et 4 ensuite ; entre 7,5 et 8,4 → un tour de corrections ; sous 7,5 → retour à la fiche ; « ça fait IA » → on reprend ce moment avant tout.

**Je n'ai lancé aucun autre clip.** Je n'ai rien publié, rien téléchargé, rien installé.
