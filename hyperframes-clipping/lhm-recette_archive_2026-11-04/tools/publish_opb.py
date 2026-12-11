"""Fiche de publication « Other People's Business » : textes de chaque clip, classements, planning ; génère PUBLISH_OPB.md,
SUIVI_OPB.csv et le dossier publier_opb/ (vidéos numérotées dans l'ordre de publication) après avoir contrôlé les textes.

    python tools/publish_opb.py            # contrôle + génération
    python tools/publish_opb.py --check    # contrôle seulement

Contrôles (règles du brief) : @masterclass dans chaque titre YouTube (≤ 100 caractères) ; chaque légende contient les mentions imposées,
finit par « #Ad » seul sur sa ligne et ne contient aucun autre dièse ; aucun nom d'artiste, de titre ou d'émission tiers dans NOS textes ;
au plus 15 mots-clés YouTube ; chaque requête visée figure dans le titre ou les deux premières lignes."""
import csv
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_opb as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FINALS = ROOT / "finals_opb"
SHOW = "Other People's Business"
REQUIRED = "DJ Drama on Other People's Business, MasterClass's podcast. EP 5 DJ Drama - Business of HipHop, Out Now. @masterclass"
MUST_HAVE = ("Other People's Business", "DJ Drama on Other People's Business, MasterClass's podcast", "EP 5 DJ Drama - Business of HipHop",
             "Out Now", "@masterclass")
TITLE_TAIL = f" @masterclass {SHOW}"
WATCHLIST = ("snoop", "kendrick", "drake", "eminem", "mgk", "biggie", "tupac", "questlove", "black thought", "roots", "dj clue", "mtv",
             "spotify", "apple music", "netflix", "20 vs 1", "20v1", "50 cent", "so far gone", "trap or die", "dedication", "jeezy",
             "lil wayne", "don cannon", "gangsta grillz")
LIMITS = {"tiktok": 4000, "instagram": 2200, "linkedin": 3000, "youtube": 5000}
BASE_TAGS = ["Other People's Business", "MasterClass podcast", "DJ Drama", "David Rogier", "EP 5", "Business of HipHop",
             "hip hop business", "music business"]
STOP = {"the", "a", "an", "of", "for", "to", "in", "on", "and", "or", "is", "are", "with", "how", "what", "why", "does", "do", "can", "it"}

# ---------------------------------------------------------------------------------------------------- notation (0-10 par critère)
CRITERIA = [("hook", "Accroche des 3 premières secondes", 2.0), ("gap", "Écart de curiosité et paiement", 2.0),
            ("number", "Chiffre ou enjeu concret", 1.5), ("share", "Envie de partager ou de commenter", 1.5),
            ("broad", "Compris sans contexte, public large", 1.0), ("length", "Durée courte et boucle", 1.0),
            ("search", "Portée de recherche (mots dits, mots-clés)", 1.0)]
THEMES = {"money": "Argent et chiffres cachés", "story": "Histoires vraies et coulisses",
          "how": "Comment l'industrie fonctionne vraiment", "culture": "Culture mixtape et débats"}

