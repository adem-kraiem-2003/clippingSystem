"""Textes de publication des clips « Let Him Mansplain » (ClipLaunch) : PUBLISH_LHM.md et SUIVI_LHM.csv.

Règles du brief appliquées et contrôlées (python tools/publish_lhm.py --check) :
  - le tag @lethimmansplain est dans la PREMIÈRE ligne de chaque légende TikTok / Instagram et de chaque description YouTube
    (pas obligatoire dans le titre YouTube) ;
  - hashtags permis (exemples du brief : « #lethimmansplain #hottakes #podcast ») : 3 au plus, toujours #lethimmansplain ;
  - textes fidèles au contenu : une opinion est attribuée à la personne qui la dit, aucun faux contexte ni appât ;
  - pas d'allure de publicité, aucun lien, pas de promesse que la vidéo ne tient pas.
Usage : python tools/publish_lhm.py            écrit PUBLISH_LHM.md et SUIVI_LHM.csv
        python tools/publish_lhm.py --check    contrôle seulement"""
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINALS = ROOT / "finals_lhm"
HANDLE = "@lethimmansplain"
TITLE_MAX, TIKTOK_MAX, INSTAGRAM_MAX, HASHTAGS_MAX = 100, 4000, 2200, 3
BAIT = ("you won't believe", "shocking", "exposed", "gone wrong", "must watch", "destroyed", "goes viral", "secret they")
SUITE = "Full episode on " + HANDLE

