# Vérification du rapport `docs/CAMPAIGN_4_ANALYSIS_REPORT.md` (7 nov. 2026)

Chaque point du rapport a été remesuré sur les fichiers réels : plans de son `review/sfx/<clip>.txt`, `events.json`, détecteur de visage YuNet de `check_zones_rl.py`.

## Ce que le rapport voit juste

| Point | Mesure réelle | Suite |
|---|---|---|
| Trous sonores de plus de 4 s | Présents dans les 10 clips : `f02` sans son de 1,5 à 12,2 s, `f07` de 2,0 à 9,5 s, `f08` de 24,2 à 31,5 s | Règle ajoutée : un accent discret au plus toutes les 4 s, posé sur le début de ligne le plus fort |
| Fin sans signature sonore | `f06` et `f08` n'ont pas de son de fin : le tintement tombait trop près de la fin et le planificateur le retirait | Le son de fin se cale désormais 1,3 s avant la fin |
| MONEY de `a14m` trop bref | Fenêtre de 0,55 s, dont 0,3 s de montée | Un mot chromé de moins de 1 s apparaît d'un coup, sans montée |

## Ce que le rapport mesure mal

| Affirmation | Réalité |
|---|---|
| Visages trop petits sur `f02` (14,5 %) et `f03` (16,5 %) | Avec YuNet, la médiane est de 28,2 % sur `f02` et 26,5 % sur `f03`, dans la série (25-29 %). Le rapport a utilisé haar, qui rate les profils. Pas de changement de cadre. |
| « PRACTICED » et « ANTS » trop courts | PRACTICED reste 3,5 s et ANTS 3 s. Seul MONEY de `a14m` était court. |
| « Gros mots restés hors légendes » | Faux : ils sont dans les sous-titres. C'est toujours une décision à prendre. |
| Échec du contrôle sur `f03` à 17-21 s | Déjà corrigé par le zoom sur mercredi : le contrôle passe. |
| « HUGE SCAN », « chrome axios », « sac vert », « pluie de billets à 23 s demandée » | N'existent pas dans les clips ni dans tes demandes. |

## Ce que le rapport ne voit pas

- **Logo et tête :** le contrôle de zone mesure la boîte de tête entière (visage, cheveux, arrière du crâne de profil). Elle effleure le logo pendant 0,25 à 0,75 s dans 5 clips (`a14m` à 2,6-3,1 s, `f04` à 8,4-8,9 s, `f06` à 28,9-29,4 s, `f02` à 3,9 s, `f07` à 4,4 s). **Le visage lui-même ne touche jamais le logo : 0 px² dans les dix clips**, mesuré sur la boîte du détecteur. Ce ne sont que des cheveux qui passent sous le coin du logo. Le brief demande de laisser le logo à l'écart des visages : c'est respecté. (Une première version de cet avis disait le contraire, c'était une erreur de lecture du contrôle.)

## Prototype

`f02` refait avec les règles ci-dessus : 15 sons au lieu de 10, plus long silence ramené de 10,7 s à 4,2 s, son de fin à 28,0 s.
Ancienne version gardée : `finals/f02_v2_avant_rapport.mp4`. À valider à l'oreille avant de l'étendre aux 9 autres clips.