# Chaque clip : id (suffixe = second sujet d'un même fichier), thème, notes, risque (0, 3 ou 5 points retirés), texte des posts.
CLIP_DATA = [
    dict(id="08", slug="who-gets-the-money", theme="money", s=(9, 9, 10, 9, 9, 6, 6), risk=(0, "faible"),
         why="Question simple, chiffre choc (« maybe two dollars »), fin qui répond à l'accroche.",
         yt="How much of $100 does the artist actually keep?",
         line1="Who really gets the money in hip-hop? Out of every $100, DJ Drama says the artist may see about $2.",
         seo="Manager, agent, PR person, label: all of the above, says DJ Drama. A clear answer on who takes a cut in hip-hop.",
         social="I never would've guessed how little of every $100 the artist actually sees.",
         linkedin="Out of every $100 that comes in, the artist may see about $2. Manager, agent, PR, label: who gets what in the music business?",
         pin="Would you have guessed $2? 👀",
         tags=["music industry money", "how artists get paid", "record label cut"],
         queries=["who gets the money in hip hop", "how much of $100 does the artist keep", "artist keep money hip-hop"]),
    dict(id="03b", slug="fake-streams-cost", theme="money", s=(8, 8, 10, 8, 7, 9, 7), risk=(3, "faible à moyen : sujet de fraude, présenté comme explication"),
         why="Un chiffre et un rapport (dépenser un million pour des dizaines de millions), très court (18 s).",
         yt="DJ Drama: how much does it cost to fake streams?",
         line1="How much does it cost to fake streams? DJ Drama: spend a million if you're profiting tens of millions.",
         seo="Spend thousands if you're profiting hundreds of thousands. The math behind fake streams, in his words.",
         social="How much does it cost to fake streams? The math: spend a million to profit tens of millions. DJ Drama explains.",
         linkedin="The economics of fake streams, per DJ Drama: spend a million if you're profiting tens of millions, spend thousands if you're profiting hundreds of thousands.",
         pin="Would the math surprise you?",
         tags=["fake streams", "streaming economics", "music streaming"],
         queries=["how much does it cost to fake streams", "fake streams cost", "fake streams DJ Drama"]),
    dict(id="10a", slug="feature-price", theme="money", s=(8, 6, 10, 7, 8, 7, 7), risk=(3, "faible à moyen : un artiste cité à voix haute dans la question"),
         why="Un prix précis ($250,000) puis une réponse claire en deux mots-clés : succès et valeur.",
         yt="DJ Drama: why can one feature cost $250,000?",
         line1="Why can one feature cost $250,000? DJ Drama on the business of features and what sets the price.",
         seo="Success and value: the success you've obtained as an artist and the value you bring to the artist and the record.",
         social="Wait... one feature can cost $250,000? The business of features, explained.",
         linkedin="Pricing lesson: your fee comes from the success you've obtained and the value you bring. DJ Drama on the business of features.",
         pin="Would you pay $250,000 for one feature?",
         tags=["rap features", "feature price", "business of features"],
         queries=["why can one feature cost $250,000", "business of features", "what sets the price of a feature"]),
    dict(id="05b", slug="raid-found-nothing", theme="story", s=(9, 8, 4, 8, 8, 6, 7), risk=(3, "faible à moyen : armes et drogues cités pour dire qu'il n'y en avait pas ; un nom dit (son associé)"),
         why="Un retournement net (ni armes ni drogues), puis le matin du lundi et les menottes à la télé.",
         yt="The raid on DJ Drama's studio found no guns, no drugs",
         line1="The raid on DJ Drama's studio found no guns, no drugs, nothing. Then came the news report and the handcuffs.",
         seo="They came on a Monday morning, not a Friday night, and he says they got off scot-free. His own account of what happened next.",
         social="No guns. No drugs. Nothing. DJ Drama on what the raid actually found.",
         linkedin=None,
         pin="Did you know the raid found nothing?",
         tags=["police raid", "studio raid", "mixtapes"],
         queries=["DJ Drama studio raid", "studio raid found no guns no drugs", "DJ Drama handcuffs"]),
    dict(id="07", slug="contract-mistake", theme="how", s=(7, 8, 3, 7, 8, 10, 5), risk=(0, "faible"),
         why="18 s, une révélation (« that's how it works ») et une fin nette (« you're cooked »).",
         yt="DJ Drama: the contract mistake that can stall a career",
         line1="The contract mistake that can stall an artist's career: never reaching the renegotiation of the next contract.",
         seo="If you don't get to the next contract, you're cooked: everyone renegotiates, but only artists who have had success get there.",
         social="I didn't know that's how artist contracts actually work.",
         linkedin="Lesson in leverage: the mistake isn't the number of albums, it's never getting the success needed to renegotiate the next contract.",
         pin="Did you know contracts worked like this?",
         tags=["artist contract", "record deal", "contract renegotiation"],
         queries=["artist contract mistake", "artist contract renegotiation", "next contract artist"]),
    dict(id="05a", slug="studio-raid", theme="story", s=(9, 7, 4, 7, 8, 7, 7), risk=(3, "faible à moyen : un juron bipé, descente de police"),
         why="Ouverture visuelle forte (M16s, hélicoptères, chiens) et fin sur « All for mixtapes ».",
         yt="Police raided DJ Drama's studio over mixtapes",
         line1="Police raided DJ Drama's studio over mixtapes: M16s, helicopters, guard dogs, then an arrest under the RICO Act.",
         seo="The story in his own words: arrested under the RICO Act for bootlegging, with everything in the building taken.",
         social="I never knew mixtapes could get a studio raided. DJ Drama tells the story.",
         linkedin=None,
         pin="Did you know this story?",
         tags=["RICO", "police raid", "mixtapes"],
         queries=["DJ Drama RICO raid", "police raid mixtape studio", "DJ Drama studio raid"]),
    dict(id="10b", slug="limitless-features", theme="money", s=(7, 7, 3, 7, 7, 8, 7), risk=(0, "faible"),
         why="Une question en suspens (« so why do they say yes? ») et une réponse humaine : « because they want to ».",
         yt="DJ Drama: why top artists still do features",
         line1="The biggest names could charge anything for a feature. Why do they say yes? DJ Drama: because they want to.",
         seo="The numbers can be limitless, he says, but they do it because they want to do it. More from the business of features.",
         social="The numbers can be limitless, but they do it because they want to.",
         linkedin="Motivation beyond money: some of the people who could charge the most for a feature do it because they want to, says DJ Drama.",
         pin="Why do you think they say yes?",
         tags=["rap features", "business of features", "artist features"],
         queries=["why artists do features", "why top artists still do features", "features DJ Drama"]),
    dict(id="06", slug="best-mixtape", theme="culture", s=(7, 6, 3, 8, 7, 9, 9), risk=(3, "faible à moyen : titres de mixtapes d'autres artistes à l'écran (sujet du clip)"),
         why="Un classement (ses choix, puis ceux d'autres) qui lance le débat en commentaires ; 17 s.",
         yt="Best mixtape of all time? DJ Drama's picks",
         line1="Best mixtape of all time? DJ Drama picks his own, a close runner-up, and two he did not make.",
         seo="Two lists, one answer each: mixtapes he made and mixtapes he did not. Which one is your pick?",
         social="Best mixtape of all time? DJ Drama's picks might surprise you.",
         linkedin=None,
         pin="What's your pick for the best mixtape of all time?",
         tags=["best mixtape of all time", "best mixtape ever", "mixtape"],
         queries=["best mixtape of all time", "DJ Drama best mixtape", "DJ Drama's picks"]),
    dict(id="01", slug="rap-beef", theme="how", s=(7, 7, 2, 8, 8, 8, 8), risk=(3, "moyen : sujet de querelle, tous les noms coupés"),
         why="Un sujet qui divise (le conflit est-il calculé ?) et une fin qui nuance (« sometimes they just don't like each other »).",
         yt="Is rap beef planned? DJ Drama on record sales",
         line1="Is rap beef planned? DJ Drama on whether a feud can be good for record sales, and when it's just personal.",
         seo="Not all the time, he says: sometimes they just don't like each other. No names, just how the business works.",
         social="Is rap beef planned? Sometimes it's about record sales. Sometimes they just don't like each other.",
         linkedin=None,
         pin="Planned or personal? What do you think?",
         tags=["rap beef", "record sales", "hip hop feud"],
         queries=["rap beef record sales", "is rap beef planned", "DJ Drama rap beef"]),
    dict(id="09", slug="star-as-a-brand", theme="how", s=(7, 7, 2, 8, 7, 8, 9), risk=(5, "moyen : une personnalité et une plateforme citées à voix haute"),
         why="Une question que tout fan se pose (tout est-il une affaire d'argent ?) et un twist humain (« just having fun »).",
         yt="DJ Drama: is everything a star does about money?",
         line1="Is everything a star does about money? DJ Drama: when you're a brand, there's a financial side to it.",
         seo="But maybe the guy is just having fun, honestly. A quick look at the star-as-a-brand question.",
         social="Is everything a star does about money? Or is he just having fun?",
         linkedin="Personal brand lesson: when you are the brand, everything you do has a financial side. But maybe the guy is just having fun.",
         pin="Business move or just having fun?",
         tags=["celebrity brand", "personal brand", "internet shows"],
         queries=["is everything a star does about money", "star as a brand", "star brand money"]),
    dict(id="04", slug="mixtapes-before-radio", theme="culture", s=(8, 7, 2, 7, 6, 6, 9), risk=(3, "faible à moyen : trois noms dits à voix haute (deux artistes et le DJ cité au début)"),
         why="Ouverture sur des chansons que « le monde ne connaît toujours pas », puis l'origine de la culture mixtape.",
         yt="DJ Drama on how mixtapes beat the radio",
         line1="Mixtape culture: how mixtapes put new songs on the streets before the radio, per DJ Drama.",
         seo="The first place to hear new music: songs that were not on the radio, not on the album and not in a video yet.",
         social="I never knew new music hit the streets before it ever reached the radio.",
         linkedin="A distribution lesson from hip-hop: whoever gets the music to the streets first is ahead of the curve.",
         pin="Which song did you first hear on a mixtape?",
         tags=["mixtape culture", "mixtapes", "hip hop history"],
         queries=["mixtape culture", "how mixtapes put new songs on the streets", "new songs before the radio"]),
    dict(id="03a", slug="bot-farms", theme="how", s=(7, 7, 3, 7, 8, 5, 8), risk=(3, "faible à moyen : sujet de fraude, présenté comme explication"),
         why="« You can pay to do anything these days » : une promesse simple, puis les fermes de téléphones à l'écran.",
         yt="DJ Drama on bot farms: can streams be bought?",
         line1="Can streams really be bought? DJ Drama on bot farms and fake streams: you can pay to do anything these days.",
         seo="Numbers lie, he says. A short explainer on how a stream count can be pumped up.",
         social="Can streams really be bought? DJ Drama on bot farms.",
         linkedin="Metrics can be manufactured: DJ Drama on bot farms and why a stream count doesn't always tell the whole story.",
         pin="Did you know streams could be bought?",
         tags=["bot farms", "fake streams", "streaming"],
         queries=["can streams be bought", "bot farms fake streams", "fake streams DJ Drama"]),
    dict(id="02", slug="arcade-story", theme="story", s=(6, 7, 3, 7, 7, 5, 6), risk=(3, "faible à moyen : un nom d'artiste dit à voix haute à la fin"),
         why="Une histoire complète (à 13 ans, une arcade) dont la fin répond à l'accroche (« it became his motivation »).",
         yt="What DJ Drama heard in a Philly arcade at 13 came true",
         line1="DJ Drama's arcade story: at 13, an older kid at a Philly arcade told him what a rap group was about to do.",
         seo="It all came true: a record deal, a tour, and the moment he realized dreams in the music business can really happen.",
         social="An older kid at the arcade told him what a rap group would do. It all came true, and it became his motivation.",
         linkedin="Proof that it can be done: a friend tells you exactly what they're about to do, then does it. That became DJ Drama's motivation.",
         pin="Who made you believe it was possible?",
         tags=["Philly hip hop", "hip hop origin story", "mixtapes"],
         queries=["DJ Drama arcade story", "Philly arcade story", "DJ Drama Philly arcade"]),
]

