"""Gabarits des motions (src/clipper/motions/<id>.html) : paramètres validés, page HTML et instants internes.

Chaque gabarit est dessiné pour la bande d'image de 1080x1090 (cadre à barres noires) et mis à l'échelle à la taille
voulue. Les instants internes (`start`, `item`, `peak`, `end`) sont calculés ici, à partir des paramètres : ce sont eux
qui placent les effets sonores du catalogue, à l'image près."""
import html
import math
import random
from collections.abc import Callable, Sequence
from pathlib import Path
from string import Template
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, model_validator

from clipper.styles import Tones

TEMPLATES_DIR = Path(__file__).with_name("motions")
STAGE_WIDTH, STAGE_HEIGHT = 1080, 1090
HALF_HEIGHT = STAGE_HEIGHT // 2
EXIT_S = 0.32
FONT_FILES = ("ariblk.ttf", "segoeuib.ttf", "segoeui.ttf", "georgiab.ttf", "georgiaz.ttf", "segoeprb.ttf", "courbd.ttf")
EventAt = Literal["start", "item", "peak", "end"]
Tone = Literal["green", "red", "white"]
TONE_DARK = {"green": "#0f7a37", "red": "#8c1616", "white": "#8a8f99"}
TONE_GLOW = {"green": "rgba(43, 255, 107, 0.35)", "red": "rgba(255, 59, 59, 0.35)", "white": "rgba(255, 255, 255, 0.2)"}


class MotionEvent(NamedTuple):
    at: EventAt
    t: float


class MotionPage(NamedTuple):
    body: str
    events: tuple[MotionEvent, ...]


