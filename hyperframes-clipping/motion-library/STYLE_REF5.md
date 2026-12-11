# Fiche de style : Ref 5 (eightsenses.media, deuxième reel : « Claude can't edit. It's garbage. »)

Source : fichier fourni par l'utilisateur le 8 nov. 2026, `Video by eightsenses.media.mp4`, 10,0 s, 1080x1920, copié dans [source_eightsenses2.mp4](evidence/refs/37_ref5_eightsenses2/source_eightsenses2.mp4). C'est un autre reel du même compte que la Ref 2 (7,8 s).
Preuves : [planche de la page entière](evidence/refs/37_ref5_eightsenses2/sheet_001.jpg), [vidéo montée seule, 0 à 5 s](evidence/refs/37_ref5_eightsenses2/inner/sheet_001.jpg), [5 à 10 s](evidence/refs/37_ref5_eightsenses2/inner/sheet_018.jpg), [image pleine résolution](evidence/refs/37_ref5_eightsenses2/full_2.4.png).
Ce que c'est : une fausse conversation où une IA monte une vidéo brute « dans mon style » (étiquette `motion-story`). La liste de ce qu'elle a fait est la recette du style : **Cut the pauses, Room graded, Word behind the head, Captions on words, Infographics, Sound.** Ce qu'il faut regarder : la vidéo montée en bas à gauche.

## Ce qui se passe, seconde par seconde

| Temps | Ce qu'on voit |
|---|---|
| 0,0 | Une **règle circulaire** (cadran gradué fin, avec des points de repère) entoure la personne. Sous les mains : « IT FEELS LIKE EVERY NEW WEEK » en petites capitales blanches |
| 0,3 | Une **puce de verre** avec icône calendrier, « Every week », penchée de quelques degrés, apparaît à gauche du visage |
| 0,3-1,5 | Un **secteur de radar** translucide balaie le cadran, un premier passage de 0,3 à 1,5 s, un second de 3,0 à 4,2 s |
| 1,2 | **« NEW WEEK » en capitales condensées chromées** derrière la tête, avec un trait de lumière cyan qui traverse le mot (1,5 à 1,8 s) |
| 0,0-2,4 | Une **infographie calendrier** en verre strié (« 2025, Every new week », M T W T F S S, quatre semaines de points). **Un trait cyan barre une semaine à la fois**, calé sur les mots (1,5 / 1,8 / 2,1 s) |
| 2,4 | La ligne devient « IN 2025 IS A NEW LIFE », mot après mot |
| 2,7 | Deuxième puce, à droite : « ★ 2025 » |
| 4,5 | **Tampon « NEW LIFE »** (cadre arrondi au contour irrégulier, penché) qui claque sur le calendrier |
| 5,1-5,4 | La caméra avance sur la personne, le mot chromé s'estompe, le fond s'assombrit |
| 5,7-7,5 | **Scène écran en perspective** sur panneau strié : maquette de page web avec « Like, we're starting » en serif italique fin et **« FROM SCRATCH » en condensé chromé**, frise de nœuds (New AI tool, Hiring more people, New strategy, 10 years of content), tuile « 10 YEARS », vignettes « Watch her take ». La caméra bascule et s'éloigne en 3D |
| 7,8-8,1 | « Watch her take » en serif italique sort par le haut. À 8,1 s, un **titre vert-jaune rogné entre par le bas** (« W AI TOO… ») : c'est le pont vers la scène suivante |
| 8,4-9,6 | Panneau strié sombre avec une diagonale de lumière : « THERE IS THIS NEW » en petites capitales, **« AI TOOL » en condensé chromé** au centre. **Un point cyan** sous le mot devient une **puce « Integrating »** (icône fusée) reliée par un trait |

## Les règles du style

1. **Le mot chromé derrière la tête** et le **panneau strié avec diagonale** sont les mêmes que la Ref 2 : cette recette est confirmée, pas nouvelle.
2. **Un décor graphique tourne derrière la personne** : cadran gradué et secteur de radar. Il donne du mouvement quand on parle de temps, de cycle ou de répétition.
3. **L'infographie est un objet réel** (un calendrier) et ses lignes se barrent une par une sur les mots. Elle montre le passage du temps sans le dire.
4. **Un tampon conclut** : un mot-verdict, penché, au contour abîmé, qui tombe sur l'infographie.
5. **Les puces de verre sont penchées** de quelques degrés et entrent chacune sur son mot, de chaque côté du visage.
6. **Une scène « écran »** (maquette d'interface en 3D) remplace la personne pour parler d'étapes ou d'un outil. La caméra la traverse au lieu de la couper.
7. **Un titre coloré rogné entre par le bas** pour relier deux scènes.
8. **Le point lumineux se transforme** en puce de statut, au lieu de disparaître.
9. **Cadence** : un changement visible toutes les 0,3 à 0,9 s.

Couleurs relevées : cyan clair du trait `#ABDDEC`, fond sombre bleu-noir, verre gris-bleu, titre vert-jaune (lime) sur fond sombre.

## Ce qu'on a déjà, ce qui manque

| Élément | État chez nous |
|---|---|
| Mot chromé condensé derrière la tête, avec trait de lumière | existe : `hybrid_rl.chrome_word` |
| Panneau strié avec diagonale | existe : `hybrid_rl.ribbed` |
| Puces de verre, carte de verre, point lumineux | existent : `chips`, `glass_card`, `lead_dot` |
| Tampon | existe : style `tampon` de `variete_rl` (contour abîmé et rotation déjà là) |
| Cadran gradué avec secteur de radar | à construire : effet « HUD » derrière la tête, CSS (cercle à graduations, secteur en `conic-gradient`), coût S à M |
| Infographie calendrier avec lignes qui se barrent | à construire : une scène de plus dans `drawings_rl.py`, coût M |
| Puces penchées de quelques degrés | réglage de `chips`, coût S |
| Scène écran en perspective, la caméra s'éloigne | à construire : maquette en CSS 3D (`rotateX`, `perspective`), coût L |
| Titre coloré rogné qui entre par le bas | variante de `chrome_word` (teinte lime, entrée par le bas), coût S |
| Point qui devient une puce de statut | à construire autour de `lead_dot`, coût S |

Ne rien construire avant qu'un clip le demande : voir [STYLE_MIXTE.md](STYLE_MIXTE.md), section « Réserve de techniques ».