ALTERNATES = [
    dict(id="03", slug="fake-streams-long", replaces="03a + 03b", yt="DJ Drama: how streams get faked, and what it costs",
         line1="How streams get faked, and what it costs: DJ Drama on bot farms and the math behind them.",
         social="Can streams really be bought? DJ Drama on bot farms and what it costs."),
    dict(id="05", slug="studio-raid-long", replaces="05a + 05b", yt="Police raided DJ Drama's studio over mixtapes and found nothing",
         line1="Police raided DJ Drama's studio over mixtapes and found no guns, no drugs. His own account of the raid.",
         social="I never knew mixtapes could get a studio raided. Nobody talks about this part of the story."),
    dict(id="10", slug="features-long", replaces="10a + 10b", yt="DJ Drama: the business of features, from $250,000 to limitless",
         line1="Why can one feature cost $250,000? DJ Drama on the business of features and why the biggest names still say yes.",
         social="Wait... one feature can cost $250,000? The business of features, explained."),
]

# Variantes d'accroche : en réserve, remplacent l'original si sa rétention sur les 3 premières secondes est faible après 48 h.
VARIANTS = [
    dict(id="08v2", base="08", slug="who-gets-the-money-v2", yt="Manager, agent, label: what's left for the artist?",
         line1="Everyone takes a cut in hip-hop. Out of every $100, DJ Drama says the artist may see about $2.",
         social="Manager takes a cut. Agent takes a cut. Label takes a cut. Guess what's left for the artist 👀"),
    dict(id="03bv2", base="03b", slug="fake-streams-cost-v2", yt="Faking streams isn't cheap: here's the real math",
         line1="Faking streams can cost millions. DJ Drama on the math: spend a million if you're profiting tens of millions.",
         social="Faking streams isn't cheap. Here's the real math, from DJ Drama."),
    dict(id="10av2", base="10a", slug="feature-price-v2", yt="$250,000 for one feature: who decides the price?",
         line1="$250,000 for one feature? DJ Drama on the two things that set the price: success and value.",
         social="$250,000 for one feature. So who decides that price? DJ Drama explains."),
    dict(id="05bv2", base="05b", slug="raid-found-nothing-v2", yt="Handcuffs on the evening news, all over mixtapes",
         line1="Handcuffs on the evening news, all over mixtapes. Police found no guns, no drugs: DJ Drama tells the story.",
         social="Handcuffs on the evening news. All over mixtapes. They found nothing."),
]