# (id, thème, titre YouTube, 1re ligne de la légende [tag compris], 2e ligne, 2 hashtags, mots-clés YouTube)
CLIPS = [
    ("01a", "Conseils de couple", "Do you want a solution or just someone to listen?",
     "Solution or just listen? " + HANDLE, "James's rule before he gives anyone relationship advice 👇",
     ("#datingadvice", "#podcast"), ["relationship advice", "communication in dating", "James", "Lily Kate"]),
    ("01b", "Conseils de couple", "Write down the man you want, then flip the page",
     "Lily Kate's exercise for single women ✍️ " + HANDLE, "Would you try it? 👇",
     ("#datingadvice", "#faith"), ["dating exercise", "single women advice", "Lily Kate", "what do I want in a man"]),
    ("01c", "Conseils de couple", "The gas station test: what small gestures reveal",
     "The gas station test ⛽ " + HANDLE, "James on what the small things say about a person 👇",
     ("#datingadvice", "#relationships"), ["dating test", "red flags green flags", "James", "small gestures"]),
    ("01d", "Pourquoi tant de célibataires", "Why are so many women single? James answers",
     "Why are so many women single? James gives his answer " + HANDLE, "Agree or disagree? 👇",
     ("#debate", "#podcast"), ["why women are single", "modern dating", "dating podcast", "James"]),
    ("01e", "Humour et répliques", "\"You're never going to find another woman like me, honey\"",
     "\"You're never going to find another woman like me, honey\" 😅 " + HANDLE, "Lily Kate on the 'I'm one of a kind' mindset. Relatable or too harsh? 👇",
     ("#hottakes", "#podcast"), ["Lily Kate", "modern dating", "dating mindset", "funny dating"]),
    ("01f", "Pourquoi tant de célibataires", "The 'top 5%' dating theory: Lily Kate and James weigh in",
     "The 'top 5%' dating theory " + HANDLE, "Lily Kate and James on who gets the attention 👇",
     ("#dating", "#podcast"), ["top 5 percent men", "hypergamy", "dating theory", "Lily Kate"]),
    ("01g", "Argent et carrière", "Does a woman's salary matter to the man she dates?",
     "Does her salary matter to him? " + HANDLE, "James's honest answer 👇",
     ("#dating", "#debate"), ["woman salary dating", "career and marriage", "James", "dating and money"]),
    ("01h", "Rôles et initiative", "Country dancing and dating: the only places men still lead?",
     "Who should lead in dating? " + HANDLE, "Lily Kate makes her case 👇",
     ("#relationships", "#hottakes"), ["who should lead in dating", "chivalry", "Lily Kate", "dating roles"]),
    ("01i", "Vie à deux", "Nobody sees the hard part before the nice life",
     "Nobody sees the hard part " + HANDLE, "James and Lily Kate on the 'chaos season' before a stable life 👇",
     ("#marriage", "#podcast"), ["hard work and relationships", "building a life", "James", "Lily Kate"]),
    ("01j", "Vie à deux", "We only see couples' highlights, not the work behind them",
     "You only see their highlights " + HANDLE, "James on the part of love nobody posts 👇",
     ("#marriage", "#relationships"), ["social media relationships", "real love", "forgiveness in marriage", "James"]),
    ("01k1", "Théorie « useless woman »", "Lily Kate explains the 'useless woman' dating theory (Part 1)",
     "The 'useless woman' theory, explained " + HANDLE, "Part 1 of 2 👇",
     ("#hottakes", "#datingadvice"), ["useless woman theory", "dating advice for women", "Lily Kate", "dating trend"]),
    ("01k2", "Théorie « useless woman »", "Why the 'useless woman' theory might work (Part 2)",
     "Why the 'useless woman' theory might work " + HANDLE, "Part 2 of 2. Agree or disagree? 👇",
     ("#hottakes", "#debate"), ["useless woman theory", "reciprocation in relationships", "Lily Kate", "dating trend"]),
    ("01l", "Conseils de couple", "How James tells if a man will follow through: passion vs execution",
     "Passion or execution? " + HANDLE, "How James tells if a man will actually follow through 👇",
     ("#datingadvice", "#podcast"), ["passion vs execution", "how to choose a partner", "James", "Lily Kate"]),
    ("01m", "Communication", "Is the art of conversation disappearing? Lily Kate and James weigh in",
     "Is the art of conversation disappearing? " + HANDLE, "\"They don't know the word ineffable, but they do know the term brain rot.\" 😬 Agree?",
     ("#debate", "#podcast"), ["art of conversation", "communication in dating", "brain rot", "Lily Kate"]),
    ("01n", "Humour et répliques", "'Dating is now fast fashion'",
     "Is dating now fast fashion? 👗 " + HANDLE, "James explains the comparison 👇",
     ("#dating", "#hottakes"), ["fast fashion dating", "modern dating culture", "dating apps", "James"]),
    ("01o", "Foi et féminité", "Lily Kate: \"Fight radical feminism with radical femininity\"",
     "\"Fight radical feminism with radical femininity\" " + HANDLE, "Lily Kate's take. Agree or disagree? 👇",
     ("#faith", "#debate"), ["radical femininity", "femininity and masculinity", "Lily Kate", "faith and dating"]),
    ("01p", "Communication", "Is therapy speak making us talk more and do less?",
     "Therapy speak: helpful or just talk? " + HANDLE, "Lily Kate's take 👇",
     ("#hottakes", "#podcast"), ["therapy speak", "self help", "Lily Kate", "talking vs doing"]),
    ("01q", "Conseils de couple", "Do you date like it's a business? James on practical dating",
     "Do you approach dating like a business? " + HANDLE, "James's answer 👇",
     ("#dating", "#datingadvice"), ["dating like a business", "ghosting", "practical dating", "James"]),
    ("01r", "Foi et féminité", "Want to marry a man like Charlie? Lily Kate says be like Erica",
     "\"You have to be like Erica\" " + HANDLE, "Lily Kate explains what she means 👇",
     ("#faith", "#marriage"), ["feminine woman", "marriage advice", "Lily Kate", "faith and marriage"]),
]


def final_id(clip_id: str) -> str:
    """Version à publier : la plus récente rendue (« <id>3 » alignement forcé du 3 nov., « <id>2 » audit du 2 nov., sinon la version 1)."""
    return next((f"{clip_id}{v}" for v in "32" if (FINALS / f"lhm_{clip_id}{v}_master.mp4").is_file()), clip_id)


def seconds(clip_id: str):
    master = FINALS / f"lhm_{final_id(clip_id)}_master.mp4"
    if not master.is_file():
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(master)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def hashtags(tags: tuple) -> str:
    return " ".join(("#lethimmansplain",) + tags)


def caption(c: tuple) -> str:
    return f"{c[3]}\n{c[4]}\n{hashtags(c[5])}"


def description(c: tuple) -> str:
    first, second = c[3].replace(" " + HANDLE, "").strip(), c[4].replace(" 👇", "").strip()
    return f"{SUITE}\n{first}{'.' if first[-1].isalnum() else ''} {second}\n{hashtags(c[5])}"


