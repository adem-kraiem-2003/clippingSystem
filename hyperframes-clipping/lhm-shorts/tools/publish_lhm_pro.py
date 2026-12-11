"""Dossier de publication LHM : vidéos finales + titres, descriptions et tags par plateforme (4 nov. 2026).

Écrit D:\\hyperframes-clipping\\LHM_PUBLICATION_episode_01\\ : les vidéos (copie exacte des masters), PUBLICATION.md et PUBLICATION.csv.

Méthode :
  - tags YouTube pris dans les mots-clés mesurés par vidIQ (US, 4 nov.) : KEYWORDS donne le score « overall » ;
  - une légende Instagram : première ligne de 125 caractères au plus avec le tag du brief, mots cherchés dans le texte, une seule demande,
    hashtags sur une ligne (Instagram en accepte 5 au plus depuis déc. 2025) ;
  - brief LHM : @lethimmansplain en première ligne, #lethimmansplain, pas de lien, pas d'appât, opinions attribuées à la personne qui parle.
Usage : python -X utf8 tools/publish_lhm_pro.py"""
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINALS = ROOT / "finals_lhm"
OUT = ROOT.parent / "LHM_PUBLICATION_episode_01"
LINTER = Path.home() / ".claude" / "skills" / "ig-caption" / "caption.py"
HANDLE = "@lethimmansplain"
VISIBLE_MAX, HASHTAGS_MAX, TAGS_CHARS_MAX, TITLE_MAX = 125, 5, 500, 100
BAIT = ("you won't believe", "shocking", "exposed", "gone wrong", "must watch", "destroyed", "goes viral", "secret they", "#fyp", "#viral")

KEYWORDS = {
    "let him mansplain": 68, "relationship advice": 67, "relationships": 64, "dating psychology": 63, "young marriage": 63,
    "relationship advice for women": 63, "relationship advice for men": 63, "dating advice": 62, "dating tips": 62, "what men want": 62,
    "christian shorts": 62, "love life": 62, "communication": 62, "marriage help": 62, "love advice": 61, "dating advice for women": 60,
    "dating advice for men": 63, "modern dating": 59, "dating in america": 59, "modern women": 58, "relationship goals": 58, "find love": 58,
    "dating videos": 58, "wife": 58, "marriage advice": 57, "red flags": 57, "feminism": 56, "healthy relationships": 56, "husband": 56,
    "being single": 55, "dating apps": 55, "gen z dating": 55, "christian marriage": 55, "dating standards": 54, "godly relationships": 54,
    "self help": 62, "single life": 52,
}
UNMEASURED_TAGS = {"lily kate"}          # nom de l'animatrice : pas de mesure vidIQ, gardé pour la recherche par nom
CORE_TAGS = ["let him mansplain", "lily kate", "relationship advice", "dating advice"]
TITLE_SCORES = {"01d": 90, "01f": 86, "01g": 86, "01h": 95, "01l": 87, "01k1": 94}    # vidIQ, format court