# Planning : (jour, créneau, clip). Créneaux en heure de l'Est (EST, UTC-5 après le 1er novembre 2026).
START = dt.date(2026, 11, 2)
SLOTS = {"A": dt.time(12, 30), "B": dt.time(19, 30), "C": dt.time(13, 0)}
PLAN = [(0, "A", "08"), (0, "B", "03b"), (1, "A", "10a"), (1, "B", "05b"), (2, "A", "07"), (2, "B", "06"), (3, "A", "05a"),
        (3, "B", "01"), (4, "A", "10b"), (4, "B", "09"), (5, "A", "04"), (5, "B", "03a"), (6, "C", "02")]
LINKEDIN_PLAN = [(1, "08"), (2, "10a"), (3, "07"), (8, "03b"), (9, "10b"), (10, "09")]    # midi (ET), le lendemain du lancement
PLATFORM_OFFSET = {"TikTok": 0, "Instagram": 15, "YouTube Shorts": 30}
EST_TO_UTC = 5
KEEP_DAYS = 60


def score(c: dict) -> float:
    return round(sum(w * v for (_k, _n, w), v in zip(CRITERIA, c["s"])) - c["risk"][0], 1)


def title(c: dict) -> str:
    return c["yt"] + TITLE_TAIL


def description(c: dict) -> str:
    return "\n".join([c["line1"], REQUIRED] + ([c["seo"]] if c.get("seo") else []) + ["#Ad"])


def caption(c: dict, kind: str) -> str:
    first = c["linkedin"] if kind == "linkedin" else c["social"]
    return f"{first}\n{REQUIRED}\n#Ad"


def all_tags(c: dict) -> list:
    return BASE_TAGS + c["tags"]


def watch_hits(text: str) -> list:
    low = text.lower()
    return [w for w in WATCHLIST if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]


def check_all() -> list:
    problems = []

    def need(ok: bool, what: str) -> None:
        if not ok:
            problems.append(what)
    for c in CLIP_DATA + ALTERNATES + VARIANTS:
        cid = c["id"]
        full = title(c)
        need("@masterclass" in full and len(full) <= 100, f"{cid} titre YouTube : @masterclass absent ou {len(full)} > 100 caractères")
        texts = {"youtube": description(c), "tiktok": caption(c, "tiktok"), "instagram": caption(c, "instagram")}
        if c.get("linkedin"):
            texts["linkedin"] = caption(c, "linkedin")
        for kind, text in texts.items():
            lines = text.split("\n")
            need(all(m in text for m in MUST_HAVE), f"{cid} {kind} : mention imposée absente")
            need(lines[-1] == "#Ad" and text.count("#") == 1, f"{cid} {kind} : « #Ad » doit être seul sur la dernière ligne, sans autre dièse")
            need(len(text) <= LIMITS[kind], f"{cid} {kind} : {len(text)} caractères")
            need(not watch_hits(text), f"{cid} {kind} : nom tiers dans le texte : {watch_hits(text)}")
        need(not watch_hits(full), f"{cid} titre : nom tiers : {watch_hits(full)}")
        if "tags" in c:
            tags = all_tags(c)
            need(len(tags) <= 15 and len(",".join(tags)) <= 500, f"{cid} mots-clés : {len(tags)} mots-clés, {len(','.join(tags))} caractères")
            need(not watch_hits(" ".join(tags)) and not any("#" in t for t in tags), f"{cid} mots-clés : nom tiers ou dièse")
            need("#" not in c["pin"] and not watch_hits(c["pin"]), f"{cid} commentaire épinglé : dièse ou nom tiers")
            seen = f"{full} {c['line1']} {REQUIRED}".lower()
            for q in c["queries"]:
                missing = [w for w in re.findall(r"[a-z0-9$,']+", q.lower()) if w not in STOP and w not in seen]
                need(not missing, f"{cid} requête « {q} » : mots absents du titre et des deux premières lignes : {missing}")
    return problems


def master(cid: str) -> Path:
    return FINALS / f"opb_{cid}_master.mp4"


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def hook_of(c: dict) -> tuple:
    return B.CLIPS[B.key_of(c["id"])]["hook"]


def slot_times(day: int, slot: str, platform: str) -> tuple:
    local = dt.datetime.combine(START + dt.timedelta(days=day), SLOTS[slot]) + dt.timedelta(minutes=PLATFORM_OFFSET[platform])
    return local, local + dt.timedelta(hours=EST_TO_UTC)


def clip(cid: str) -> dict:
    return next(c for c in CLIP_DATA if c["id"] == cid)


def publish_name(day: int, slot: str, c: dict) -> str:
    return f"J{day + 1}-{slot}_opb_{c['id']}_{c['slug']}.mp4"


