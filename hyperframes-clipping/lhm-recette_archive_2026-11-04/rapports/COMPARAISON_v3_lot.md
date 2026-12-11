# Version 3 : les 19 clips (4 nov.)

Sous-titres et coupes recalés sur le son réel (alignement forcé). La version 2 reste intacte : fichiers `<id>2` et sauvegarde en lecture seule.
Rien n'est publié ni commité.

- **Vidéos 720p** : `preview/lhm_<id>3.mp4` (01k1 = `01k13`, 01k2 = `01k23`).
- **Fichiers finaux** : `finals_lhm/lhm_<id>3_master.mp4` (−14,3 à −14,6 LUFS).
- **Planche d'images** : `review/lhm_v3_sheet.jpg`.
- **`PUBLISH_LHM.md` et `SUIVI_LHM.csv`** pointent maintenant vers la version 3 (copies d'avant : `review/v3_logs/`).

## Résultats mesurés

| Mesure | v2 | v3 |
|---|---|---|
| Mots à plus de 0,2 s de la voix (moyenne) | 18,6 % | 0,5 % |
| Pire clip | 47,6 % (01k2) | 1,7 % (01l) |
| Écart médian | 103 ms | 25 ms |
| Typographie | conforme | conforme (empreinte `bbbc970b`, 19 sur 19) |
| Contrôle des sons | 19 sur 19 | 19 sur 19 |
| Note proxy moyenne (plafond 8) | 7,47 | 7,46 |

**Limites de ces chiffres.** L'alignement et la mesure utilisent le même modèle, donc le gain est en partie circulaire. La note proxy ne mesure pas la synchronisation : elle ne pouvait pas monter.
Aucune de ces mesures ne remplace une écoute.

**Décalage restant.** Sur 01d, 01g, 01k1 et 01n, les sous-titres arrivent 50 à 80 ms en avance (90e centile : 128 ms sur 01k1), parce que le montage ajoute une image sur certains passages.
C'est ce qui explique les 6 à 13 % de mots « affichés dans un silence » sur ces clips. Non corrigé : 1 à 2 images d'avance, l'image reste calée sur la voix.

## Défauts de la version 2 corrigés

| Clip | Défaut en v2 | En v3 |
|---|---|---|
| 01d | fin de « sense » rognée de 60 ms | « that makes sense » complet |
| 01f | fin de « restaurant » rognée | mot complet |
| 01g | fin de « makes » rognée | mot complet |
| 01h | « in » retiré du sous-titre alors qu'il est dit | affiché |
| 01i | « for marriage » absent du son | présent dans le son et le sous-titre |
| 01j | le clip s'ouvrait sur la fin de « person » | s'ouvre sur « who has » |
| 01k2 | fin de « getting » rognée ; « okay » et « no » affichés alors qu'ils ne sont pas dans le son du clip | mot complet, mots retirés |
| 01l | ouverture avec « which » en trop au début, « actions » affiché mais absent du son | s'ouvre sur « women », va jusqu'à « actions » |
| 01n | fin de « fashion » rognée | mot complet |

## Sous-titres corrigés d'après le son (à vérifier à l'oreille)

Ces corrections viennent de la lecture du modèle, pas d'une écoute humaine.

| Clip | Moment | Avant | Maintenant | Confiance |
|---|---|---|---|---|
| 01m | vers 4,5 s | aucun sous-titre pendant 1,8 s | « have nothing to say or » | forte, sauf « or » (peut-être « for ») |
| 01l | vers 20 s | « into his no » | « into his own » | forte |
| 01f | vers 7 s | « 100 » | « 100% » (« hundred percent ») | moyenne |
| 01g | deux passages | « 100 » | « 100% » | forte sur le deuxième, moyenne sur le premier |
| 01q | vers 21 s | « about it » | « about that » | moyenne |

**Doute non corrigé.** Fin de 01q : le modèle ne retrouve pas clairement « love isn't practical ». J'ai gardé le texte de Whisper.

## Autres points

- **Sons de fin** : ceux de la v2, sauf 01q qui gagne un tintement.
- **Nombre de sons** : 01m passe de 4 à 5 (étiquette de nom) et 01q de 5 à 6. Toujours 6 au maximum.
- **Faah** : conservé sur 01d et 01e.
- **Bégaiements** : le son garde quelques répétitions naturelles non sous-titrées (« don't don't » dans 01a, « that's that's » dans 01i).
- **Alertes restantes** : `review/v3_logs/check_v3.txt`. J'ai relu celles qui étaient nouvelles par rapport à la v2 avant les corrections : elles viennent surtout de mots courts ou de voix douces mal lus par le modèle. Elles ne prouvent ni un défaut, ni son absence.
