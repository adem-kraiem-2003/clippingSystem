# Modèle de fiche de production Style 2

À copier pour chaque nouveau clip Style 2. Une fiche est prête quand Sonnet peut monter le clip **sans décider d'aucun choix artistique** : tout ce qui se voit et s'entend est écrit ici.

## En-tête du clip

| | |
|---|---|
| Clip | numéro, titre de travail, identifiant Style 2 (`sNNs2`) |
| Carte de départ | carte existante dont on garde **le montage à l'identique** (`source`, `retirer`, `ouverture`, `tenir`, `queue`) |
| Nouvelle carte | `cartes/sNN_s2.yaml`, histoire `dossier_sNN` |
| Durée | durée du montage (inchangée) |
| Structure | les six temps (accroche, mise en place, montée, pause, révélation, clôture) avec leurs instants |
| Mondes utilisés | trois au plus parmi Studio, Dossier, Écran, Réel |
| Transitions du clip | quatre types au plus, chacun avec son sens |
| Image signature | l'image qui sert de couverture et que la fin rappelle |
| Pièces à construire | liste des pièces P1 à P12 (voir `CREATIVE_DIRECTION_STYLE_2.md` §5) |
| Images à acquérir | tableau : code, quoi chercher (mots exacts), où, licence, critères de refus, repli |
| Sons | tableau : instant, fichier existant, niveau |
| Décisions à valider | ce que l'humain doit trancher avant le montage |

## Une séquence

```
### Sn · début → fin s · rôle dans la structure

| Champ | Contenu |
|---|---|
| 1. Timestamp | montage a,aa-b,bb s ; source x,x-y,y s ; mots-ancres avec leur instant |
| 2. Paroles | « mots exacts, tels que montés » |
| 3. Objectif narratif | ce que le spectateur doit comprendre à la fin de la séquence |
| 4. Émotion | une émotion, pas trois |
| 5. Visuel principal | monde + ce qui occupe le cadre |
| 6. Image illustrative | code de l'image (ex. A2) ou « aucune » |
| 7. Source ou recherche | où et comment la trouver (requête exacte, filtres, critères de refus) |
| 8. Motion graphic | pièce Pn : apparence (tailles, couleurs, police), mouvement, fonction |
| 9. Référence | Rnn ou campagne, et ce qu'on lui prend |
| 10. Caméra | studio : réglage de carte ; insert : poussée en %, durée |
| 11. Transitions | entrée / sortie, durée, instant exact |
| 12. Sons | instant → fichier, niveau sous la voix |
| 13. Timing | chaque animation : instant de départ, durée, courbe |
| 14. Composition | positions en px (cadre 1080 × 1920), plans (fond, milieu, avant), sous-titres affichés ou masqués |
| 15. Justification | pourquoi ce choix sert la phrase ; pourquoi pas autre chose |
```

## Règles d'écriture

- Les instants viennent de l'alignement forcé du montage (`scripts_session/mots_montes.py` ou `temps_montes.py`), jamais de Whisper.
- Un effet démarre sur son mot (au plus 40 ms avant), jamais avant.
- Une image à trouver est décrite par une requête exacte, une source, une licence et des **critères de refus** (logo visible, écran lisible, enfant en détresse, filigrane).
- Chaque image a un **repli** sans image réelle, pour que le montage ne bloque jamais sur une recherche.
- Aucune phrase, aucun chiffre, aucun nom affiché qui ne soit dit dans le clip.