def write_csv(path: Path) -> None:
    rows = []
    for day, slot, cid in PLAN:
        c = clip(cid)
        for platform in PLATFORM_OFFSET:
            local, utc = slot_times(day, slot, platform)
            rows.append([f"J{day + 1}", slot, cid, publish_name(day, slot, c), platform, local.strftime("%Y-%m-%d %H:%M"),
                         utc.strftime("%Y-%m-%d %H:%M"), title(c) if platform == "YouTube Shorts" else "", "à publier", "", "",
                         (local.date() + dt.timedelta(days=KEEP_DAYS)).isoformat()])
    for day, cid in LINKEDIN_PLAN:
        c = clip(cid)
        local = dt.datetime.combine(START + dt.timedelta(days=day), dt.time(12, 0))
        rows.append([f"J{day + 1}", "LI", cid, publish_name(*next((d, s) for d, s, i in PLAN if i == cid), c), "LinkedIn",
                     local.strftime("%Y-%m-%d %H:%M"), (local + dt.timedelta(hours=EST_TO_UTC)).strftime("%Y-%m-%d %H:%M"), "", "à publier", "", "",
                     (local.date() + dt.timedelta(days=KEEP_DAYS)).isoformat()])
    rows.sort(key=lambda r: r[5])
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["jour", "créneau", "clip", "fichier", "plateforme", "heure_ET", "heure_UTC", "titre_YouTube", "statut", "url", "publié_le",
                    "en_ligne_jusqu_au"])
        w.writerows(rows)


def build_folder() -> None:
    out = ROOT / "publier_opb"
    (out / "alternatives_longues").mkdir(parents=True, exist_ok=True)
    for day, slot, cid in PLAN:
        shutil.copy2(FINALS / f"opb_{cid}_master.mp4", out / publish_name(day, slot, clip(cid)))
    for a in ALTERNATES:
        shutil.copy2(FINALS / f"opb_{a['id']}_master.mp4", out / "alternatives_longues" / f"opb_{a['id']}_{a['slug']}.mp4")
    (out / "variantes_accroche").mkdir(exist_ok=True)
    for v in VARIANTS:
        shutil.copy2(FINALS / f"opb_{v['id']}_master.mp4", out / "variantes_accroche" / f"opb_{v['id']}_{v['slug']}.mp4")


def fence(text: str) -> str:
    return "```\n" + text + "\n```"


def thumb_line(cid: str) -> str:
    import thumbs_opb as T
    shown = T.LONG.get(cid, cid)
    if shown not in T.THUMBS:
        return "- **Miniature** : aucune"
    lines = T.THUMBS[shown][1]
    return (f"- **Miniature** : « {' '.join(lines)} » · `clips/opb_{cid}/thumbnail/opb_{cid}.png` (aussi dans "
            f"`publier_opb/miniatures/`) ; la modifier : `clips/opb_{cid}/thumbnail/PROMPT.md`")


def md_clip(rank: int, c: dict) -> str:
    h1, h2 = hook_of(c)
    day, slot = next((d, s) for d, s, i in PLAN if i == c["id"])
    local, utc = slot_times(day, slot, "TikTok")
    dur = duration(master(c["id"]))
    out = [f"### {rank}. opb_{c['id']} : {c['yt']}",
           f"- **Fichier** : `publier_opb/{publish_name(day, slot, c)}` ({dur:.0f} s) · **Thème** : {THEMES[c['theme']]} · **Score** : {score(c):g}/100 · "
           f"**Risque** : {c['risk'][1]}",
           f"- **Texte à l'écran** : « {h1} » puis « {h2} »",
           thumb_line(c["id"]),
           f"- **Premier post prévu** : {local:%a %d %b} à {local:%H:%M} ET ({utc:%H:%M} UTC)",
           f"- **Requêtes visées** : " + " · ".join(f"`{q}`" for q in c["queries"]),
           "", f"**YouTube Shorts : titre** ({len(title(c))}/100)", fence(title(c)), "**YouTube Shorts : description**", fence(description(c)),
           f"**YouTube Shorts : mots-clés** (champ caché, {len(all_tags(c))}/15)", fence(", ".join(all_tags(c))),
           "**TikTok et Instagram : légende**", fence(caption(c, "tiktok"))]
    if c.get("linkedin"):
        out += ["**LinkedIn : légende** (taguer la page MasterClass avec le sélecteur @)", fence(caption(c, "linkedin"))]
    else:
        out += ["**LinkedIn** : non recommandé pour ce clip (pas d'angle professionnel)."]
    out += [f"**Commentaire à épingler** (sans dièse) : `{c['pin']}`", ""]
    return "\n".join(out)


def md_alt(a: dict) -> str:
    seconds = duration(master(a["id"]))
    c = dict(a, linkedin=None, seo="Full version in one clip.", tags=[], pin="", queries=[])
    return "\n".join([f"### opb_{a['id']} (version longue) : remplace {a['replaces']}",
                      f"- **Fichier** : `publier_opb/alternatives_longues/opb_{a['id']}_{a['slug']}.mp4` ({seconds:.0f} s) ; "
                      "à publier à la place des deux versions courtes, jamais avec elles.",
                      thumb_line(a["id"]),
                      "", "**Titre YouTube Shorts**", fence(title(a)), "**Description**", fence(f"{a['line1']}\n{REQUIRED}\n#Ad"),
                      "**TikTok et Instagram : légende**", fence(f"{a['social']}\n{REQUIRED}\n#Ad"), ""])


def md_variant(v: dict) -> str:
    seconds = duration(master(v["id"]))
    h1, h2 = hook_of(v)
    return "\n".join([f"### opb_{v['id']} : variante d'accroche de opb_{v['base']}",
                      f"- **Fichier** : `publier_opb/variantes_accroche/opb_{v['id']}_{v['slug']}.mp4` ({seconds:.0f} s) ; "
                      f"accroche « {h1} / {h2} ». Même moment que opb_{v['base']} : l'une **ou** l'autre, jamais les deux.",
                      thumb_line(v["id"]),
                      "", "**Titre YouTube Shorts**", fence(title(v)), "**Description**", fence(description(v)),
                      "**TikTok et Instagram : légende**", fence(caption(v, "tiktok")), ""])