def check() -> list:
    problems = []
    seen = set()
    for c in CLIPS:
        cid, title = c[0], c[2]
        if cid in seen:
            problems.append(f"{cid} : identifiant en double")
        seen.add(cid)
        if len(title) > TITLE_MAX:
            problems.append(f"{cid} : titre de {len(title)} caractères (maximum {TITLE_MAX})")
        for kind, text, limit in (("légende", caption(c), INSTAGRAM_MAX), ("description", description(c), TIKTOK_MAX)):
            first = text.splitlines()[0]
            if HANDLE not in first:
                problems.append(f"{cid} : {kind} sans {HANDLE} en première ligne")
            tags = re.findall(r"#\w+", text)
            if len(tags) > HASHTAGS_MAX or "#lethimmansplain" not in tags:
                problems.append(f"{cid} : {kind} avec {len(tags)} hashtags (3 au plus, #lethimmansplain obligatoire)")
            if len(text) > limit or "http" in text:
                problems.append(f"{cid} : {kind} trop longue ou avec un lien")
        if any(word in f"{title} {caption(c)}".lower() for word in BAIT):
            problems.append(f"{cid} : formule d'appât dans le texte")
        if len(c[6]) > 15:
            problems.append(f"{cid} : plus de 15 mots-clés")
    return problems


def fence(text: str) -> str:
    return f"```\n{text}\n```"


def markdown() -> str:
    lines = ["# Publication : Let Him Mansplain (ClipLaunch)", "",
             "Épisode 1 : « Why Good Men Are DONE With Modern Dating » (Lily Kate et James). 19 clips, du plus fort au plus calme. "
             "Fichiers en version 2 (« lhm_<id>2 », audit qualité du 2 nov.) quand elle est rendue.",
             "", "## Règles du brief", "",
             f"- `{HANDLE}` dans la **première ligne** de chaque légende ou description (TikTok, Instagram, YouTube) ; pas obligatoire dans le titre YouTube.",
             "- Hashtags permis : `#lethimmansplain` + 2 au plus, comme dans les exemples du brief.",
             "- Textes fidèles au clip, aucun appât ni faux contexte ; une opinion est attribuée à la personne qui la dit.",
             "- Clip en ligne **30 jours au moins** ; jamais plus de 5 publications d'un clip identique ; pas de boost.",
             "- Audience : 40 % d'Américains au moins (publier en heure américaine, texte en anglais).",
             "- Page dédiée neuve : le **warm-up** du brief doit être terminé avant la première publication (guide Notion à coller).", "",
             "## Les 19 clips", ""]
    for rank, c in enumerate(CLIPS, 1):
        cid = final_id(c[0])
        secs = seconds(c[0])
        lines += [f"### {rank}. lhm_{cid} · {c[1]}",
                  f"- **Fichier** : `finals_lhm/lhm_{cid}_master.mp4`" + (f" ({secs:.0f} s)" if secs else " (à rendre)"),
                  f"- **Miniature** : `clips/lhm_{cid}/thumbnail/lhm_{cid}.png` (à créer)", "",
                  "**Titre YouTube Shorts**", fence(c[2]), "**Description YouTube**", fence(description(c)),
                  "**TikTok et Instagram : légende**", fence(caption(c)),
                  "**Mots-clés YouTube Studio (champ « tags », pas des hashtags)**", fence(", ".join(c[6])), ""]
    return "\n".join(lines)


def write_csv(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["clip", "theme", "titre", "fichier", "secondes", "plateforme", "date_publication", "url", "vues_48h",
                         "retention_3s", "statut"])
        for c in CLIPS:
            secs, cid = seconds(c[0]), final_id(c[0])
            for platform in ("TikTok", "Instagram", "YouTube Shorts"):
                writer.writerow([f"lhm_{cid}", c[1], c[2], f"finals_lhm/lhm_{cid}_master.mp4", f"{secs:.0f}" if secs else "",
                                 platform, "", "", "", "", "à planifier"])


def main() -> int:
    problems = check()
    for p in problems:
        print("  ! " + p)
    if problems:
        return 1
    print(f"textes conformes : {len(CLIPS)} clips")
    if "--check" not in sys.argv:
        (ROOT / "PUBLISH_LHM.md").write_text(markdown(), encoding="utf-8")
        write_csv(ROOT / "SUIVI_LHM.csv")
        print("PUBLISH_LHM.md et SUIVI_LHM.csv écrits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
