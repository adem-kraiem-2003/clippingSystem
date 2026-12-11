"""Dossier de publication Social Media Justice : vidéos finales + titres, légendes, descriptions et tags par plateforme (12 nov. 2026).

Écrit D:\\clippingsystem\\hyperframes-clipping\\SMJ_PUBLICATION\\ : les vidéos (copie exacte des masters), PUBLICATION.md et PUBLICATION.csv.

Méthode :
  - tags YouTube pris SEULEMENT dans les mots-clés mesurés par vidIQ (US, 12 nov. 2026) ; KEYWORDS garde le score « overall » ;
    aucun tag sous 50, sauf les deux noms de campagne (UNMEASURED) ;
  - légende TikTok/Instagram : première ligne de 125 caractères au plus avec un mot cherché, une phrase de contexte tirée du clip,
    « More at the link in bio. », 5 hashtags au plus avec #SocialMediaJustice en premier ;
  - brief : #SocialMediaJustice partout, lien du site dans la description YouTube, aucune promesse d'argent ou de résultat juridique,
    ni appât ni drame, seulement ce qui est dit dans le clip ; ligne 988 sur les clips qui touchent à la santé mentale.
Usage : python -X utf8 tools/publish_smj.py [--no-copy]"""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINALS = ROOT / "finals"
OUT = ROOT.parent / "SMJ_PUBLICATION"
LINTER = Path.home() / ".claude" / "skills" / "ig-caption" / "caption.py"
SITE = "https://socialmediajusticereview.com/"
SOURCE = "Source: Mindful Podcast interview with Anthony Johnson."
SUPPORT = "If you or someone you know is struggling, call or text 988 (US and Canada)."
VISIBLE_MAX, HASHTAGS_MAX, TAGS_CHARS_MAX, TITLE_MAX = 125, 5, 500, 100
BAIT = ("you won't believe", "shocking", "exposed", "gone wrong", "must watch", "destroyed", "#fyp", "#viral", "compensation", "get paid", "money back")

KEYWORDS = {
    "social media addiction": 65, "phone addiction": 65, "mental health": 68, "dopamine": 67, "dopamine addiction": 62, "addiction": 65,
    "social media": 61, "social media addiction in teens": 60, "tiktok addiction": 61, "instagram addiction": 58, "digital addiction": 57,
    "dopamine and social media": 57, "effects of social media on the brain": 59, "your brain on social media": 57, "compulsive scrolling": 56,
    "social media algorithms": 54, "tiktok algorithm": 58, "fear of missing out": 54, "teens": 56, "internet addiction": 53,
    "facebook lawsuit": 59, "meta lawsuit": 51, "mark zuckerberg": 61, "meta": 62, "facebook": 65, "tiktok": 67, "instagram": 64,
    "screen time": 54,
}
UNMEASURED = {"social media justice", "anthony johnson"}
CORE_TAGS = ["social media justice", "anthony johnson", "social media addiction"]