# (id, nom de fichier, titre, phrase de contenu, demande, hashtags après #lethimmansplain, mots cherchés dans la légende, tags en plus)
CLIPS = [
    ("01e", "copy-and-paste", "Why \"I'm so unique\" doesn't work in modern dating",
     "Lily Kate on women who expect a one of a kind man while acting like everyone else. Dating advice for women with zero filter.",
     "Too harsh or fair? Tell me below.", ("#datingadvice", "#moderndating", "#hottakes"), ("dating advice", "modern dating"),
     ["modern dating", "dating advice for women", "dating standards", "modern women", "dating psychology", "dating videos"]),
    ("01f", "top-5-percent", "Why women chase the top 5% of men",
     "Lily Kate on modern dating, the top 5% and the other 95% of good men who get overlooked.",
     "Is she right? Tell me below.", ("#moderndating", "#datingadvice", "#relationships"), ("modern dating", "good men"),
     ["modern dating", "what men want", "dating psychology", "modern women", "dating standards", "find love"]),
    ("01g", "her-salary", "Does a woman's salary matter to men?",
     "Lily Kate asks James if money matters to a man in dating. His answer on women, money and marriage.",
     "Does it matter to you? Comment yes or no.", ("#datingadvice", "#relationshipadvice", "#moderndating"), ("dating", "money"),
     ["what men want", "modern dating", "relationship advice for men", "dating standards", "dating in america", "modern women"]),
    ("01i", "chaos-season", "Why women want men after the hard part is over",
     "James and Lily Kate on the warrior season of a man's life and the 85% attrition rate on the way to marriage. Relationship advice most people skip.",
     "Would you stay through the hard part? Comment yes or no.", ("#marriage", "#relationshipadvice", "#christiandating"), ("marriage", "relationship advice"),
     ["what men want", "marriage advice", "young marriage", "relationship goals", "husband", "marriage help"]),
    ("01a", "solution-or-listen", "Do you need a solution or someone to listen?",
     "James's rule before he gives relationship advice. Communication in dating starts with this one question.",
     "Which one do you usually want? Tell me below.", ("#relationshipadvice", "#communication", "#datingadvice"), ("relationship advice", "communication"),
     ["communication", "healthy relationships", "relationship advice for women", "relationships", "love advice", "relationship goals"]),
    ("01d", "why-women-are-single", "Why are so many women single? James says respect",
     "Lily Kate asks James why so many women are single. His answer on dating, ghosting and communication.",
     "Agree or disagree? Comment below.", ("#datingadvice", "#moderndating", "#singlelife"), ("single", "ghosting"),
     ["being single", "modern dating", "modern women", "dating standards", "single life", "dating in america"]),
    ("01h", "men-allowed-to-lead", "The only two places men are still allowed to lead",
     "Lily Kate on country dancing, dating and why men still lead in relationships, no matter how modern we get.",
     "Should men lead in dating? Comment yes or no.", ("#relationshipadvice", "#christiandating", "#moderndating"), ("dating", "relationships"),
     ["what men want", "relationships", "relationship advice for men", "modern dating", "dating tips", "feminism"]),
    ("01k1", "useless-woman-part-1", "What is the useless woman theory? (Part 1)",
     "Lily Kate explains the dating advice trend telling women to stop doing the most, and what a Proverbs 31 woman has to do with it.",
     "Part 2 is on the page. Agree so far? Comment below.", ("#datingadvice", "#christiandating", "#hottakes"), ("dating advice", "Proverbs 31 woman"),
     ["dating advice for women", "christian marriage", "modern women", "godly relationships", "christian shorts", "wife"]),
    ("01k2", "useless-woman-part-2", "Why the useless woman theory might work (Part 2)",
     "Lily Kate on unspoken expectations, resentment and why this dating advice for women might not be so crazy.",
     "Would you try it? Comment yes or no.", ("#datingadvice", "#relationshipadvice", "#hottakes"), ("dating advice", "expectations"),
     ["dating advice for women", "relationship advice for women", "dating psychology", "modern women", "healthy relationships", "wife"]),
    ("01l", "passion-or-execution", "Passion or execution: how to tell if he's serious",
     "James on what to look for in a man. Dating advice for women: look at his actions, not only his words.",
     "Which matters more to you? Tell me below.", ("#datingadvice", "#relationshipadvice", "#christiandating"), ("dating advice", "actions"),
     ["dating advice for women", "red flags", "what men want", "find love", "love advice", "dating tips"]),
    ("01j", "only-the-highlights", "You only see the highlights of their relationship",
     "Lily Kate on comparing your relationship to everyone else's highlights. What real love and marriage look like behind Instagram.",
     "Have you done this too? Comment yes or no.", ("#marriage", "#relationships", "#relationshipadvice"), ("relationship", "marriage"),
     ["relationship goals", "relationships", "marriage advice", "healthy relationships", "love life", "young marriage"]),
    ("01m", "art-of-conversation", "Are young women losing the art of conversation?",
     "James's take on dating and communication, and Lily Kate on TikTok brain and brain rot.",
     "Agree or disagree? Comment below.", ("#moderndating", "#hottakes", "#communication"), ("dating", "communication"),
     ["communication", "gen z dating", "modern dating", "modern women", "dating in america", "dating psychology"]),
    ("01c", "gas-station-test", "The gas station test James uses in dating",
     "A small green flag test in dating: what she does without being asked. People show you who they are in the small things.",
     "Does your person pass? Tell me below.", ("#datingadvice", "#greenflags", "#relationships"), ("dating", "green flag"),
     ["dating advice for men", "relationship advice for men", "red flags", "dating tips", "what men want", "relationships"]),
    ("01b", "flip-the-page", "Write down the man you want, then flip the page",
     "Lily Kate's exercise for single women: list the man you want, then write who he would choose. Dating advice for women you can try tonight.",
     "Save this for later.", ("#datingadvice", "#singlelife", "#christiandating"), ("single women", "dating advice"),
     ["dating advice for women", "being single", "find love", "single life", "relationship advice for women", "love advice"]),
    ("01r", "be-like-erica", "Want a man like Charlie? Be like Erica",
     "Lily Kate on femininity, marriage and why a graceful, kind woman still stands out.",
     "Agree or disagree? Comment below.", ("#marriage", "#christiandating", "#femininity"), ("femininity", "marriage"),
     ["marriage advice", "christian marriage", "godly relationships", "christian shorts", "wife", "relationship advice for women"]),
    ("01q", "dating-like-a-business", "Do you approach dating like a business?",
     "Lily Kate asks James about practical dating after too many ghostings and dead ends.",
     "Would you date this way? Comment yes or no.", ("#datingadvice", "#moderndating", "#singlelife"), ("dating", "ghosting"),
     ["modern dating", "dating advice for men", "dating tips", "being single", "dating apps", "dating in america"]),
    ("01n", "fast-fashion-dating", "Dating is now fast fashion, says James",
     "Modern dating compared to fast fashion: cheap in, cheap out, here today, gone the next.",
     "Agree or disagree? Comment below.", ("#moderndating", "#datingadvice", "#hottakes"), ("modern dating", "fast fashion"),
     ["modern dating", "dating apps", "gen z dating", "dating in america", "dating psychology", "single life"]),
    ("01p", "therapy-speak", "Is therapy speak making us do less?",
     "Lily Kate on therapy speak, Ariana Grande's new album and talking about feelings instead of doing something.",
     "Agree or disagree? Comment below.", ("#hottakes", "#relationships", "#podcast"), ("therapy speak", "relationships"),
     ["self help", "relationships", "healthy relationships", "communication", "modern women", "gen z dating"]),
    ("01o", "radical-femininity", "Fight radical feminism with radical femininity",
     "Lily Kate on why you can't be feminist and feminine at once, and what femininity inspires in men.",
     "Agree or disagree? Comment below.", ("#femininity", "#christiandating", "#hottakes"), ("femininity", "feminism"),
     ["feminism", "modern women", "christian shorts", "godly relationships", "what men want", "wife"]),
]


