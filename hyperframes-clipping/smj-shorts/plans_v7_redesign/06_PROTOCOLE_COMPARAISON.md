# Protocole de comparaison avant / après (phase 6)

Sert à juger le prototype du clip 2 (v7) contre le clip 2 actuel (v6), puis chaque clip refait. Rien n'est lancé tant que le prototype n'existe pas.

## 1. Ce qu'on compare

| | Avant | Après |
|---|---|---|
| Fichier | `finals/s02_master.mp4` (inchangé) | `finals/s02_v7_prototype.mp4` (nouveau) |
| Montage, voix, sous-titres | identiques | identiques |
| Ce qui change | graphismes du bandeau, sons d'effets | idem |

La comparaison n'a de sens que si **tout le reste est identique**. Si le prototype touche au montage, on le note et on compare deux fois (graphismes seuls, puis tout).

## 2. Ce que je fournis

1. **Planche côte à côte** : les huit images de contrôle (`05_STORYBOARD_PROTOTYPE_S02.md` §4), v6 à gauche, v7 à droite, même instant.
2. **Planches denses** des deux versions (une image toutes les 0,5 s), comme pour les clips 1 à 4.
3. **Les deux vidéos** en aperçu léger, à regarder **sur téléphone, son allumé**, l'une après l'autre.
4. **Mesures automatiques** (tableau §4).
5. **Ma note** sur la grille pondérée, avec ce qui l'explique.

Je ne joins pas d'avis sur le son : je ne l'entends pas. Les points d'écoute sont listés pour toi (§5).

## 3. Comment regarder (ordre conseillé)

1. Regarde **la v7 d'abord**, une fois, sans pause, sans la planche. Note ta première impression en un mot.
2. Puis la v6, une fois.
3. Puis la planche côte à côte.
4. Réponds aux six questions ci-dessous ; c'est ta note qui décide, pas la mienne.

**Les six questions**
1. À 2 s, sais-tu qu'il va se passer quelque chose avec le point ? (oui / non)
2. Le passage JOY → LACK se comprend-il sans lire les sous-titres ? (oui / non)
3. Y a-t-il un moment où tu as trouvé ça « fait par une IA » ou « appli de sous-titres » ? Lequel ?
4. Le plan propre de 14,5 à 25 s est-il un repos ou un creux ennuyeux ?
5. La dernière image répond-elle à la première ? (oui / non)
6. Ta note sur 10.

## 4. Mesures automatiques

Outils existants, aucun nouveau code : `check_pacing_rl.py`, `controles_master.py`, `verifier_transcription.py`, `review/` (planches).

| Mesure | Seuil v7 | v6 (connu) | Pourquoi |
|---|---|---|---|
| Durée | 26,74 s ± 0,05 | 26,74 s | montage identique |
| Sonie intégrée | −14 LUFS ± 1 | −14,3 | même master |
| Crête | ≤ −1 dBTP | conforme | même limiteur |
| Transcription Whisper contre le texte | ≥ 0,98 | 0,986 | les sous-titres n'ont pas bougé |
| Visage à l'écran | ≥ 85 % du temps | à mesurer (les feuilles retirent le visage 18 à 36 % du temps selon le clip) | règle de la direction |
| Sons d'effets | 6 | 9 | un son de signature |
| Plans propres ≥ 2,5 s | au moins 2 | 0 | règle de repos |
| Objets graphiques différents | 1 (le point) + 1 mot | 8 émojis + 2 feuilles | un seul fil rouge |
| Rythme (contrôle existant) | à lire, **pas un seuil** | 101 évén./min | la v7 baissera ce chiffre : c'est voulu (moins d'effets, plus de sens). Si le contrôle échoue, on le note, on n'ajoute pas d'effet pour le faire passer |

Le chiffre de visage de la v6 pour le clip 2 sera mesuré sur sa planche dense avant la comparaison ; je ne l'ai pas encore.

## 5. Points d'écoute (pour toi)

- Le tic à 1,33 s est-il audible sans couvrir « like » ?
- Le tic grave à 6,27 s se distingue-t-il du tic normal ?
- Le silence à 13,5 s (le pouce qui monte sans son) se remarque-t-il ?
- La note de fin à 25,9 s n'est-elle pas trop faible (problème déjà eu au clip 4) ?
- Toujours ouverts depuis la v6 : « stronger » ou « stranger » ; « is » ou « it's » à 12,5 s.

## 6. Grille et décision

Même grille que `03_NOTATION.md` : direction 20 %, motion 20 %, accroche et récit 20 %, montage et rythme 15 %, cohérence 10 %, son 10 %, originalité 5 %.

| Résultat | Décision |
|---|---|
| Ta note ≥ 8,5 | la direction est validée : clips 3 et 4 refaits, puis 1, puis 5 à 9 |
| 7,5 à 8,4 | on corrige le prototype (un tour), on recompare ; on ne lance pas les autres clips |
| < 7,5 | la direction ne tient pas sur l'écran : retour à la fiche, pas de deuxième tour de code avant d'avoir compris pourquoi |
| Réponse « fait par une IA » à la question 3 | quelle que soit la note : on reprend ce moment précis avant tout le reste |

**Ce qui ne se fait jamais pendant la comparaison :** remplacer `s02_master.mp4`, modifier la carte `s02.yaml` d'origine, publier quoi que ce soit.

## 7. Après le clip 2

Pour chaque clip refait : même protocole, huit images de contrôle tirées de sa fiche (les révélations et la première et la dernière image), mêmes mesures. Les clips 5 à 9 n'ont pas de « avant » rendu : on compare la fiche v6 et le rendu v7 seulement sur la grille.

## 8. Constat du 12 nov. 2026, après le rendu du prototype

Mesures réelles (détail : `RAPPORT_v4.md` §5). Deux lignes du tableau du §4 étaient fausses dans ma prévision :
- **Rythme** : je prévoyais qu'il baisserait. Il monte : 109,9 événements par minute contre 101 en v6, 13 grands changements contre 11, sans échec.
- **Plans propres de plus de 2,5 s** : 1 (14,4 → 20,8 s) au lieu des 2 prévus, parce que le point reste visible de 20,8 à 25,0 s.
Les autres seuils sont tenus : durée, montage identique, sonie, sous-titres (0,986), visage à l'écran (100 % contre 81,5 %), sons (7 contre 9).