# (n°, master, statut, nom de fichier, titre YouTube, première ligne, phrase de contexte, question, hashtags après les deux fixes, tags en plus, ligne 988)
CLIPS = [
    (1, "s01_master.mp4", "DÉJÀ PUBLIÉ (v6) : vérifier la description en ligne", "users",
     "\"Drug dealers and software\": the only two industries with users",
     "Only two industries call their customers users: drug dealers and software. Social media addiction, explained.",
     "Anthony Johnson on freemium apps that optimize for dopamine instead of charging you up front.",
     "Did you ever notice that word?", ("#Dopamine", "#PhoneAddiction", "#BigTech"),
     ["dopamine", "dopamine and social media", "phone addiction", "compulsive scrolling", "your brain on social media", "addiction"], False),
    (2, "s02s2_master.mp4", "prêt (Style 2, noté 9/10)", "like-button",
     "He talked to the like button's inventor. Here's what went wrong",
     "The like button was meant for joy. Not getting likes hit people harder. Social media addiction starts here.",
     "Anthony Johnson on the like button, clickbait and why the advertising model is the broken part.",
     "Do likes still affect you?", ("#MentalHealth", "#SocialMedia", "#Clickbait"),
     ["social media", "mental health", "social media algorithms", "dopamine and social media", "instagram addiction", "effects of social media on the brain"], False),
    (3, "s03s2_master.mp4", "prêt (Style 2, noté 8,5/10)", "own-research",
     "They read Facebook's own research back to them in court",
     "In court, they read Facebook's own research back to them. Social media addiction was in their own studies.",
     "Anthony Johnson on the 2021 internal documents about kids' addiction and body dysmorphia in young women.",
     "Did you know about these documents?", ("#Facebook", "#MentalHealth", "#BigTech"),
     ["facebook lawsuit", "facebook", "meta lawsuit", "mental health", "social media addiction in teens", "instagram addiction"], True),
    (4, "s04v7_master.mp4", "Style 1 v7 (série notée 6/10) : à revoir avant de publier", "three-dials",
     "Money, users, time on site. No dial for \"healthy kids\"",
     "More money, more users, more time on site. No dial for healthy kids. That's how social media addiction is built.",
     "Anthony Johnson on the three dials scene from the movie and why it all comes back to money.",
     "Which dial would you add?", ("#BigTech", "#ScreenTime", "#Parenting"),
     ["mark zuckerberg", "social media algorithms", "screen time", "social media addiction in teens", "compulsive scrolling", "meta"], False),
    (5, "s05v7_master.mp4", "Style 1 v7 (série notée 6/10) : à revoir avant de publier", "not-your-fault",
     "Parents: your kid's social media addiction is not your fault",
     "Parents, your kid's social media addiction is not your fault. This tech is not something you can parent around.",
     "Anthony Johnson on parents who blame themselves, and friend groups that live on Snapchat.",
     "Parents, does this help?", ("#Parenting", "#Teens", "#PhoneAddiction"),
     ["social media addiction in teens", "teens", "phone addiction", "fear of missing out", "screen time", "mental health"], True),
    (6, "s06v7_master.mp4", "Style 1 v7 (série notée 6/10) : à revoir avant de publier", "holding-out",
     "Why this parent still says no to social media at 12 and 13",
     "At 12 and 13, all their friends have accounts. This parent is still holding out against social media addiction.",
     "Anthony Johnson on putting a daughter on the platform early, and why the younger two now wait as long as possible.",
     "At what age would you allow it?", ("#Parenting", "#Teens", "#ScreenTime"),
     ["social media addiction in teens", "teens", "screen time", "tiktok addiction", "instagram addiction", "phone addiction"], False),
    (7, "s07v8_master.mp4", "prototype v8 (à noter) ; variante s07v7_master.mp4", "product-not-speech",
     "Social media isn't a free speech case. It's a product case",
     "This case is not about free speech. It's about a product designed to be addictive for kids. That's social media addiction.",
     "Anthony Johnson on intermittent variable rewards: likes and notifications, aimed at younger and younger users.",
     "Did you know it was designed this way?", ("#Dopamine", "#Teens", "#BigTech"),
     ["dopamine addiction", "dopamine", "social media addiction in teens", "effects of social media on the brain", "digital addiction", "compulsive scrolling"], False),
    (8, "s08s2_master.mp4", "prêt (Style 2 ; scène « damages » refaite)", "court-and-lost",
     "\"YouTube and Meta went to court and lost\"",
     "\"YouTube and Meta went to court and lost.\" A social media addiction trial in LA, explained in 20 seconds.",
     "Anthony Johnson on the LA trial: Snapchat and TikTok settled, and the jury added $3 million on top of the damages.",
     "Did you hear about this trial?", ("#Meta", "#BigTech", "#Lawsuit"),
     ["meta lawsuit", "meta", "facebook lawsuit", "tiktok", "social media", "tiktok addiction"], False),
    (9, "s09s2_master.mp4", "Style 2 v2 : en attente de ta note", "get-the-kids",
     "\"If you get the kids, you get the adults\"",
     "\"If you get the kids, you get the adults.\" Why kids became the guinea pigs of social media addiction.",
     "Anthony Johnson on Musical.ly becoming TikTok, and gamification coming from video games and gambling.",
     "Did you have Musical.ly as a kid?", ("#TikTok", "#Teens", "#Dopamine"),
     ["tiktok addiction", "tiktok", "social media addiction in teens", "teens", "dopamine", "tiktok algorithm"], False),
    (10, "s10v7_master.mp4", "Style 1 v7 (série notée 6/10) : message addiction plus faible, à publier en dernier", "use-their-own-platform",
     "Suing Meta, and advertising on Meta. Here's why",
     "Suing Meta, and advertising on Meta. Why they use the most addictive platforms against social media addiction.",
     "Anthony Johnson on digital marketing: you have to know the game to change it.",
     "Smart or ironic?", ("#Meta", "#BigTech", "#Marketing"),
     ["meta lawsuit", "meta", "facebook", "instagram", "social media", "social media algorithms"], False),
]