def md_all() -> str:
    ranked = sorted(CLIP_DATA, key=score, reverse=True)
    lines = ["# Other People's Business (MasterClass) : fiche de publication, 13 clips", "",
             "Campagne : podcast de MasterClass (hôte David Rogier), épisode 5 « DJ Drama - Business of HipHop ». Contenu officiel uniquement : "
             "https://drive.google.com/drive/folders/18WfIrK8WVHwDlX4-T2a19RaXcDd_wr1R",
             "Ce fichier est généré par `tools/publish_opb.py` (il contrôle les règles du brief avant d'écrire) ; les vidéos numérotées dans l'ordre "
             "de publication sont dans `publier_opb/`, le suivi (dates, URL, 60 jours en ligne) dans `SUIVI_OPB.csv`.", "",
             "## 1. En bref", "",
             "10 fichiers officiels → **13 clips** à publier (les trois fichiers longs 03, 05 et 10 donnent deux sujets chacun, les fichiers 01, 06 "
             "et 09 sont montés pour la première fois) + 3 versions longues en remplacement (jamais en plus). "
             "Nouveauté de cette version : classement, titres et descriptions rédigés avec les compétences `yt-seo`, `yt-package`, `social` et "
             "`marketing-psychology` (outils : `title.py`, `hookscore.py`).", "",
             "| Rang | Clip | Durée | Thème | Score | Risque |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(ranked, 1):
        seconds, name = duration(master(c["id"])), c["slug"].replace("-", " ")
        lines.append(f"| {i} | opb_{c['id']} {name} | {seconds:.0f} s | "
                     f"{THEMES[c['theme']]} | {score(c):g} | {c['risk'][1].split(' :')[0]} |")
    lines += ["", "## 2. Classements", "", "### 2.1 Potentiel viral : grille de notation",
              "Chaque critère est noté de 0 à 10 ; le score est la somme pondérée (poids dans le tableau, total 10 → note sur 100) moins le risque "
              "campagne (0, 3 ou 5 points). **C'est une estimation de jugement, pas une mesure** : elle sert à ordonner les premiers essais ; "
              "les vues réelles des 48 premières heures décident de la suite.", "",
              "| Critère | Poids | Pourquoi |", "|---|---|---|"]
    why = {"hook": "Les trois premières secondes décident de tout (règle des 3 secondes : image, voix et texte ensemble).",
           "gap": "Théorie de l'écart d'information : une question posée, la réponse arrive dans le clip.",
           "number": "L'ancrage : un chiffre précis bat un adjectif.", "share": "Un sujet que l'on envoie à un ami ou qui déclenche un débat.",
           "broad": "Le clip doit survivre sans la vidéo autour (règle de `yt-shorts`).",
           "length": "Moins de 25 s : meilleure rétention, boucle possible (la fin répond à l'ouverture).",
           "search": "Les mots dits sont indexés (sous-titres automatiques) : les noms et sujets cités attirent des recherches."}
    for k, n, w in CRITERIA:
        lines.append(f"| {n} | ×{w:g} | {why[k]} |")
    lines += ["", "| Clip | " + " | ".join(n.split(" ")[0] for _k, n, _w in CRITERIA) + " | Risque | Total |",
              "|---|" + "---|" * (len(CRITERIA) + 2)]
    for c in ranked:
        lines.append(f"| opb_{c['id']} | " + " | ".join(str(v) for v in c["s"]) + f" | −{c['risk'][0]} | **{score(c):g}** |")
    lines += ["", "Pourquoi chaque clip est classé ainsi :"]
    lines += [f"- **opb_{c['id']}** ({score(c):g}) : {c['why']}" for c in ranked]
    lines += ["", "### 2.2 Classement par thème (efficacité attendue pour la page « How It Actually Works »)", "",
              "| Rang | Thème | Clips | Score moyen | Mécanisme principal | Plateforme à privilégier |", "|---|---|---|---|---|---|"]
    mech = {"money": ("ancrage par le chiffre et écart de curiosité", "TikTok, Instagram, LinkedIn"),
            "story": ("récit complet, tension puis chute (effet Zeigarnik)", "Instagram Reels, TikTok"),
            "how": ("l'envers du décor : « that's how it actually works »", "TikTok, YouTube Shorts"),
            "culture": ("identité et débat (« mon choix »), noms connus", "TikTok, Instagram")}
    themed = sorted(THEMES, key=lambda t: -sum(score(c) for c in CLIP_DATA if c["theme"] == t) / sum(1 for c in CLIP_DATA if c["theme"] == t))
    for i, t in enumerate(themed, 1):
        members = [c for c in CLIP_DATA if c["theme"] == t]
        avg = sum(score(c) for c in members) / len(members)
        lines.append(f"| {i} | {THEMES[t]} | {', '.join('opb_' + c['id'] for c in sorted(members, key=score, reverse=True))} | {avg:.0f} | "
                     f"{mech[t][0]} | {mech[t][1]} |")
    lines += ["", "Lecture : la page doit tourner autour de son nom : les clips « argent et chiffres cachés » et « comment ça marche vraiment » "
              "tiennent la promesse de « How It Actually Works » ; les histoires donnent de la profondeur ; la culture mixtape nourrit les commentaires.", "",
              "## 3. Règles de chaque post (rappel du brief)", "",
              "- Légende : texte curieux qui correspond au moment du clip + `" + REQUIRED + "`",
              "- **YouTube Shorts** : `@masterclass` **dans le titre** ; la description reprend la légende.",
              "- **FTC** : `#Ad` seul sur la dernière ligne, aucun autre dièse (pas même `#Shorts`). Les « mots-clés » YouTube sont un champ caché, pas des "
              "dièses ; en cas de doute, laisse-le vide.",
              "- Pas de musique ajoutée, audio d'origine, anglais, ≥ 10 s, **60 jours en ligne**, pas de boost payant, pas de doublon sur plusieurs "
              "comptes, pas de story seule, pas de vues ni de likes masqués.",
              "- Nos textes ne nomment ni artistes, ni titres, ni émissions tiers (ils restent dits ou sous-titrés dans l'audio d'origine).",
              "- Les trois premières lignes décident : YouTube montre ~100 caractères, Instagram ~125, TikTok ~150, LinkedIn ~210 avant « plus » ; "
              "la phrase d'accroche vient donc en premier.", "",
              "## 4. Titres et descriptions, clip par clip (dans l'ordre du classement)", ""]
    for i, c in enumerate(ranked, 1):
        lines.append(md_clip(i, c))
    lines += ["## 5. Versions longues (en remplacement, jamais en plus)", ""]
    lines += [md_alt(a) for a in ALTERNATES]
    lines += ["## 5 bis. Variantes d'accroche (en réserve, jamais en plus)", "",
              "Même montage que l'original, autre phrase en ouverture et autre accroche. Règle : publier l'original au créneau prévu ; si, "
              "après 48 h, moins d'environ 60 % des vues dépassent les 3 premières secondes et que l'original n'a pas encore été publié sur une "
              "autre plateforme, utiliser la variante **à sa place** sur cette plateforme. Ne jamais publier les deux sur un même compte "
              "(le brief interdit les doublons) et ne jamais supprimer l'original pour reposter (60 jours en ligne).", ""]
    lines += [md_variant(v) for v in VARIANTS]
    lines += ["## 6. Planning de publication (heure de l'Est ; EST = UTC−5 depuis le 1er novembre 2026)", "",
              "Départ lundi 2 novembre 2026 (décale tout d'autant si tu commences plus tard). Deux créneaux par jour, le plus fort d'abord ; les clips tirés "
              "du même fichier (03a/03b, 05a/05b, 10a/10b) sont séparés d'au moins deux jours.", "",
              "| Jour | Midi : 12:30 ET (17:30 UTC) | Soir : 19:30 ET (00:30 UTC le lendemain) |", "|---|---|---|"]
    for d in range(7):
        day = START + dt.timedelta(days=d)
        noon = next((i for dd, ss, i in PLAN if dd == d and ss in ("A", "C")), "")
        evening = next((i for dd, ss, i in PLAN if dd == d and ss == "B"), "")
        sunday = next((ss for dd, ss, i in PLAN if dd == d and ss == "C"), "")
        lines.append(f"| {day:%a %d %b} | {('opb_' + noon) if noon else ''}{' (13:00 ET, 18:00 UTC)' if sunday else ''} | "
                     f"{('opb_' + evening) if evening else ''} |")
    lines += ["", "TikTok à l'heure indiquée, Instagram +15 min, YouTube Shorts +30 min. LinkedIn à midi (ET) le lendemain du lancement, pour les clips à angle "
              "professionnel : " + ", ".join(f"{START + dt.timedelta(days=d):%d %b} opb_{i}" for d, i in LINKEDIN_PLAN) + ". "
              "Toutes les lignes avec date, URL et fin des 60 jours sont dans `SUIVI_OPB.csv`.", "",
              "### 6.1 Ce que disent les études 2026 (elles divergent : ce sont des points de départ à tester)", "",
              "| Plateforme | Créneaux cités | Source |", "|---|---|---|",
              "| TikTok | dimanche 9:00, lundi 13:00, dimanche 13:00 (7,1 M de posts, heure locale du public) | [Buffer](https://buffer.com/resources/best-time-to-post-on-tiktok) |",
              "| TikTok | mardi et vendredi 20:00 (2,3 M de posts) | [Metricool](https://metricool.com/best-time-post-tiktok/) |",
              "| Instagram Reels | lundi 14-16 h, mardi 13-19 h, mercredi et jeudi autour de midi ; éviter week-ends et petit matin | [Sprout Social](https://sproutsocial.com/best-times-to-post/instagram-media) |",
              "| Instagram Reels | dimanche 20:00-minuit (335 000 posts de marques) | [Sociality.io](https://sociality.io/blog/best-time-to-post-on-instagram/) |",
              "| Instagram | en semaine 7-9 h, 10-14 h et 17-21 h | [Iconosquare](https://iconosquare.com/blog/best-time-to-post-on-instagram/) |",
              "| YouTube Shorts | mardi 11:00-12:00 ; 12-15 h et 19-22 h ; 14-16 h ET en semaine pour un public à 60 % américain (blogs d'éditeurs d'outils, peu fiables) | [HopperHQ](https://www.hopperhq.com/blog/best-time-to-post-youtube-shorts/), [Postfast](https://postfa.st/blog/best-time-to-post-on-youtube) |",
              "| LinkedIn | mardi 11-17 h, mercredi et jeudi début d'après-midi ; week-end le plus faible | [Sprout Social](https://sproutsocial.com/insights/best-times-to-post-on-linkedin/) |",
              "| LinkedIn | mercredi, le jour le plus fort (4,8 M de posts) | [Buffer](https://buffer.com/resources/best-time-to-post-on-linkedin/) |", "",
              "Ce qui revient partout : milieu de semaine, midi - début d'après-midi, soirée 19-21 h, et le dimanche pour TikTok et Reels. "
              "D'où les deux créneaux de départ (12:30 et 19:30 ET) et le dimanche à 13:00. **Règle d'or : tester deux ou trois créneaux pendant une "
              "semaine, puis garder celui où les 3 premières secondes sont le plus regardées** (TikTok Studio, Instagram Insights, YouTube Studio).", "",
              "### 6.2 Organisation",
              "- **Ordre** : les clips les plus forts d'abord (classement 2.1), un thème différent à chaque créneau ; jamais deux clips du même fichier à moins "
              "de deux jours.",
              "- **Après 48 h** : regarder les trois ou quatre premiers clips (durée moyenne regardée, partages) ; si un thème domine, avancer ses clips "
              "restants dans le planning.",
              "- **Le premier commentaire** : épingler la question de la fiche et répondre à tous les commentaires de la première heure.",
              "- **Programmer** avec le planificateur natif de chaque appli (TikTok Studio sur ordinateur, Meta Business Suite, YouTube Studio, LinkedIn) "
              "en gardant le VPN actif au moment du téléversement.",
              "- **Une seule fois par plateforme** : jamais le même clip deux fois sur un compte, jamais sur plusieurs comptes ; une version longue "
              "remplace ses deux versions courtes, jamais en plus.",
              "- **60 jours** : ne rien supprimer ni masquer avant la date de la dernière colonne de `SUIVI_OPB.csv` (1er janvier 2027 pour les premiers, "
              "7 janvier pour le dernier) ; pas de boost payant.", "",
              "### 6.3 VPN et « IP américaine »",
              "- La phrase « adresse IP américaine requise » **n'apparaît pas dans le brief collé** (ni la plateforme ni la rémunération n'y figurent) : "
              "à confirmer par écrit auprès de l'organisateur. Si la règle est « créateur basé aux États-Unis », un VPN ne la remplit pas et "
              "pourrait faire refuser le paiement.",
              "- Si un VPN est accepté : une seule ville et un seul serveur par compte, toujours le même appareil, pas de changement de pays, VPN actif "
              "pour téléverser et programmer. Aucune garantie que la plateforme ne le traite pas comme un signal de risque.", ""]
    return "\n".join(lines)



SOURCES = [("01", "Does Rap Beef Actually Boost Record Sales?", "01", "tous les noms d'artistes coupés ; sujet de querelle : risque moyen"),
           ("02", "How a Philly Arcade Introduced Black Thought to a Future Rap Legend", "02", "110 s → 40 s ; une seule histoire ; un nom dit à la fin"),
           ("03", "How Artists Fake Their Streams With Bot Farms", "03a, 03b (ou 03 long)", "deux sujets : les fermes de bots, puis le coût"),
           ("04", "How DJ Clue Made Mixtapes the First Place to Hear New Music", "04", "la phrase sur une émission tierce est coupée ; une seule idée"),
           ("05", "Police Raided His Studio Over Mixtapes, Found No Guns or Drugs", "05a, 05b (ou 05 long)", "deux sujets : le raid, puis ce qu'il n'a rien trouvé ; deux jurons bipés"),
           ("06", "The Best Mixtape of All Time? Their Picks Might Surprise You", "06", "classement ; titres de mixtapes dits et affichés (sujet du clip)"),
           ("07", "The Contract Mistake That Can Stall an Artist's Career", "07", "une seule idée"),
           ("08", "Who Really Gets the Money in Hip-Hop? Artists May Keep Just $2", "08", "une seule idée"),
           ("09", "Why Does Drake Keep Appearing on Internet Shows?", "09", "les émissions tierces et YouTube sont coupées ; une personnalité dite"),
           ("10", "Why Snoop Dogg Can Charge $250K for a Feature", "10a, 10b (ou 10 long)", "deux sujets : le prix, puis « ils le font parce qu'ils le veulent » ; noms coupés dans 10b")]


def md_audit() -> str:
    rows = ["## 8. D'où vient chaque clip : audit des 10 fichiers officiels", "",
            "| Fichier | Titre du dossier Drive | Clips | Remarque |", "|---|---|---|---|"]
    rows += [f"| opb_{n} | {title_} | {clips} | {note} |" for n, title_, clips, note in SOURCES]
    rows += ["", "Les fichiers qui ne portent qu'une idée (02, 04, 07, 08) ne se découpent pas : un second clip serait le même moment, donc un doublon.", "",
             "## 9. Montage et contrôle", "",
             "Clips officiels déjà verticaux (1080×1920) en multicam : pas de recadrage. Ajouts (`tools/build_opb.py`, analyse séquence par séquence dans "
             "`EDIT_PLAN_OPB.md`) : ouverture à froid sur la phrase-choc, accroche notée avec `hookscore.py`, cartouches de nom, schémas animés au mot, "
             "sous-titres maison, mots forts en grand, silences coupés, gros mots bipés, 2-4 bruitages très discrets, aucune musique, aucun B-roll, signe de la page. "
             "Contrôle automatique : `python tools/check_opb.py all` (durée ≥ 10 s, niveau −14 LUFS, voix présente, marque à l'écran, aucun nom tiers dans nos textes, "
             "bips, sons). Textes : `python tools/publish_opb.py --check`.", ""]
    return "\n".join(rows)


def main() -> int:
    problems = check_all()
    for p in problems:
        print("ÉCHEC", p)
    if problems:
        return 1
    print(f"textes conformes : {len(CLIP_DATA)} clips, {len(ALTERNATES)} versions longues, {len(VARIANTS)} variantes d'accroche")
    if "--check" in sys.argv:
        return 0
    body = md_all()
    identity = (ROOT / "docs" / "page" / "IDENTITE_PAGE.md").read_text(encoding="utf-8")
    body += "\n## 7. Identité de la page « How It Actually Works »\n\n" + identity + "\n" + md_audit()
    (ROOT / "PUBLISH_OPB.md").write_text(body, encoding="utf-8")
    write_csv(ROOT / "SUIVI_OPB.csv")
    build_folder()
    print("PUBLISH_OPB.md, SUIVI_OPB.csv et publier_opb/ écrits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
