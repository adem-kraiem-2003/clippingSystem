"""Les 11 clips de « How to become the person who deserves successful », montés avec tools/moti.py (style maison).
Usage : python tools/build_deserve.py 1   (ou 2 … 11, all ; ajouter « sans-insert » pour la version sans insert explicatif)

Chaque clip : segments son/image, accroche, mots à l'écran, B-roll, noir et blanc, tons, titre. Les instants sont ceux du clip
brut (clips_raw/clip_00X), convertis en temps monté par Cut.am ; quand il y a deux segments, le premier est une ouverture à froid."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import moti as M  # noqa: E402
import explain as X  # noqa: E402
import motion_kit as K  # noqa: E402
import soft  # noqa: E402

M.PROJECT = Path(r"D:\clipping-system\projects\2026-10-30_how-to-become-the-person-who-deserves")
LEFT = soft.left_for(.45)
PHONE = ("cancun", 411.0)
MIN_HOOK_S = 2.8   # une ouverture à froid de 1,2 s laissait l'accroche illisible (clips 009 et 011)
# Source filmée en voiture, le soir : image sombre, visage au centre et sous-titres incrustés vers 85 % de la hauteur.
# La vidéo remonte de 110 px dans la bande (on voit 10 à 83 % de la hauteur) et le zoom reste faible pour garder le visage.
SERIES_CSS = (".cam video { top: -110px; filter: brightness(1.22) contrast(1.06) saturate(1.08); }"
              " .bw { -webkit-backdrop-filter: grayscale(1) contrast(1.1) brightness(1.2); backdrop-filter: grayscale(1) contrast(1.1) brightness(1.2); }")

CLIPS = {
    1: dict(segs=[(13.7, 17.95), (0.0, 27.75)], hook=("grind in the dark", "until you see light"),
            kt=[(19.6, 21.2, [("three,", "R", 60, 250, 170, 19.7), ("four years", "R", 330, 250, 170, 20.7)])],
            broll=[("hotel_entrance", 13.7, 15.4, 2.0), (PHONE, 22.4, 24.6)], bw=[(5.6, 12.7)],
            tones={"wealthy": "gold", "yourself": "green", "light": "green", "grind": "green", "dark": "red"},
            bar="Nobody is coming to do it with you"),
    2: dict(segs=[(47.2, 51.75), (0.0, 51.75)], hook=("he copped out last second", "four years later he messaged me"),
            explain=[("timeline", 22.2, 24.95, dict(top=("fast forward", 22.3), run=(22.9, 1.4), bottom=("four years later", 23.4)))],
            kt=[(50.8, 51.75, [("22", "R", 60, 220, 230, 50.9)])],
            broll=[(PHONE, 5.4, 7.0), ("jet_exit", 25.0, 26.8, 5.0), ("hotel_arrival", 45.4, 46.9, 1.0)], bw=[(9.2, 16.5)],
            tones={"youtube": "green", "risk": "green", "money": "green", "22": "gold", "together": "red"},
            bar="He took the risk alone"),
    3: dict(segs=[(24.2, 27.95), (0.0, 30.6)], hook=("get comfortable", "being uncomfortable"),
            kt=[(16.2, 17.9, [("comfort", "w", 60, 250, 120, 16.3), ("feels great", "r", 44, 350, 150, 16.7)])],
            broll=[("new_car", 3.1, 4.6, 0.5)], bw=[(13.5, 16.2)],
            tones={"rich": "green", "uncomfortable": "red", "comfortable": "green", "change": "green"},
            bar="Why comfort holds you back"),
    4: dict(segs=[(34.3, 36.3), (0.0, 39.2)], hook=("block out all the noise", "and chase your dreams"),
            kt=[(15.8, 17.3, [("outside", "w", 60, 250, 120, 15.9), ("noise", "L", 44, 350, 170, 16.2)])],
            broll=[("jet_exit", 11.4, 12.7, 6.0), ("hotel_entrance", 31.6, 33.7, 4.0)], bw=[(8.3, 11.2)],
            tones={"youth": "gold", "dreams": "green", "noise": "red", "dream": "green", "advice": "gold"},
            bar="His advice to the youth"),
    5: dict(segs=[(35.0, 40.3), (0.2, 40.3)], hook=("nobody cares", "be the star in your movie"),
            kt=[(7.9, 9.3, [("nobody", "w", 60, 250, 120, 8.0), ("cares", "r", 44, 350, 170, 8.4)])],
            broll=[("jet_exit", 4.7, 5.9, 7.0), (PHONE, 16.0, 18.1)], bw=[(27.8, 30.4)],
            tones={"success": "green", "succeed": "green", "star": "gold", "movie": "gold", "afraid": "red"},
            bar="What he had to unlearn"),
    6: dict(segs=[(0.0, 58.4)], hook=("the people that gonna support you", "you have no idea they even exist"),
            kt=[(17.0, 18.6, [("your main", "w", 60, 250, 110, 17.0), ("supporters", "r", 44, 350, 150, 17.9)])],
            broll=[(PHONE, 19.2, 20.4), ("jet_exit", 32.9, 34.8, 2.0), ("beach_eating", 48.8, 50.4, 0.0)], bw=[(30.6, 32.6)],
            tones={"support": "green", "supporters": "green", "work": "green", "big": "gold"},
            bar="Support comes from strangers"),
    7: dict(segs=[(0.0, 49.45)], hook=("life is really", "pay to play"),
            kt=[(19.1, 20.8, [("reality", "r", 44, 280, 170, 19.2)])], impact=(0,),
            explain=[("flow", 24.8, 29.6, [("bill", "money", "o", 25.8), ("cap", "information", "", 27.1), ("speed", "faster", "g", 29.0)])],
            broll=[(PHONE, 5.7, 6.9), ("new_car", 42.4, 44.2, 2.0), ("jet_exit", 46.5, 48.1, 8.0)], bw=[(10.0, 19.1)],
            tones={"pay": "gold", "play": "green", "information": "green", "faster": "green", "hurt": "red", "money": "gold"},
            bar="Nobody owes you anything"),
    8: dict(segs=[(41.1, 42.95), (0.0, 46.9)], hook=("no handouts", "no excuses"),
            kt=[(25.0, 26.6, [("there is", "w", 60, 250, 110, 25.1), ("no excuse", "L", 44, 350, 150, 25.7)])],
            broll=[("hotel_arrival", 8.3, 9.7, 4.0), ("jet_exit", 22.0, 23.4, 4.0), ("new_car", 45.5, 46.9, 3.0)], bw=[(28.1, 29.6)],
            tones={"handouts": "red", "excuses": "red", "excuse": "red", "worse": "red", "made": "green", "further": "green"},
            bar="There is no excuse"),
    9: dict(segs=[(23.7, 24.95), (0.0, 32.3)], hook=("there's no", "secret formula"),
            kt=[(16.4, 18.1, [("snap of a", "w", 60, 250, 110, 16.5), ("finger", "R", 44, 340, 200, 17.1)])],
            broll=[("hotel_entrance", 27.2, 28.3, 6.0), ("jet_exit", 30.4, 32.3, 3.0)], bw=[],
            tones={"decide": "green", "change": "green", "formula": "gold", "different": "green", "forever": "green"},
            bar="No secret formula"),
    10: dict(segs=[(12.9, 15.25), (0.0, 47.9)], hook=("hang around nine millionaires", "you'll be the 10th one"),
             explain=[("crowd", 13.0, 17.6, dict(top=("nine millionaires", 13.4), first=13.5, hero=("the 10th one", 14.8)))],
             kt=[(45.9, 47.9, [("believe in", "w", 60, 250, 110, 46.0), ("yourself", "r", 44, 350, 150, 46.4)])],
             broll=[("jet_exit", 21.0, 22.7, 6.5), ("club_rooftop", 38.1, 39.7, 1.0)], bw=[(31.7, 37.1)],
             tones={"millionaires": "gold", "millionaire": "gold", "10th": "gold", "believe": "green", "surroundings": "red"},
             bar="Why you don't believe in yourself"),
    11: dict(segs=[(36.8, 37.95), (0.0, 53.2)], hook=("don't tell people", "your goals"),
             kt=[(17.2, 18.9, [("separate", "w", 60, 250, 110, 17.3), ("yourself", "r", 44, 350, 150, 17.7)])],
             broll=[("club_lounge", 19.4, 21.0, 0.5), ("hotel_entrance", 46.5, 48.9, 8.0), ("jet_exit", 50.3, 53.2, 6.0)],
             bw=[(14.0, 16.3)],
             tones={"separate": "green", "goals": "gold", "habits": "green", "lost": "red", "believe": "green"},
             bar="Protect your goals"),
}


def build(n: int, inserts: bool = True) -> None:
    spec = CLIPS[n]
    c = M.Cut(f"clip_{n:03d}", [(a, b, a) for a, b in spec["segs"]])
    a = c.am
    cold = c.starts[1] if len(spec["segs"]) > 1 else 0.0
    open_end = cold or 3.0
    scale = [(0, 1.04), (max(open_end - .05, .5), 1.10), (open_end, 1.0)]
    for _s, _e, items in spec["kt"]:
        scale += S.punch(a(items[-1][-1]), 1.1, 1.03, .5, back=.3)
    scale = sorted(scale) + [(c.dur, 1.06)]
    over, sfx = [], ([("whoosh_simple", open_end - .05, -28)] if cold else [])
    for i, (who, s0, s1, *off) in enumerate(spec["broll"]):
        m0, m1 = a(s0), min(a(s1), c.dur)
        if isinstance(who, tuple):
            over.append(lambda i=i, who=who, m0=m0, m1=m1: M.broll(f"d{n}_{i}", who[0], who[1], m0, m1))
        else:
            over.append(lambda who=who, m0=m0, m1=m1, o=(off[0] if off else 0.0): M.broll_id(who, m0, m1, offset=o))
        sfx.append(("swoosh_fast", m0 - .05, -29))
    for i, (s0, s1) in enumerate(spec["bw"]):
        over.append(M.bw(f"bw{i}", a(s0), a(s1)))
        sfx.append(("whoosh_cinematic", a(s0), -31))
    canvas = [M.hook(*spec["hook"], 0, max(open_end, MIN_HOOK_S))]
    for i, (s0, s1, items) in enumerate(spec["kt"]):
        placed = [(t, k, x, y, fs, a(d)) for t, k, x, y, fs, d in items]
        hit = a(items[-1][-1])
        if i in spec.get("impact", ()):
            last = (len(items) - 1,)
            canvas += [K.kt(f"kt{i}", a(s0), min(a(s1), c.dur), placed, scramble=last, hits=last), K.flash(f"fl{i}", hit)]
            sfx += K.impact_sfx(hit)
        else:
            canvas.append(M.kt(f"kt{i}", a(s0), min(a(s1), c.dur), placed))
            sfx.append(("hit_soft", hit, -30))
    for i, (kind, s0, s1, args) in enumerate(spec.get("explain", []) if inserts else []):
        m0, m1 = a(s0), a(s1)

        def loc(t, m0=m0):
            return round(a(t) - m0, 3)
        if kind == "flow":
            canvas.append(X.flow(f"xp{i}", m0, m1, [(icon, word, tone, loc(t)) for icon, word, tone, t in args]))
        elif kind == "crowd":
            canvas.append(X.crowd(f"xp{i}", m0, m1, (args["top"][0], loc(args["top"][1])), (args["hero"][0], loc(args["hero"][1])),
                                  loc(args["first"])))
        else:
            r0, r1 = args["run"]
            canvas.append(X.timeline(f"xp{i}", m0, m1, (args["top"][0], loc(args["top"][1])),
                                     (args["bottom"][0], loc(args["bottom"][1])), (loc(r0), r1)))
        sfx.append(("whoosh_simple", m0 - .05, -29))
    sfx = sorted(sfx, key=lambda s: s[1])
    M.write(M.build(f"deserve_{n:03d}", c, LEFT, scale, over, canvas, spec["tones"], sfx, spec["bar"], SERIES_CSS + X.EXPLAIN_CSS + K.MOTION_CSS), c, sfx)


if __name__ == "__main__":
    for key in (CLIPS if sys.argv[1] == "all" else [int(sys.argv[1])]):
        build(key, inserts="sans-insert" not in sys.argv)