class _Params(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


def _text(value: str) -> str:
    return html.escape(value, quote=True)


def _fill(template_id: str, **slots: object) -> str:
    return Template((TEMPLATES_DIR / f"{template_id}.html").read_text(encoding="utf-8")).substitute(
        {key: str(value) for key, value in slots.items()})


def _tone_css(tone: str) -> str:
    return "#ffffff" if tone == "white" else f"var(--{tone})"


# ---- Checklist -------------------------------------------------------------------------------------------------

CHECK_DELAY_S = 0.25
CHECK_PATH = "M9 25 L20 36 L40 12"
CROSS_PATH = "M12 12 L36 36 M36 12 L12 36"


class ChecklistItem(_Params):
    label: str = Field(min_length=1, max_length=26)
    at_s: float = Field(ge=0)
    mark: Literal["check", "cross"] = "check"


class ChecklistParams(_Params):
    title: str = Field(default="", max_length=24)
    items: tuple[ChecklistItem, ...] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def _in_order(self) -> "ChecklistParams":
        times = [item.at_s for item in self.items]
        if times != sorted(times):
            raise ValueError("les éléments de la liste doivent apparaître dans l'ordre")
        return self


def build_checklist(params: ChecklistParams, duration: float) -> MotionPage:
    rows, events = [], [MotionEvent("start", 0.0)]
    for index, item in enumerate(params.items):
        check = item.at_s + CHECK_DELAY_S
        tone = "var(--green)" if item.mark == "check" else "var(--red)"
        path = CHECK_PATH if item.mark == "check" else CROSS_PATH
        rows.append(f'<div class="row{" first" if index == 0 else ""} {item.mark}" '
                    f'style="--t:{item.at_s:.3f}s;--c:{check:.3f}s;--tone:{tone}">'
                    f'<div class="box"><span class="fill"></span><svg viewBox="0 0 48 48"><path d="{path}"/></svg>'
                    f'</div><div class="label">{_text(item.label)}</div></div>')
        events.append(MotionEvent("item", check))
    if len(params.items) > 1:
        events.append(MotionEvent("end", params.items[-1].at_s + CHECK_DELAY_S + 0.4))
    head = f'<div class="head"><i></i>{_text(params.title)}</div>' if params.title else ""
    dense = len(params.items) > 3
    body = _fill("checklist", head=head, rows="\n    ".join(rows), dense=" dense" if dense else "",
                 label_size=42 if dense else 48)
    return MotionPage(body, _within(events, duration))


# ---- Chart Grow ------------------------------------------------------------------------------------------------

PLOT_HEIGHT = 320
BAR_TOP_ROOM = 74
GROW_S = 0.82
PLOT_WIDTH = 840


class ChartBar(_Params):
    label: str = Field(min_length=1, max_length=12)
    value: float = Field(ge=0)
    at_s: float = Field(ge=0)
    tone: Tone = "white"
    text: str = Field(default="", max_length=10)


class ChartParams(_Params):
    title: str = Field(default="", max_length=28)
    prefix: str = Field(default="", max_length=3)
    suffix: str = Field(default="", max_length=4)
    bars: tuple[ChartBar, ...] = Field(min_length=2, max_length=4)

    @model_validator(mode="after")
    def _usable(self) -> "ChartParams":
        if max(bar.value for bar in self.bars) <= 0:
            raise ValueError("au moins une valeur doit être positive")
        return self


def _shown_value(bar: ChartBar, params: ChartParams) -> str:
    if bar.text:
        return bar.text
    number = f"{bar.value:,.0f}" if bar.value >= 1000 or bar.value == int(bar.value) else f"{bar.value:g}"
    return f"{params.prefix}{number}{params.suffix}"


def _css_string(value: str) -> str:
    """Chaîne CSS entre apostrophes, utilisable dans un attribut style="…" (les guillemets fermeraient l'attribut)."""
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'").replace('"', "&quot;") + "'"


def build_chart_grow(params: ChartParams, duration: float) -> MotionPage:
    count = len(params.bars)
    gap = 46 if count < 4 else 34
    bar_width = min(210, (PLOT_WIDTH - gap * (count - 1)) // count)
    peak = max(bar.value for bar in params.bars)
    bars, keyframes, events = [], [], [MotionEvent("start", 0.0)]
    for index, bar in enumerate(params.bars):
        height = max(round((PLOT_HEIGHT - BAR_TOP_ROOM) * bar.value / peak), 8)
        target = round(bar.value)
        keyframes.append(f"@keyframes cg-count-{index} {{ from {{ --n: 0; }} to {{ --n: {target}; }} }}")
        count_style = (f"--prefix:{_css_string(params.prefix)};--suffix:{_css_string(params.suffix)};"
                       f"animation:cg-count-{index} {GROW_S * 1000:.0f}ms var(--ease-expo) {bar.at_s:.3f}s both,"
                       f"cg-hide 1ms linear {bar.at_s + GROW_S:.3f}s both")
        bars.append(f'<div class="col" style="--t:{bar.at_s:.3f}s;--h:{height}px;--tone:{_tone_css(bar.tone)};'
                    f'--tone-dark:{TONE_DARK[bar.tone]};--glow:{TONE_GLOW[bar.tone]}">'
                    f'<div class="bar"></div><div class="val"><span class="count" style="{count_style}"></span>'
                    f'<span class="final">{_text(_shown_value(bar, params))}</span></div>'
                    f'<div class="label">{_text(bar.label)}</div></div>')
        events.append(MotionEvent("item", bar.at_s))
    events.append(MotionEvent("end", params.bars[-1].at_s + GROW_S))
    title = f'<div class="title">{_text(params.title)}</div>' if params.title else ""
    body = _fill("chart_grow", plot_height=PLOT_HEIGHT, gap=gap, bar_width=bar_width, grid_step=PLOT_HEIGHT // 5,
                 count_keyframes="\n  ".join(keyframes), title=title, bars="\n      ".join(bars))
    return MotionPage(body, _within(events, duration))


# ---- Headline Wipe ---------------------------------------------------------------------------------------------

LINE_STAGGER_S = 0.12
WIPE_LAND_S = 0.24


class HeadlineParams(_Params):
    kicker: str = Field(default="", max_length=18)
    lines: tuple[str, ...] = Field(min_length=1, max_length=2)
    highlight: str = Field(default="", max_length=18)
    tone: Literal["green", "red"] = "green"

    @model_validator(mode="after")
    def _short_lines(self) -> "HeadlineParams":
        if any(not 0 < len(line) <= 18 for line in self.lines):
            raise ValueError("chaque ligne du titre fait de 1 à 18 caractères")
        return self


def _highlighted(line: str, highlight: str) -> str:
    if not highlight:
        return _text(line)
    words = [f'<span class="hl">{_text(w)}</span>' if w.lower().strip(".,!?") == highlight.lower() else _text(w)
             for w in line.split(" ")]
    return " ".join(words)


def build_headline_wipe(params: HeadlineParams, duration: float) -> MotionPage:
    longest = max(len(line) for line in params.lines)
    size = min(112, round(940 / (0.78 * longest)))
    lines = [f'<div class="line" style="--t:{i * LINE_STAGGER_S:.3f}s"><span class="txt">'
             f'{_highlighted(line, params.highlight)}</span><i class="wipe"></i></div>'
             for i, line in enumerate(params.lines)]
    landed = (len(params.lines) - 1) * LINE_STAGGER_S + WIPE_LAND_S
    kicker = f'<div class="kicker">{_text(params.kicker)}</div>' if params.kicker else ""
    body = _fill("headline_wipe", size=size, kicker_at=f"{landed + 0.1:.3f}s", rule_at=f"{landed + 0.2:.3f}s",
                 tone=params.tone, kicker=kicker, lines="\n    ".join(lines))
    return MotionPage(body, _within([MotionEvent("start", 0.0), MotionEvent("peak", WIPE_LAND_S)], duration))


# ---- Doodle Boil -----------------------------------------------------------------------------------------------

BOIL_CYCLE_MS = 250
BOIL_JITTER_PX = 4.0
HAND_CHAR_PX = 36
LABEL_MARGIN_PX = 24
DOODLE_COLORS = {"yellow": "var(--marker)", "white": "#ffffff", "green": "var(--green)", "red": "var(--red)"}


class DoodleMark(_Params):
    shape: Literal["circle", "arrow", "underline", "sparkles"]
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(default=0.3, gt=0, le=1)
    h: float = Field(default=0.2, gt=0, le=1)
    color: Literal["yellow", "white", "green", "red"] = "yellow"
    label: str = Field(default="", max_length=16)
    at_s: float = Field(default=0.0, ge=0)


class DoodleParams(_Params):
    marks: tuple[DoodleMark, ...] = Field(min_length=1, max_length=2)
    seed: int = 3


Point = tuple[float, float]


def _circle_points(mark: DoodleMark) -> list[Point]:
    cx, cy = mark.x * STAGE_WIDTH, mark.y * STAGE_HEIGHT
    rx, ry = mark.w * STAGE_WIDTH / 2, mark.h * STAGE_HEIGHT / 2
    turns = 1.12
    return [(cx + rx * (1 + 0.04 * k / 36) * math.cos(-2.1 + 2 * math.pi * turns * k / 36),
             cy + ry * (1 - 0.05 * k / 36) * math.sin(-2.1 + 2 * math.pi * turns * k / 36)) for k in range(37)]


def _arrow_points(mark: DoodleMark) -> list[list[Point]]:
    tip = (mark.x * STAGE_WIDTH, mark.y * STAGE_HEIGHT)
    tail = (tip[0] + mark.w * STAGE_WIDTH, tip[1] + mark.h * STAGE_HEIGHT)
    bend = ((tip[0] + tail[0]) / 2 + 0.18 * (tail[1] - tip[1]), (tip[1] + tail[1]) / 2 - 0.18 * (tail[0] - tip[0]))
    shaft = [((1 - s) ** 2 * tail[0] + 2 * (1 - s) * s * bend[0] + s ** 2 * tip[0],
              (1 - s) ** 2 * tail[1] + 2 * (1 - s) * s * bend[1] + s ** 2 * tip[1]) for s in (k / 14 for k in range(15))]
    angle = math.atan2(tip[1] - shaft[-3][1], tip[0] - shaft[-3][0])
    head = [(tip[0] - 46 * math.cos(angle - 0.5), tip[1] - 46 * math.sin(angle - 0.5)), tip,
            (tip[0] - 46 * math.cos(angle + 0.5), tip[1] - 46 * math.sin(angle + 0.5))]
    return [shaft, head]


def _underline_points(mark: DoodleMark) -> list[Point]:
    left, y = (mark.x - mark.w / 2) * STAGE_WIDTH, mark.y * STAGE_HEIGHT
    width = mark.w * STAGE_WIDTH
    return [(left + width * k / 12, y + 6 * math.sin(k * 0.9)) for k in range(13)] + \
        [(left + width * (1 - k / 12) * 0.85 + width * 0.1, y + 18 + 4 * math.sin(k)) for k in range(13)]


def _sparkle_points(mark: DoodleMark) -> list[list[Point]]:
    cx, cy = mark.x * STAGE_WIDTH, mark.y * STAGE_HEIGHT
    strokes = []
    for index, (dx, dy, size) in enumerate(((-0.6, -0.5, 34), (0.55, -0.7, 26), (0.7, 0.3, 30))):
        x, y = cx + dx * mark.w * STAGE_WIDTH / 2, cy + dy * mark.h * STAGE_HEIGHT / 2
        strokes += [[(x, y - size), (x, y + size)], [(x - size, y), (x + size, y)]]
        if index == 0:
            strokes.append([(x - size * 0.6, y - size * 0.6), (x + size * 0.6, y + size * 0.6)])
    return strokes


def _strokes(mark: DoodleMark) -> list[list[Point]]:
    if mark.shape == "circle":
        return [_circle_points(mark)]
    if mark.shape == "arrow":
        return _arrow_points(mark)
    if mark.shape == "underline":
        return [_underline_points(mark)]
    return _sparkle_points(mark)


def _path(points: Sequence[Point]) -> str:
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def _length(points: Sequence[Point]) -> float:
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def _label_position(mark: DoodleMark) -> Point:
    """Centre de l'étiquette manuscrite, au bout de la flèche ou sous la forme, gardée entière dans l'image."""
    if mark.shape == "arrow":
        x, y = (mark.x + mark.w) * STAGE_WIDTH, (mark.y + mark.h) * STAGE_HEIGHT + 50
    else:
        x, y = mark.x * STAGE_WIDTH, (mark.y + mark.h / 2) * STAGE_HEIGHT + 70
    half_width = len(mark.label) * HAND_CHAR_PX / 2 + LABEL_MARGIN_PX
    return min(max(x, half_width), STAGE_WIDTH - half_width), y


def build_doodle_boil(params: DoodleParams, duration: float) -> MotionPage:
    rng = random.Random(params.seed)
    repeat = max(math.ceil(duration * 1000 / BOIL_CYCLE_MS), 1)
    groups, labels, events = [], [], []
    for mark in params.marks:
        strokes = _strokes(mark)
        draw_s = min(0.2 + _length([p for s in strokes for p in s]) / 2400, 0.7)
        colour = DOODLE_COLORS[mark.color]
        for variant in range(3):
            paths = []
            for stroke in strokes:
                jittered = [(x + rng.uniform(-BOIL_JITTER_PX, BOIL_JITTER_PX),
                             y + rng.uniform(-BOIL_JITTER_PX, BOIL_JITTER_PX)) for x, y in stroke]
                paths.append(f'<path d="{_path(jittered)}" style="--len:{_length(jittered) + 4:.0f};'
                             f'--t:{mark.at_s:.3f}s;--draw:{draw_s * 1000:.0f}ms;stroke:{colour}"/>')
            phase = mark.at_s * 1000 + variant * BOIL_CYCLE_MS / 3
            groups.append(f'<g class="v" style="--phase:{phase:.0f}ms">{"".join(paths)}</g>')
        if mark.label:
            x, y = _label_position(mark)
            labels.append(f'<div class="label" style="left:{x:.0f}px;top:{y:.0f}px;--c:{colour};'
                          f'--t:{mark.at_s + draw_s:.3f}s">{_text(mark.label)}</div>')
        events.append(MotionEvent("start", mark.at_s))
    body = _fill("doodle_boil", boil_cycle=BOIL_CYCLE_MS, boil_repeat=repeat, paths="".join(groups),
                 labels="\n  ".join(labels))
    return MotionPage(body, _within(events, duration))


# ---- Phone Mockup ----------------------------------------------------------------------------------------------

TYPING_S = 0.55
FLOAT_S = 2.4
PHONE_SCALE = 0.7
APP_GLYPH = ('<svg viewBox="0 0 34 34"><rect x="4" y="9" width="26" height="18" rx="4" fill="none" stroke="#031109" '
             'stroke-width="3.5"/><path d="M4 15h26" stroke="#031109" stroke-width="3.5"/></svg>')


class PhoneItem(_Params):
    at_s: float = Field(ge=0)
    title: str = Field(default="", max_length=24)
    text: str = Field(default="", max_length=60)
    side: Literal["left", "right"] = "left"
    big: bool = False

    @model_validator(mode="after")
    def _has_text(self) -> "PhoneItem":
        if not (self.title or self.text):
            raise ValueError("un élément de l'écran a un titre ou un texte")
        return self


class PhoneParams(_Params):
    screen: Literal["notifications", "chat"]
    app: str = Field(default="Wallet", min_length=1, max_length=14)
    contact: str = Field(default="", max_length=16)
    side: Literal["left", "right"] = "right"
    tone: Literal["green", "red"] = "green"
    items: tuple[PhoneItem, ...] = Field(min_length=1, max_length=4)


def _notifications(params: PhoneParams) -> str:
    cards = [f'<div class="note" style="--t:{item.at_s:.3f}s"><div class="icon">{APP_GLYPH}</div><div>'
             f'<div class="app"><span>{_text(params.app)}</span><span>now</span></div>'
             f'<div class="ntitle{" big" if item.big else ""}">{_text(item.title)}</div>'
             f'<div class="ntext">{_text(item.text)}</div></div></div>' for item in params.items]
    return ('<div class="clock">9:41</div><div class="date">Saturday</div>'
            f'<div class="stack">{"".join(cards)}</div>')


def _chat(params: PhoneParams) -> str:
    initials = "".join(part[0] for part in params.contact.split()[:2]).upper() or "?"
    bubbles = []
    for item in params.items:
        if item.side == "left":
            typing = max(item.at_s - TYPING_S, 0.0)
            bubbles.append(f'<div class="typing" style="--t:{typing:.3f}s;--d:{(item.at_s - typing) * 1000:.0f}ms">'
                           '<i></i><i></i><i></i></div>')
        bubbles.append(f'<div class="bubble {item.side}" style="--t:{item.at_s:.3f}s">{_text(item.text or item.title)}'
                       '</div>')
    return (f'<div class="head"><div class="avatar">{_text(initials)}</div><div class="who">{_text(params.contact)}'
            f'</div></div><div class="thread">{"".join(bubbles)}</div>')


def build_phone_mockup(params: PhoneParams, duration: float) -> MotionPage:
    screen = _notifications(params) if params.screen == "notifications" else _chat(params)
    repeat = max(math.floor((duration - 0.68) / FLOAT_S), 1)
    body = _fill("phone_mockup", side=params.side, phone_scale=PHONE_SCALE, float_s=FLOAT_S, float_repeat=repeat,
                 tone=params.tone, screen=screen)
    events = [MotionEvent("start", 0.0), *(MotionEvent("item", item.at_s) for item in params.items)]
    return MotionPage(body, _within(events, duration))


# ---- Glass Type ------------------------------------------------------------------------------------------------

WORD_STAGGER_S = 0.07


class GlassParams(_Params):
    kicker: str = Field(default="", max_length=22)
    text: str = Field(min_length=1, max_length=70)
    highlight: tuple[str, ...] = ()
    tone: Literal["green", "red"] = "green"
    at_s: float = Field(default=0.25, ge=0)


def build_glass_type(params: GlassParams, duration: float) -> MotionPage:
    marked = {word.lower() for word in params.highlight}
    words = []
    for index, word in enumerate(params.text.split()):
        highlighted = word.lower().strip(".,!?\"'") in marked
        words.append(f'<span class="w{" hl" if highlighted else ""}" '
                     f'style="--t:{params.at_s + index * WORD_STAGGER_S:.3f}s">{_text(word)}</span>')
    size = 62 if len(params.text) <= 36 else 52
    kicker = f'<div class="kicker"><i></i>{_text(params.kicker)}</div>' if params.kicker else ""
    body = _fill("glass_type", size=size, tone=params.tone, kicker=kicker, words="".join(words))
    return MotionPage(body, _within([MotionEvent("start", 0.0)], duration))


# ---- Orbit -----------------------------------------------------------------------------------------------------

ORBIT_SHARE = 0.32


class OrbitItem(_Params):
    label: str = Field(min_length=1, max_length=14)
    at_s: float = Field(ge=0)


class OrbitParams(_Params):
    center: str = Field(default="", max_length=12)
    x: float = Field(default=0.5, ge=0, le=1)
    y: float = Field(default=0.3, ge=0, le=1)
    rx: float = Field(default=0.36, gt=0, le=0.5)
    ry: float = Field(default=0.16, gt=0, le=0.5)
    tone: Literal["green", "red"] = "green"
    items: tuple[OrbitItem, ...] = Field(min_length=3, max_length=6)


def _ellipse_path(cx: float, cy: float, rx: float, ry: float) -> str:
    return (f"M {cx - rx:.1f} {cy:.1f} A {rx:.1f} {ry:.1f} 0 1 1 {cx + rx:.1f} {cy:.1f} "
            f"A {rx:.1f} {ry:.1f} 0 1 1 {cx - rx:.1f} {cy:.1f} Z")


def build_orbit(params: OrbitParams, duration: float) -> MotionPage:
    cx, cy = params.x * STAGE_WIDTH, params.y * STAGE_HEIGHT
    rx, ry = params.rx * STAGE_WIDTH, params.ry * STAGE_HEIGHT
    track = _ellipse_path(cx, cy, rx, ry)
    satellites = []
    for index, item in enumerate(params.items):
        start = 100 * index / len(params.items)
        satellites.append(f'<div class="sat" style="--from:{start:.1f}%;--to:{start + 100 * ORBIT_SHARE:.1f}%">'
                          f'<div class="pill" style="--t:{item.at_s:.3f}s"><i></i>{_text(item.label)}</div></div>')
    core = 300 if params.center else 0
    center = (f'{_text(params.center)}' if params.center else "")
    body = _fill("orbit", ring_left=f"{cx - rx:.0f}", ring_top=f"{cy - ry:.0f}", ring_w=f"{2 * rx:.0f}",
                 ring_h=f"{2 * ry:.0f}", core_left=f"{cx - core / 2:.0f}", core_top=f"{cy - core / 2:.0f}", core=core,
                 core_size=64 if len(params.center) <= 6 else 46, track=track, travel_s=f"{duration:g}",
                 tone=params.tone, glow=TONE_GLOW[params.tone], satellites="".join(satellites), center=center)
    if not params.center:
        body = body.replace('<div class="core"></div>', "")
    events = [MotionEvent("start", 0.0), *(MotionEvent("item", item.at_s) for item in params.items)]
    return MotionPage(body, _within(events, duration))


# ---- UI World --------------------------------------------------------------------------------------------------

UI_SLOTS = ((0.21, 0.13), (0.79, 0.11), (0.19, 0.42), (0.81, 0.4), (0.22, 0.27), (0.78, 0.26))
UI_TILT = (-5, 4, 3, -4, 2, -3)
UI_KINDS = {
    "like": ("#ff3b5c", "#ffe8ec", '<svg viewBox="0 0 38 38"><path d="M19 33 C6 24 3 17 7 11 C10 7 16 7 19 12 C22 7 28 7 '
             '31 11 C35 17 32 24 19 33Z" fill="#ff3b5c"/></svg>', "likes"),
    "followers": ("#2d7dff", "#e6efff", '<svg viewBox="0 0 38 38"><circle cx="19" cy="13" r="7" fill="#2d7dff"/><path '
                  'd="M6 33 C7 24 13 21 19 21 C25 21 31 24 32 33Z" fill="#2d7dff"/></svg>', "followers"),
    "payment": ("#0f9d4a", "#e3f8ea", '<svg viewBox="0 0 38 38"><circle cx="19" cy="19" r="15" fill="#0f9d4a"/><path '
                'd="M11 19.5 L17 25 L27 13" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" '
                'stroke-linejoin="round"/></svg>', "payment received"),
    "views": ("#7a3cff", "#efe8ff", '<svg viewBox="0 0 38 38"><path d="M3 19 C9 9 29 9 35 19 C29 29 9 29 3 19Z" '
              'fill="#7a3cff"/><circle cx="19" cy="19" r="6" fill="#fff"/></svg>', "views"),
    "comment": ("#ff8a00", "#fff1e0", '<svg viewBox="0 0 38 38"><path d="M5 8 H33 V26 H16 L9 32 V26 H5Z" '
                'fill="#ff8a00"/></svg>', "new comment"),
}


class UiCard(_Params):
    kind: Literal["like", "followers", "payment", "views", "comment"]
    text: str = Field(min_length=1, max_length=18)
    top: str = Field(default="", max_length=20)
    at_s: float = Field(ge=0)
    slot: int = Field(ge=0, lt=len(UI_SLOTS))


class UiWorldParams(_Params):
    cards: tuple[UiCard, ...] = Field(min_length=1, max_length=4)

    @model_validator(mode="after")
    def _distinct_slots(self) -> "UiWorldParams":
        slots = [card.slot for card in self.cards]
        if len(slots) != len(set(slots)):
            raise ValueError("deux cartes d'interface ne partagent pas la même place")
        return self


def build_ui_world(params: UiWorldParams, duration: float) -> MotionPage:
    cards, events = [], []
    for card in params.cards:
        foreground, background, icon, label = UI_KINDS[card.kind]
        x, y = UI_SLOTS[card.slot]
        cards.append(f'<div class="slot" style="left:{x * STAGE_WIDTH:.0f}px;top:{y * STAGE_HEIGHT:.0f}px">'
                     f'<div class="card" style="--t:{card.at_s:.3f}s;--r:{UI_TILT[card.slot]}deg;--bg:{background};'
                     f'--fg:{foreground}"><div class="badge">{icon}</div><div class="lines">'
                     f'<div class="top">{_text(card.top or label)}</div><div class="main">{_text(card.text)}</div>'
                     '</div></div></div>')
        events.append(MotionEvent("item", card.at_s))
    repeat = max(math.floor(duration / FLOAT_S), 1)
    body = _fill("ui_world", float_s=FLOAT_S, float_repeat=repeat, cards="\n  ".join(cards))
    return MotionPage(body, _within(sorted(events, key=lambda e: e.t), duration))


# ---- Cover Story -----------------------------------------------------------------------------------------------

COVER_LINE_START_S = 0.42
COVER_LINE_STAGGER_S = 0.14
COVER_LINES_TOP = 250


class CoverLine(_Params):
    kicker: str = Field(default="", max_length=16)
    text: str = Field(min_length=1, max_length=24)


class CoverParams(_Params):
    masthead: str = Field(min_length=2, max_length=10)
    mast_height: int = Field(default=150, ge=80, le=230)
    issue: str = Field(default="", max_length=18)
    price: str = Field(default="", max_length=10)
    headline: str = Field(min_length=1, max_length=28)
    highlight: str = Field(default="", max_length=14)
    lines: tuple[CoverLine, ...] = Field(default=(), max_length=3)
    tone: Literal["green", "red"] = "green"
    seed: int = 5


def _barcode(seed: int) -> str:
    rng = random.Random(seed)
    bars, x = [], 0.0
    while x < 100:
        width = rng.choice((1.2, 1.8, 2.6, 3.4))
        bars.append(f'<rect x="{x:.1f}" y="0" width="{width:.1f}" height="60" fill="#111"/>')
        x += width + rng.choice((1.2, 1.8, 2.4))
    return "".join(bars)


def build_cover_story(params: CoverParams, duration: float) -> MotionPage:
    mast_size = min(params.mast_height, round(960 / (0.68 * len(params.masthead))))
    lines = [f'<div class="cl" style="--t:{COVER_LINE_START_S + i * COVER_LINE_STAGGER_S:.3f}s">'
             f'{f"<b>{_text(line.kicker)}</b>" if line.kicker else ""}<span>{_text(line.text)}</span></div>'
             for i, line in enumerate(params.lines)]
    headline = _text(params.headline)
    if params.highlight and params.highlight in params.headline:
        headline = headline.replace(_text(params.highlight), f"<em>{_text(params.highlight)}</em>", 1)
    head_at = COVER_LINE_START_S + len(params.lines) * COVER_LINE_STAGGER_S
    body = _fill("cover_story", mast_size=mast_size, issue_top=34 + round(mast_size * 0.92), lines_top=COVER_LINES_TOP,
                 head_size=92 if len(params.headline) <= 18 else 72, head_at=f"{head_at:.3f}s", tone=params.tone,
                 masthead=_text(params.masthead), issue=_text(params.issue), price=_text(params.price),
                 lines="".join(lines), headline=headline, barcode=_barcode(params.seed))
    return MotionPage(body, _within([MotionEvent("start", 0.0), MotionEvent("peak", head_at)], duration))


# ---- Paper Cut -------------------------------------------------------------------------------------------------

PAPER_TONES = (("#111111", "#f6f1e6"), ("#f6f1e6", "#1d1d1d"), ("#c8102e", "#f6f1e6"), ("#111111", "#ffe14d"),
               ("#f6f1e6", "#0f7a37"))
PAPER_FONTS = ("'Pop'", "'Serif'", "'Mono'", "'Pop'", "'SerifI'")
LETTER_START_S = 0.38
LETTER_STAGGER_S = 0.06
TYPE_STAGGER_S = 0.045


class PaperParams(_Params):
    title: str = Field(min_length=1, max_length=14)
    subtitle: str = Field(default="", max_length=26)
    seed: int = 11


def _torn_edge(rng: random.Random) -> str:
    top = [(x, rng.uniform(0, 3.5)) for x in range(0, 101, 4)]
    right = [(rng.uniform(97, 100), y) for y in range(4, 97, 8)]
    bottom = [(x, rng.uniform(96, 100)) for x in range(100, -1, -3)]
    left = [(rng.uniform(0, 2.5), y) for y in range(96, 3, -8)]
    return ", ".join(f"{x:.1f}% {y:.1f}%" for x, y in (*top, *right, *bottom, *left))


def build_paper_cut(params: PaperParams, duration: float) -> MotionPage:
    rng = random.Random(params.seed)
    letters, t = [], LETTER_START_S
    for char in params.title.upper():
        if char == " ":
            letters.append('<span class="ch gap"></span>')
            continue
        background, foreground = rng.choice(PAPER_TONES)
        letters.append(f'<span class="ch" style="--t:{t:.3f}s;--r:{rng.uniform(-7, 7):.1f}deg;'
                       f'--y:{rng.uniform(-8, 8):.0f}px;--bg:{background};--fg:{foreground};'
                       f'--f:{rng.choice(PAPER_FONTS)}">{_text(char)}</span>')
        t += LETTER_STAGGER_S
    typed_start = t + 0.15
    typed = "".join(f'<span style="--t:{typed_start + i * TYPE_STAGGER_S:.3f}s">{_text(c)}</span>'
                    for i, c in enumerate(params.subtitle))
    size = min(118, round(820 / max(len(params.title), 1) / 0.78))
    body = _fill("paper_cut", sheet_h=360 if params.subtitle else 280, tear=_torn_edge(rng), title_top=56,
                 size=size, sub_top=56 + size + 50, letters="".join(letters), typed=typed)
    return MotionPage(body, _within([MotionEvent("start", 0.0)], duration))


# ---- Mouvements de caméra (maquette seulement) -----------------------------------------------------------------

class CameraParams(_Params):
    at_s: float = Field(default=1.0, ge=0)
    focus_x: float = Field(default=0.5, ge=0, le=1)
    focus_y: float = Field(default=0.3, ge=0, le=1)
    factor: float = Field(default=1.35, ge=1.05, le=2.0)
    hold_s: float = Field(default=0.9, gt=0, le=5)


def build_digital_zoom(params: CameraParams, duration: float) -> MotionPage:
    back = params.at_s + params.hold_s
    body = _fill("digital_zoom", fx=f"{params.focus_x * STAGE_WIDTH:.0f}", fy=f"{params.focus_y * STAGE_HEIGHT:.0f}",
                 at=f"{params.at_s:.3f}s", back_at=f"{back:.3f}s", factor=f"{params.factor:g}", glitch_ms=130,
                 scan_ms=260, backdrop_a="$backdrop_a", backdrop_pix="$backdrop_pix")
    return MotionPage(body, _within([MotionEvent("start", params.at_s), MotionEvent("end", back)], duration, 0.0))


def build_zoom_through(params: CameraParams, duration: float) -> MotionPage:
    out_ms, in_ms = 260, 340
    body = _fill("zoom_through", fx=f"{params.focus_x * STAGE_WIDTH:.0f}", fy=f"{params.focus_y * STAGE_HEIGHT:.0f}",
                 out_ms=out_ms, in_ms=in_ms, out_at=f"{params.at_s - out_ms / 1000:.3f}s", cut=f"{params.at_s:.3f}s",
                 burst_at=f"{params.at_s - 0.1:.3f}s", backdrop_a="$backdrop_a", backdrop_b="$backdrop_b")
    return MotionPage(body, _within([MotionEvent("peak", params.at_s)], duration, 0.0))


def build_pull_back_reveal(params: CameraParams, duration: float) -> MotionPage:
    move_ms = round(params.hold_s * 1000)
    body = _fill("pull_back_reveal", fx=f"{params.focus_x * STAGE_WIDTH:.0f}",
                 fy=f"{params.focus_y * STAGE_HEIGHT:.0f}", move_ms=move_ms, start=f"{params.at_s:.3f}s",
                 factor=f"{params.factor:g}", backdrop_a="$backdrop_a")
    return MotionPage(body, _within([MotionEvent("start", params.at_s),
                                     MotionEvent("end", params.at_s + params.hold_s * 0.55)], duration, 0.0))


# ---- Registre et pages -----------------------------------------------------------------------------------------

Builder = Callable[[BaseModel, float], MotionPage]
TEMPLATES: dict[str, tuple[type[_Params], Builder]] = {
    "checklist": (ChecklistParams, build_checklist),
    "chart_grow": (ChartParams, build_chart_grow),
    "headline_wipe": (HeadlineParams, build_headline_wipe),
    "doodle_boil": (DoodleParams, build_doodle_boil),
    "phone_mockup": (PhoneParams, build_phone_mockup),
    "glass_type": (GlassParams, build_glass_type),
    "orbit": (OrbitParams, build_orbit),
    "ui_world": (UiWorldParams, build_ui_world),
    "cover_story": (CoverParams, build_cover_story),
    "paper_cut": (PaperParams, build_paper_cut),
    "digital_zoom": (CameraParams, build_digital_zoom),
    "zoom_through": (CameraParams, build_zoom_through),
    "pull_back_reveal": (CameraParams, build_pull_back_reveal),
}
CAMERA_TEMPLATES = frozenset({"digital_zoom", "zoom_through", "pull_back_reveal"})
HALF_TEMPLATES = frozenset({"checklist", "chart_grow", "headline_wipe", "glass_type", "paper_cut"})


def stage_size(template_id: str) -> tuple[int, int]:
    """Taille de dessin d'un gabarit : la demi-bande du haut (présentateur dessous) ou la bande entière."""
    return (STAGE_WIDTH, HALF_HEIGHT) if template_id in HALF_TEMPLATES else (STAGE_WIDTH, STAGE_HEIGHT)


def _within(events: Sequence[MotionEvent], duration: float, margin: float = EXIT_S) -> tuple[MotionEvent, ...]:
    """Instants internes, qui doivent tomber avant la sortie en fondu (`margin`, nulle pour un mouvement de caméra)."""
    late = [e for e in events if e.t > duration - margin + 1e-6]
    if late:
        raise ValueError(f"instant {late[0].at} à {late[0].t:.2f} s après la fin de la motion ({duration:g} s)")
    return tuple(MotionEvent(e.at, round(e.t, 3)) for e in events)


def build_motion(template_id: str, params: dict, duration: float) -> MotionPage:
    """Valide les paramètres d'une motion et rend son fragment HTML et ses instants internes."""
    if template_id not in TEMPLATES:
        raise ValueError(f"pas de gabarit pour la motion « {template_id} »")
    model, builder = TEMPLATES[template_id]
    return builder(model.model_validate(params), duration)


def _stage_fit(width: int, height: int, stage: tuple[int, int]) -> tuple[float, float, float]:
    scale = min(width / stage[0], height / stage[1])
    return scale, (width - stage[0] * scale) / 2, (height - stage[1] * scale) / 2


def base_css(tones: Tones, width: int, height: int, duration: float, stage: tuple[int, int]) -> str:
    scale, left, top = _stage_fit(width, height, stage)
    return Template((TEMPLATES_DIR / "_base.css").read_text(encoding="utf-8")).substitute(
        green=tones.green.color, red=tones.red.color, stage_left=f"{left:.1f}px", stage_top=f"{top:.1f}px",
        stage_width=stage[0], stage_height=stage[1], stage_scale=f"{scale:.5f}",
        exit_at=f"{max(duration - EXIT_S, 0):.3f}s")


DRIVER_SCRIPT = ("<script>for (const a of document.getAnimations()) { const t = a.effect.getTiming(); "
                 "a.effect.updateTiming({ delay: t.delay }); }</script>")


def needs_driver(source: str) -> bool:
    """Une animation de propriété CSS enregistrée (`@property`, compteur) n'est suivie par HyperFrames que si
    l'API Web Animations a lu chaque animation : sans cela, le compteur ne s'affiche jamais."""
    return "@property" in source


def production_page(template_id: str, page: MotionPage, tones: Tones, width: int, height: int, duration: float
                    ) -> str:
    """Page HyperFrames autonome, fond transparent, à rendre en WebM alpha ou à poser en calque."""
    css = base_css(tones, width, height, duration, stage_size(template_id))
    driver = f"{DRIVER_SCRIPT}\n" if needs_driver(page.body) else ""
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width={width}, height={height}">\n<title>{template_id}</title>\n'
            f"<style>\n{css}\n</style>\n</head>\n<body>\n"
            f'<div id="root" data-composition-id="{template_id.replace("_", "-")}" data-start="0" data-width="{width}" '
            f'data-height="{height}" data-duration="{duration:g}" data-no-timeline '
            f'style="position:relative;width:{width}px;height:{height}px;overflow:hidden">\n'
            f'<div class="m-stage">\n{page.body}\n</div>\n</div>\n{driver}</body>\n</html>\n')