def version(cid: str) -> str:
    return f"{cid}3"


def seconds(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def first_line(title: str) -> str:
    return f"{title} {HANDLE}"


def hashtags(tags: tuple) -> str:
    return " ".join(("#lethimmansplain", *tags))


def instagram(clip: tuple) -> str:
    _cid, _slug, title, body, ask, tags, _terms, _yt = clip
    return f"{first_line(title)}\n\n{body}\n\n{ask}\n\n{hashtags(tags)}"


def tiktok(clip: tuple) -> str:
    _cid, _slug, title, body, ask, tags, _terms, _yt = clip
    return f"{first_line(title)}\n{body} {ask}\n{hashtags(tags)}"


def youtube_description(clip: tuple) -> str:
    _cid, _slug, _title, body, ask, tags, _terms, _yt = clip
    return f"Full episode on {HANDLE}\n{body} {ask}\n{hashtags(tags)}"


def youtube_tags(clip: tuple) -> list:
    return list(dict.fromkeys(CORE_TAGS + clip[7]))


def tag_notes(tags: list) -> str:
    return ", ".join(f"{t} ({KEYWORDS[t]})" if t in KEYWORDS else f"{t} (non mesuré)" for t in tags)


def lint(clip: tuple) -> list:
    """Erreurs du brief et du linter de la skill ig-caption, pour un clip."""
    cid, _slug, title, _body, _ask, tags, terms, _yt = clip
    errors, yt = [], youtube_tags(clip)
    texts = {"Instagram": instagram(clip), "TikTok": tiktok(clip), "YouTube": youtube_description(clip)}
    for name, text in texts.items():
        line = text.split("\n")[0]
        if HANDLE not in line:
            errors.append(f"{name} : tag absent de la première ligne")
        if len(line) > VISIBLE_MAX:
            errors.append(f"{name} : première ligne de {len(line)} caractères")
        if len(re.findall(r"#\w+", text)) > HASHTAGS_MAX or "#lethimmansplain" not in text:
            errors.append(f"{name} : hashtags")
        if re.search(r"https?://|www\.", text) or any(b in text.lower() for b in BAIT):
            errors.append(f"{name} : lien ou appât")
        if "\u2014" in text:
            errors.append(f"{name} : tiret long")
    if len(title) > TITLE_MAX:
        errors.append("titre trop long")
    if len(", ".join(yt)) > TAGS_CHARS_MAX:
        errors.append("tags trop longs")
    unknown = [t for t in yt if t not in KEYWORDS and t not in UNMEASURED_TAGS]
    if unknown:
        errors.append(f"tags sans mesure : {unknown}")
    missing = [t for t in terms if t.lower() not in instagram(clip).lower()]
    if missing:
        errors.append(f"mots cherchés absents : {missing}")
    report = subprocess.run([sys.executable, "-I", str(LINTER), "-", "--keywords", ",".join(terms), "--json"], input=instagram(clip),
                            capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(report.stdout)
    except json.JSONDecodeError:
        return errors + [f"linter illisible : {report.stderr[:200]}"]
    fails = [c for c in data["checks"] if c["status"] != "PASS"]
    return errors + [f"linter {c['status']} {c['check']} : {c['detail']}" for c in fails]


def block(label: str, text: str) -> list:
    return [f"**{label}**", "```", text, "```"]


def sheet(rows: list) -> str:
    lines = ["# Publication LHM : épisode 1 (19 clips)", "",
             "Ordre conseillé : du clip le plus fort au plus faible, selon ma lecture (pas une mesure d'audience).",
             "TikTok et Instagram n'ont qu'un seul champ de texte : leur « titre » est la première ligne de la légende.",
             f"Tags : score vidIQ entre parenthèses, mesuré le 4 nov. 2026 aux États-Unis. Le champ à coller est celui du bloc.", ""]
    for rank, (clip, name, secs) in enumerate(rows, 1):
        cid, _slug, title, *_rest = clip
        score = f" · score titre vidIQ {TITLE_SCORES[cid]}" if cid in TITLE_SCORES else ""
        lines += [f"## {rank}. {title}", f"Fichier : `{name}` ({secs:.0f} s){score}", ""]
        lines += block("Titre", title) + block("TikTok : description", tiktok(clip)) + block("Instagram : légende", instagram(clip))
        lines += block("YouTube Shorts : titre", title) + block("YouTube Shorts : description", youtube_description(clip))
        lines += block("YouTube Shorts : tags", ", ".join(youtube_tags(clip)))
        lines += [f"Scores des tags : {tag_notes(youtube_tags(clip))}", ""]
    return "\n".join(lines)


def main() -> int:
    errors = {c[0]: lint(c) for c in CLIPS}
    bad = {k: v for k, v in errors.items() if v}
    for key, items in bad.items():
        print(key, items)
    if bad or "--check" in sys.argv:
        print(f"contrôle : {len(CLIPS) - len(bad)} clips sur {len(CLIPS)} sans erreur")
        return 1 if bad else 0
    (OUT / "pret").mkdir(parents=True, exist_ok=True)
    rows = []
    for rank, clip in enumerate(CLIPS, 1):
        master = FINALS / f"lhm_{version(clip[0])}_master.mp4"
        name = f"pret/{rank:02d}_{clip[1]}.mp4"
        shutil.copyfile(master, OUT / name)
        rows.append((clip, name, seconds(master)))
    (OUT / "PUBLICATION.md").write_text(sheet(rows), encoding="utf-8")
    with (OUT / "PUBLICATION.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["rang", "fichier", "secondes", "titre", "tiktok", "instagram", "youtube_description", "youtube_tags"])
        for rank, (clip, name, secs) in enumerate(rows, 1):
            writer.writerow([rank, name, f"{secs:.0f}", clip[2], tiktok(clip), instagram(clip), youtube_description(clip), ", ".join(youtube_tags(clip))])
    print(f"{len(rows)} clips écrits dans {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
