"""Les 5 clips motivation (« How I Cut out Distractions to Become a Millionaire at 21 »), montés avec tools/moti.py.
Usage : python tools/build_moti.py 1   (ou 2, 3, 4, 5, all)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import moti as M  # noqa: E402
import soft  # noqa: E402

LEFT = soft.left_for(.36)
R = M.broll


def clip1():
    c = M.Cut("clip_001", [(13.0, 17.05, 13.0), (0.0, 12.95, 0.0), (17.22, 23.9, 17.22)])
    a = c.am
    scale = [(0, 1.30), (3.95, 1.40), (4.05, 1.20), *S.punch(a(8.8), 1.27, 1.2, .25, back=.2), *S.punch(a(10.4), 1.3, 1.2, .25, back=.2),
             *S.punch(a(11.6), 1.33, 1.2, .3, back=.2), (17.0, 1.22), (c.dur, 1.30)]
    over = [lambda: R("c1_walk", "cancun", 252.3, 7.9, 9.1), M.bw("bw-walk", 7.9, 9.1),
            lambda: M.broll_id("jet_exit", 17.6, 19.4, offset=3.0), lambda: R("c1_pool", "pool", 0.0, 20.5, 22.0, zoom="out"),
            M.bw("bw-young", 22.7, c.dur)]
    canvas = [M.hook("who you want to be when you're 25", "start acting like now", 0, 3.9),
              M.kt("ages", a(8.7), 16.95, [("18", "R", 60, 270, 190, a(8.8)), ("20", "R", 400, 270, 190, a(10.4)),
                                         ("16", "R", 740, 270, 190, a(11.6))])]
    tones = {"25": "gold", "now": "green", "18": "gold", "20": "gold", "16": "gold"}
    sfx = [("whoosh_simple", 4.0, -28), ("hit_soft", a(8.8), -31), ("hit_soft", a(10.4), -31), ("hit_soft", a(11.6), -30),
           ("swoosh_fast", 17.55, -29), ("whoosh_cinematic", 22.55, -31)]
    return "moti_001", c, scale, over, canvas, tones, sfx, "His message to every 18 year old"


def clip2():
    c = M.Cut("clip_002", [(17.0, 18.35, 17.0), (0.8, 30.8, 0.8)])
    a = c.am
    scale = [(0, 1.36), (1.35, 1.42), (1.36, 1.2), (11.4, 1.22), *S.punch(a(11.0), 1.3, 1.22, .9, back=.3),
             (a(17.2), 1.24), (a(19.0), 1.34), *S.punch(a(27.0), 1.34, 1.24, .9, back=.3), *S.punch(a(30.6), 1.38, 1.24, .6, back=0),
             (c.dur, 1.38)]
    over = [M.bw("bw-open", 0, 1.35), lambda: M.broll_id("jet_exit", 4.9, 6.6, offset=5.5),
            lambda: R("c2_phone", "cancun", 411.0, 8.2, 9.9), M.bw("bw-bday", a(17.2), a(18.6)),
            lambda: R("c2_car", "newcar", 3.0, 20.8, 22.3), lambda: M.broll_id("hotel_arrival", 25.0, 26.6, offset=1.0)]
    canvas = [M.hook("i missed so many birthdays", "chasing my goals", 0, 3.0),
              M.kt("distract", 11.4, 13.6, [("eliminate", "w", 56, 260, 110, a(11.0)), ("all distractions", "r", 44, 370, 120, a(12.0))]),
              M.kt("leader", a(29.45), c.dur, [("be a", "w", 60, 250, 120, a(29.5)), ("leader", "R", 40, 360, 220, a(30.6))])]
    tones = {"birthdays": "red", "work": "green", "distractions": "red", "sacrifice": "red", "leader": "green", "millionaires": "green"}
    sfx = [("whoosh_simple", 1.3, -28), ("swoosh_fast", 4.85, -29), ("whoosh_simple", 8.15, -30), ("hit_soft", a(11.0), -31),
           ("whoosh_cinematic", a(17.2), -31), ("swoosh_fast", 20.75, -29), ("hit_soft", a(30.6), -29)]
    return "moti_002", c, scale, over, canvas, tones, sfx, "What it cost him to get here"


def clip3():
    c = M.Cut("clip_003", [(19.55, 20.95, 19.55), (1.05, 36.95, 1.05)])
    a = c.am
    scale = [(0, 1.36), (1.4, 1.42), (1.41, 1.2), *S.punch(a(7.7), 1.3, 1.2, .5, back=.3), *S.punch(a(19.6), 1.32, 1.22, 1.0, back=.3),
             (a(29.4), 1.22), (a(33.0), 1.32), *S.punch(a(36.5), 1.4, 1.26, .4, back=0), (c.dur, 1.4)]
    over = [lambda: R("c3_phone", "cancun", 411.5, 12.2, 13.8), lambda: M.broll_id("jet_exit", 16.4, 18.4, offset=1.0),
            lambda: R("c3_hourglass", "hourglass", 2.0, a(21.2) - .05, a(21.2) + 1.75), lambda: R("c3_jet", "jetski", 40.0, a(23.9), a(23.9) + 1.8),
            M.bw("bw-compare", a(29.5), a(32.95))]
    canvas = [M.hook("there's no time limit", "on success", 0, 3.0),
              M.kt("t25", a(7.6), a(9.9), [("when you're", "w", 60, 250, 100, a(7.5)), ("25", "R", 44, 340, 230, a(7.7))]),
              M.kt("now", a(14.6), a(16.0), [("starting", "w", 60, 260, 110, a(14.7)), ("now", "R", 44, 360, 230, a(15.3))]),
              M.kt("meant", a(27.0), a(29.3), [("what's meant", "w", 56, 260, 104, a(27.1)), ("for you", "r", 44, 370, 140, a(27.9))]),
              M.kt("harder", a(35.8), c.dur, [("to go", "w", 60, 250, 120, a(36.2)), ("harder.", "R", 36, 360, 220, a(36.8))])]
    tones = {"success": "green", "advantage": "green", "25": "gold", "hourglass": "gold", "rush": "red", "inspiration": "green", "harder": "green"}
    sfx = [("whoosh_simple", 1.35, -28), ("hit_soft", a(7.7), -31), ("swoosh_fast", 12.15, -29), ("whoosh_simple", 16.35, -30),
           ("tink_glass", a(21.2), -30), ("swoosh_fast", a(23.9) - .05, -29), ("whoosh_cinematic", a(29.5), -31), ("hit_soft", a(36.8), -29)]
    return "moti_003", c, scale, over, canvas, tones, sfx, "There's no time limit on success"


def clip4():
    c = M.Cut("clip_004", [(15.05, 15.95, 15.05), (1.55, 26.25, 1.55)])
    a = c.am
    scale = [(0, 1.36), (.9, 1.42), (.91, 1.2), *S.punch(a(4.4), 1.28, 1.2, .5, back=.3), *S.punch(a(7.8), 1.34, 1.2, .8, back=.3),
             (a(12.2), 1.22), (a(14.4), 1.3), (a(16.2), 1.24), *S.punch(a(19.9), 1.32, 1.24, .9, back=.3), (c.dur, 1.3)]
    over = [M.bw("bw-hard", a(12.25), a(14.45)), lambda: R("c4_car", "newcar", 5.0, a(15.05), a(15.05) + 1.6),
            lambda: R("c4_phone", "cancun", 412.0, a(22.1), a(22.1) + 1.6), lambda: M.broll_id("jet_exit", a(25.15), c.dur, offset=6.5)]
    canvas = [M.hook("getting rich", "is not easy", 0, 2.6),
              M.kt("cut", a(7.6), a(9.4), [("cut it", "w", 60, 250, 120, a(7.8)), ("out", "R", 44, 360, 240, a(8.2))]),
              M.kt("abund", a(25.15), c.dur, [("it's an", "w", 60, 270, 110, a(25.4)), ("abundance", "r", 44, 380, 150, a(25.8))])]
    tones = {"distractions": "red", "completely": "red", "easy": "red", "rich": "green", "abundance": "green"}
    sfx = [("whoosh_simple", .88, -28), ("hit_soft", a(4.4), -31), ("hit_soft", a(8.2), -30), ("whoosh_cinematic", a(12.25), -31),
           ("swoosh_fast", a(15.05) - .05, -29), ("swoosh_fast", a(22.1) - .05, -29), ("riser_swoosh", a(25.15) - .95, -30),
           ("hit_soft", a(25.8), -29)]
    return "moti_004", c, scale, over, canvas, tones, sfx, "Getting rich is not easy"


def clip5():
    c = M.Cut("clip_005", [(7.75, 9.95, 7.75), (2.05, 32.6, 2.05)])
    a = c.am
    scale = [(0, 1.32), (2.15, 1.42), (2.2, 1.2), *S.punch(a(9.0), 1.3, 1.2, .8, back=.3), (a(21.0), 1.22),
             *S.punch(a(23.2), 1.28, 1.22, 1.0, back=.4), *S.punch(a(26.5), 1.32, 1.22, 1.2, back=.4),
             *S.punch(a(30.9), 1.36, 1.24, 1.3, back=0), (c.dur, 1.38)]
    over = [M.bw("bw-neg1", a(10.3), a(13.0)), lambda: R("c5_beach", "beachfood", .2, a(13.6), a(15.25)),
            lambda: M.broll_id("hotel_arrival", a(18.6), a(20.6), offset=0.5), M.bw("bw-neg2", a(21.0), a(29.25)),
            lambda: R("c5_pool", "pool", .3, a(29.4), a(30.9), zoom="out")]
    canvas = [M.hook("how you do anything", "is how you do everything", 0, 2.4),
              M.kt("every", a(7.7), a(10.0), [("how you do anything", "w", 56, 250, 92, a(7.8)), ("is how you do", "w", 56, 345, 92, a(8.8)),
                                             ("everything.", "R", 40, 430, 150, a(9.4))]),
              M.kt("want", a(31.7), c.dur, [("exactly", "w", 60, 250, 110, a(30.9)), ("who you want to be.", "r", 44, 360, 110, a(31.8))])]
    tones = {"everything": "green", "negativity": "red", "positive": "green", "five": "gold", "bad": "red"}
    sfx = [("whoosh_simple", 2.15, -28), ("hit_soft", a(9.4), -31), ("whoosh_cinematic", a(10.3), -31), ("swoosh_fast", a(13.6) - .05, -29),
           ("swoosh_fast", a(18.6) - .05, -29), ("whoosh_cinematic", a(21.0), -32), ("riser_swoosh", a(29.4) - .95, -30),
           ("hit_soft", a(29.4), -29)]
    return "moti_005", c, scale, over, canvas, tones, sfx, "His rule for the next 5 years"


CLIPS = {"1": clip1, "2": clip2, "3": clip3, "4": clip4, "5": clip5}

if __name__ == "__main__":
    for key in (CLIPS if sys.argv[1] == "all" else [sys.argv[1]]):
        name, cut, scale, over, canvas, tones, sfx, bar = CLIPS[key]()
        M.write(M.build(name, cut, LEFT, scale, over, canvas, tones, sfx, bar), cut, sfx)
