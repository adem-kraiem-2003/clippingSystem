from pathlib import Path

skill = Path(r"C:/Users/Gigabyte/.claude/skills/choisir-motion/SKILL.md")
text = skill.read_text(encoding="utf-8")

text = text.replace(
    "**L'idée centrale :** une motion doit avoir un travail à faire. Si elle ne rend pas le propos plus clair ou plus fort, "
    "le bon choix est de ne rien mettre. « Rien » est une décision normale, souvent la meilleure, surtout sur un podcast où "
    "le visage et la voix portent déjà le clip.",
    "**L'idée centrale :** un clip ne doit jamais être ennuyeux, et chaque motion doit servir le propos. Les deux vont ensemble : "
    "le mouvement sans raison finit par ennuyer aussi. L'utilisateur a noté mes montages 4/10 pour manque de rythme et de vie : "
    "« rien » n'est plus le choix par défaut. Il reste juste sur un moment grave, ou quand la campagne l'impose.\n\n"
    "**Le livrable de base est une carte mot à mot** : chaque mot ou phrase du clip avec son animation explicative, son motion "
    "graphique, son image IA si utile, sa caméra, son son et sa raison.",
)

text = text.replace(
    "- **Une seule grande motion par clip** en général. Deux si le clip dépasse 45 s et que les moments sont vraiment différents.\n",
    "- **Une seule motion lourde à la fois**, mais plusieurs par clip si le propos les porte.\n",
)
text = text.replace(
    "- **Pas de limite fixe de cadence** : les sources se contredisent (toutes les 2-3 s, ou toutes les 15-30 s). Suis le contenu, "
    "et la règle du projet s'il en a une.\n",
    "- **Règle anti-ennui** (sauf campagne qui l'interdit) : le moment le plus fort dans la première seconde, un événement visuel "
    "toutes les 1,5 s environ et jamais plus de 2 s sans rien de nouveau, un grand changement toutes les 4 s au plus, aucune pause "
    "de plus de 0,2 s sauf vraie réaction, aucun cadre inchangé plus de 3 s, jamais deux fois de suite la même animation, "
    "intensité qui monte vers la chute. Vérifier avec le contrôle du projet (`check_pacing_rl.py` sur Raw Law).\n",
)
text = text.replace(
    "- Remplir chaque passage pour paraître complet.\n",
    "- Laisser un passage vide par prudence : c'est ce qui a donné des clips ennuyeux.\n"
    "- Ajouter un mouvement qui ne dit rien : il faut toujours pouvoir écrire sa raison dans la carte.\n",
)
skill.write_text(text, encoding="utf-8")

report = Path(r"D:/clippingsystem/hyperframes-clipping/motion-library/RAPPORT_2026-11-05.md")
body = report.read_text(encoding="utf-8")
if "## Correction du 6 nov." not in body:
    body += (
        "\n## Correction du 6 nov.\n\n"
        "L'utilisateur a noté les montages 4/10, faute de rythme et de vie. Ce rapport se trompait de priorité : il mesurait le cadrage "
        "et recommandait la sobriété (« rien » souvent, peu d'effets). Le cadrage reste utile, mais il ne suffit pas.\n\n"
        "La nouvelle base est la carte mot à mot par clip et la règle « jamais ennuyeux », consignées dans la skill `choisir-motion`. "
        "Les références sobres du catalogue (R06, R09) ne sont plus des modèles pour cet utilisateur.\n"
    )
    report.write_text(body, encoding="utf-8")

print("nouvelle idée centrale :", "carte mot à mot" in text, "| règle anti-ennui :", "Règle anti-ennui" in text, "| piège :", "Laisser un passage vide" in text)
