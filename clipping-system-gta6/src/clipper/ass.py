import re
from collections.abc import Sequence

from clipper.captions import apply_case, display_text
from clipper.render_models import CaptionEventSpec, CaptionSpec, CardSpec, OverlaySpec
from clipper.styles import CaptionPreset, ColorProfile, OverlayStyle, Styles, Tones, ass_color, opacity_to_alpha
from clipper.tones import tone_of

PLAY_WIDTH, PLAY_HEIGHT = 1080, 1920
LAYER_CARD, LAYER_OVERLAY, LAYER_CAPTION, LAYER_BAR = 6, 8, 10, 12
POP_START_SCALE = 0.8
POP_MS = 90
OVERLAY_POP_START_SCALE = 0.7
OVERLAY_POP_MS = 140
FADE_IN_MS, FADE_OUT_MS = 80, 60
OVERLAY_FADE_MS = 180
REVEAL_MS = 110
REVEAL_BLUR = 6
STYLE_FORMAT = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
                "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding")
EVENT_FORMAT = "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"


def ass_time(seconds: float) -> str:
    centiseconds = round(max(seconds, 0) * 100)
    hours, rest = divmod(centiseconds, 360000)
    minutes, rest = divmod(rest, 6000)
    secs, cents = divmod(rest, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{cents:02d}"


def _ms(seconds: float) -> int:
    return max(round(seconds * 1000), 0)


def _style(name: str, font: str, size: float, primary: str, secondary: str, outline_colour: str, back: str,
           bold: bool, border_style: int, outline: float, shadow: float, margin: int) -> str:
    return (f"Style: {name},{font},{size:g},{primary},{secondary},{outline_colour},{back},{-1 if bold else 0},"
            f"0,0,0,100,100,0,0,{border_style},{outline:g},{shadow:g},5,{margin},{margin},0,1")


def _side_margin(styles: Styles) -> int:
    zone = styles.identity.safe_zone
    return round(PLAY_WIDTH * max(zone.left, zone.right))


def _overlay_colours(style: OverlayStyle, colors: ColorProfile, box_alpha: int) -> tuple[str, str, int, float]:
    text = {"primary": colors.primary, "accent": colors.accent, "dark": colors.box}[style.text_color]
    if style.box == "none":
        return ass_color(text), ass_color(colors.stroke), 1, style.stroke_px
    box = {"dark": colors.box, "light": colors.primary}.get(style.box, colors.accent)
    return ass_color(text), ass_color(box, box_alpha), 3, style.box_padding_px


def _styles_section(styles: Styles, colors: ColorProfile, preset: CaptionPreset) -> list[str]:
    identity, margin = styles.identity, _side_margin(styles)
    shadow = ass_color(colors.shadow, opacity_to_alpha(identity.shadow_opacity))
    box_alpha = opacity_to_alpha(identity.box_opacity)
    lines = ["[V4+ Styles]", STYLE_FORMAT,
             _style("Caption", identity.caption_font, preset.font_size, ass_color(colors.primary),
                    ass_color(colors.accent), ass_color(colors.stroke), shadow, preset.bold, 1, preset.stroke_px,
                    preset.shadow_px, margin)]
    for name, overlay in styles.overlay_styles.items():
        text, outline_colour, border_style, outline = _overlay_colours(overlay, colors, box_alpha)
        side = margin if overlay.side_margin_px is None else overlay.side_margin_px
        lines.append(_style(f"Overlay_{name}", overlay.font or identity.overlay_font, overlay.font_size, text, text,
                            outline_colour, shadow, True, border_style, outline, 0, side))
    card_text = ass_color(colors.card_text)
    lines += [_style("CardTitle", identity.card_font, styles.card.title_size, card_text, card_text,
                     ass_color(colors.stroke), shadow, True, 1, 0, 0, margin),
              _style("Bar", identity.overlay_font, 10, ass_color(colors.accent), ass_color(colors.accent),
                     ass_color(colors.accent), ass_color(colors.accent), False, 1, 0, 0, 0)]
    return lines


def _dialogue(layer: int, start: float, end: float, style: str, text: str) -> str:
    return f"Dialogue: {layer},{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{text}"


def _word_tags(scale: float, animated: bool, colour: str) -> str:
    size = round(scale * 100)
    if not animated:
        return f"\\c{colour}\\fscx{size}\\fscy{size}"
    start = round(scale * POP_START_SCALE * 100)
    return f"\\c{colour}\\fscx{start}\\fscy{start}\\t(0,{POP_MS},\\fscx{size}\\fscy{size})"


def _reveal_tags(begin: int, shadow_alpha: int) -> str:
    """Hidden until the word is said, then fades in from a blur; alpha and blur never change the line's width."""
    return (f"\\1a&HFF&\\3a&HFF&\\4a&HFF&\\blur{REVEAL_BLUR}"
            f"\\t({begin},{begin + REVEAL_MS},\\1a&H00&\\3a&H00&\\4a&H{shadow_alpha:02X}&\\blur0)")


def _tone_colour(tone: str, tones: Tones) -> str:
    return ass_color(getattr(tones, tone).color)


def _caption_text(event: CaptionEventSpec, preset: CaptionPreset, colors: ColorProfile, y: int, shadow_alpha: int,
                  tones: Tones) -> str:
    primary, accent = ass_color(colors.primary), ass_color(colors.accent)
    animated = preset.animation == "pop"
    head = f"{{\\an5\\pos({PLAY_WIDTH // 2},{y})" + (f"\\fad({FADE_IN_MS},{FADE_OUT_MS})}}"
                                                       if preset.animation == "fade" else "}")
    parts = []
    for word in event.words:
        text = display_text(word.text, preset)
        if not text:
            continue
        begin, finish = _ms(word.start - event.start), _ms(word.end - event.start)
        reveal = _reveal_tags(begin, shadow_alpha) if preset.reveal else ""
        if preset.tones and word.tone:
            colour = _tone_colour(word.tone, tones)
            parts.append(f"{{{_word_tags(preset.emphasis_scale, animated, colour)}{reveal}}}{text}")
        elif word.emphasized and preset.highlight != "none":
            parts.append(f"{{{_word_tags(preset.emphasis_scale, animated, accent)}{reveal}}}{text}")
        elif preset.highlight == "active_word":
            parts.append(f"{{{_word_tags(1.0, animated, primary)}{reveal}\\t({begin},{begin},\\c{accent})"
                         f"\\t({finish},{finish},\\c{primary})}}{text}")
        else:
            parts.append(f"{{{_word_tags(1.0, animated, primary)}{reveal}}}{text}")
    return head + " ".join(parts)


def _toned_words(text: str, tones: Tones, base: str) -> str:
    """Colore les mots du lexique (vert ou rouge) dans un texte, puis revient à la couleur de base."""
    pieces = []
    for piece in re.split(r"( |\\N)", text):
        tone = None if piece in (" ", "\\N") else tone_of(piece, tones)
        pieces.append(f"{{\\c{_tone_colour(tone, tones)}}}{piece}{{\\c{base}}}" if tone else piece)
    return "".join(pieces)


def _overlay_base(style: OverlayStyle, colors: ColorProfile) -> str:
    return ass_color({"primary": colors.primary, "accent": colors.accent, "dark": colors.box}[style.text_color])


def _overlay_text(overlay: OverlaySpec, style: OverlayStyle, y: int, tones: Tones, base: str) -> str:
    text = apply_case(overlay.text, style.case).replace("\n", "\\N")
    if style.tones:
        text = _toned_words(text, tones, base)
    tags = f"\\an5\\pos({PLAY_WIDTH // 2},{y})"
    if overlay.animation == "pop":
        start = round(OVERLAY_POP_START_SCALE * 100)
        tags += (f"\\fad({FADE_IN_MS},{OVERLAY_FADE_MS})\\fscx{start}\\fscy{start}"
                 f"\\t(0,{OVERLAY_POP_MS},\\fscx100\\fscy100)")
    elif overlay.animation == "fade":
        tags += f"\\fad({OVERLAY_FADE_MS},{OVERLAY_FADE_MS})"
    return f"{{{tags}}}{text}"


def _card_line(card: CardSpec, styles: Styles) -> str:
    fade = _ms(styles.card.fade_s)
    title_y = round(styles.card.title_y[card.layout] * PLAY_HEIGHT)
    text = f"{{\\an5\\pos({PLAY_WIDTH // 2},{title_y})\\fad({fade},{fade})}}{card.title.upper()}"
    if card.subtitle:
        text += f"\\N{{\\fs{styles.card.subtitle_size}\\b0}}{card.subtitle}"
    return _dialogue(LAYER_CARD, card.start, card.end, "CardTitle", text)


def _progress_bar(duration: float, styles: Styles) -> str:
    height = styles.identity.progress_bar_px
    drawing = f"m 0 0 l {PLAY_WIDTH} 0 {PLAY_WIDTH} {height} 0 {height}"
    return _dialogue(LAYER_BAR, 0, duration, "Bar",
                     f"{{\\an7\\pos(0,0)\\p1\\fscx0\\t(0,{_ms(duration)},\\fscx100)}}{drawing}{{\\p0}}")


def build_ass(captions: CaptionSpec, overlays: Sequence[OverlaySpec], cards: Sequence[CardSpec], progress_bar: bool,
              duration: float, colors: ColorProfile, styles: Styles) -> str:
    preset = styles.caption_presets[captions.preset]
    positions = styles.identity.positions
    events = [_card_line(card, styles) for card in cards]
    events += [_dialogue(LAYER_OVERLAY, o.start, o.end, f"Overlay_{o.style}",
                         _overlay_text(o, styles.overlay_styles[o.style], round(positions[o.position] * PLAY_HEIGHT),
                                       styles.tones, _overlay_base(styles.overlay_styles[o.style], colors)))
               for o in overlays]
    if captions.enabled:
        shadow_alpha = opacity_to_alpha(styles.identity.shadow_opacity)
        events += [_dialogue(LAYER_CAPTION, e.start, e.end, "Caption",
                             _caption_text(e, preset, colors, round(positions[e.position or captions.position]
                                                                    * PLAY_HEIGHT), shadow_alpha, styles.tones))
                   for e in captions.events]
    if progress_bar:
        events.append(_progress_bar(duration, styles))
    header = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {PLAY_WIDTH}", f"PlayResY: {PLAY_HEIGHT}",
              "WrapStyle: 0", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", ""]
    return "\n".join([*header, *_styles_section(styles, colors, preset), "", "[Events]", EVENT_FORMAT, *events]) + "\n"