def title_of(text: str) -> str:
    title = f"{text} #SocialMediaJustice"
    assert len(title) <= TITLE_MAX, (len(title), title)
    return title


def tags_of(extra: list) -> list:
    for t in extra:
        assert t in KEYWORDS and KEYWORDS[t] >= 50, t
    tags = list(dict.fromkeys(CORE_TAGS + extra))
    while len(", ".join(tags)) > TAGS_CHARS_MAX:
        tags.pop()
    return tags


def caption_of(first: str, context: str, ask: str, hashtags: tuple) -> str:
    assert len(first) <= VISIBLE_MAX, (len(first), first)
    tags = ("#SocialMediaJustice", "#SocialMediaAddiction") + hashtags
    assert len(tags) <= HASHTAGS_MAX
    return f"{first}\n\n{context}\n{ask}\nMore at the link in bio.\n\n{' '.join(tags)}"


def description_of(first: str, context: str, hashtags: tuple, support: bool, noto: bool) -> str:
    lines = [first, "", context, f"Learn more: {SITE}", SOURCE]
    if support:
        lines.append(SUPPORT)
    if noto:
        lines.append("Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)")
    lines += ["", " ".join(("#SocialMediaJustice", "#SocialMediaAddiction") + hashtags[:1])]
    return "\n".join(lines)


def lint(caption: str, keyword: str) -> str:
    if not LINTER.exists():
        return "linter absent"
    run = subprocess.run([sys.executable, "-X", "utf8", str(LINTER), "-", "--keywords", keyword, "--json"], input=caption, capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(run.stdout)
    except json.JSONDecodeError:
        return (run.stdout or run.stderr).strip()[:200]
    bad = [f"{c['check']} {c['status']} ({c['detail']})" for c in data.get("checks", []) if c.get("status") != "PASS"]
    return "tout PASS" if not bad else "; ".join(bad)


def main(copy: bool) -> None:
    OUT.mkdir(exist_ok=True)
    md = ["# Publication Social Media Justice", "",
          "Généré par `smj-shorts/tools/publish_smj.py` le 12 nov. 2026. Rien n'est publié ni soumis : tout se colle à la main.", "",
          "Rappels du brief : lien `https://socialmediajusticereview.com/` dans la bio des trois comptes ; `#SocialMediaJustice` dans chaque légende ;",
          "soumettre chaque lien dans Content Rewards **dans les 30 minutes** ; noter la ligne dans `smj-shorts/SUIVI_SMJ.csv`.",
          "Promotion payante (« #ad », étiquette de la plateforme) : toujours sans réponse des organisateurs (question 2 de `packaging/PACKAGING_CHAINE.md`).", "",
          "Tags YouTube : uniquement des mots-clés mesurés par vidIQ (US, 12 nov. 2026, score « overall » ≥ 50), plus les deux noms de campagne non mesurés.", ""]
    rows = []
    for n, master, status, slug, title_text, first, context, ask, hashtags, extra, support in CLIPS:
        src = FINALS / master
        name = f"SMJ_{n:02d}_{slug}.mp4"
        if copy:
            shutil.copy2(src, OUT / name)
        title, tags = title_of(title_text), tags_of(extra)
        caption = caption_of(first, context, ask, hashtags)
        description = description_of(first, context, hashtags, support, n == 1)
        check = lint(caption, "social media addiction")
        scores = ", ".join(f"{t} ({KEYWORDS[t]})" if t in KEYWORDS else f"{t} (non mesuré)" for t in tags)
        md += [f"## Clip {n} · `{name}`", "", f"Master : `finals/{master}` · statut : **{status}**", "",
               "**Titre YouTube**", "```", title, "```", "**Description YouTube**", "```", description, "```",
               "**Tags YouTube** (Studio, champ Tags)", "```", ", ".join(tags), "```", f"Scores vidIQ : {scores}.", "",
               "**Légende TikTok et Instagram**", "```", caption, "```", f"Linter Instagram : {check}.", ""]
        rows.append({"clip": n, "fichier": name, "master": master, "statut": status, "titre_youtube": title, "tags_youtube": ", ".join(tags),
                     "legende_tiktok_instagram": caption, "description_youtube": description})
    (OUT / "PUBLICATION.md").write_text("\n".join(md), encoding="utf-8")
    with open(OUT / "PUBLICATION.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} clips -> {OUT}")


if __name__ == "__main__":
    main("--no-copy" not in sys.argv)
