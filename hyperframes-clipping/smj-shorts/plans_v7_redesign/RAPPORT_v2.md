# Rapport v2 : refonte créative v7, deuxième passe

12 nov. 2026. Suite de `RAPPORT.md` (gardé tel quel). Même règle : **aucune modification du code, des pipelines, des vidéos ni des fichiers existants** ; tout est en Markdown, dans `smj-shorts/plans_v7_redesign/`. Rien n'a été rendu.

## 1. Fichiers analysés (en plus de la première passe)

| Fichier | Pour quoi |
|---|---|
| `plans_v7_redesign/fiches/02_bouton_like.md`, `08`, `09`, `10` | relecture avant le storyboard |
| `plans_v7_redesign/02_DIRECTION_VISUELLE.md`, `03_NOTATION.md`, `RAPPORT.md` | cohérence |
| `motion-library/CATALOGUE_REFERENCES.md` | base du catalogue v2 |
| `review/verif_s02/s02_master_words.json` | temps des mots du clip 2 (lecture seule) |
| `finals/s02_master.mp4` | cadence et nombre d'images (lecture des métadonnées seulement) |
| Prompt Motion, 8 vidéos | deuxième passe de recherche |

## 2. Fichiers Markdown créés

Aucun fichier existant n'a été modifié.

| Fichier | Contenu |
|---|---|
| `04_REFERENCES_COMPLEMENT.md` | R58 à R65 : analyse, classement, six propositions de règles (D1 à D6), liste négative complétée |
| `bibliotheque/CATALOGUE_REFERENCES_v2.md` | copie intégrale du catalogue (R01 à R37 inchangées) + R38 à R65 + liste négative cumulée. L'original dans `motion-library/` n'est pas touché |
| `05_STORYBOARD_PROTOTYPE_S02.md` | le clip 2 image par image (30 images/s) : objets, couches, images clés, courbes, sons, huit images de contrôle, écarts réglés |
| `06_PROTOCOLE_COMPARAISON.md` | comment juger le prototype : ce qui est comparé, ordre de visionnage, six questions, mesures et seuils, points d'écoute, règle de décision |
| `RAPPORT_v2.md` | ce rapport |

## 3. Améliorations apportées

1. **Le storyboard a trouvé trois défauts dans la fiche du clip 2**, qui auraient coûté un rendu :
   - LACK n'était lisible que **0,2 s** ; il est maintenant tenu 0,85 s, à travers la coupe ;
   - le cartouche de nom tombait pendant LACK (trois choses à lire) ; il est décalé de 0,8 s ;
   - l'épaisseur de l'anneau différait entre la direction (5 px) et la fiche (14 px) ; elle devient proportionnelle (12 % du diamètre).
2. **Une règle de transformation** (D1, tirée de R58) : le point ne change jamais de remplissage et d'ouverture en même temps. C'est ce qui sépare un morphing net d'un morphing « effet ».
3. **Une signature de série** (D5, tirée de R60) : le point final, même taille, même place, dans neuf clips sur dix ; le clip 2 en est l'exception voulue (il finit sur l'anneau vide).
4. **Une entrée de plus, bornée** (D3) : le flou horizontal, réservé au mot qui en remplace un autre (clips 9 et 10).
5. **Un filet qui réagit** (D4, tiré de R61) pour montrer l'irrégularité des récompenses au clip 7.
6. **Un contrôle négatif « appli de sous-titres »** (D6, tiré de R64) : pas de pilule, pas de dégradé, jamais deux rouges à la fois.
7. **Une règle de décision** pour le prototype : la note fixe la suite ; une réponse « ça fait IA » prime sur la note.

## 4. Références et animations étudiées

- **Prompt Motion, deuxième passe** : 8 vidéos en 12 images avec leur prompt, catégories Shapes, Phone, Code, Particles, Music : demonugc et twoclipping (morphing d'un objet unique, R58), gizakdag (Overthinking, R59), jhylee95 (Supademo, R60), rneayan (oscilloscope, R61), johnsavage-ai (showreel de code, R62), blue-clarity (Motion is all timing, R63), gautam-mer1 (appli de sous-titres, R64).
- **Adoptées** : R58 (principe), R60, R61 (clip 7). **Repères** : R59, R62. **Réserve** : R63. **À éviter** : R64 et les parties collage, particules et lueur de R59, R62, R63.
- **Total cumulé** : R01 à R65, rien supprimé.
- **Limite inchangée** : vidéos générées par IA ; principes seulement ; aucune image reprise ; aucun son entendu.

## 5. Recommandations pour la suite

**Ce qui demande du code (non fait).** Inchangé depuis `RAPPORT.md` §5, avec deux précisions :
- le point du clip 2 a besoin de **trois états** (plein, anneau, anneau ouvert) et d'une épaisseur proportionnelle ;
- l'entrée « remplacement » (D3) et le filet réactif (D4) ne servent qu'aux clips 7, 9 et 10 : à coder plus tard, pas pour le prototype.

**Tes décisions, dans l'ordre :**
1. Valider la direction (`02_DIRECTION_VISUELLE.md`) et les six propositions D1 à D6 (`04_REFERENCES_COMPLEMENT.md` §3).
2. Valider les six écarts réglés par le storyboard (`05_STORYBOARD_PROTOTYPE_S02.md` §5), surtout LACK tenu 0,85 s et le cartouche décalé.
3. Dire si la piste R59 (mots en orbite) t'intéresse pour le clip 5 ; elle demande des mots qu'AJ ne dit pas, donc je ne l'ai pas mise dans la fiche.
4. **Lever la règle « aucun code » pour le prototype du clip 2 seulement**, rendu dans un nouveau fichier, sans toucher `s02_master.mp4` ni la carte d'origine. Sans ça, je ne peux pas aller plus loin que ces documents.
5. Remplacer ou non `motion-library/CATALOGUE_REFERENCES.md` par la version 2.

**Toujours en attente, hors refonte** : logos des micros, réponses des organisateurs (contenu « AI-generated », promotion payante), points d'écoute des clips 2 à 4.
