from pathlib import Path

from clipper.ass import ass_time, build_ass
from clipper.render_models import CaptionEventSpec, CaptionSpec, CaptionWordSpec, CardSpec, OverlaySpec
from clipper.styles import ass_color, load_styles, opacity_to_alpha

STYLES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml")
DEFAULT = STYLES.profiles["DEFAULT"]
BS = "\\"


def word(text: str, start: float, end: float, emphasized: bool = False) -> CaptionWordSpec:
    return CaptionWordSpec(id="w_000001", text=text, start=start, end=end, emphasized=emphasized)


def captions(preset: str = "bold_highlight", enabled: bool = True) -> CaptionSpec:
    event = CaptionEventSpec(start=1.0, end=2.0, words=(word("we", 1.0, 1.3), word("fly", 1.3, 1.8, True)))
    return CaptionSpec(enabled=enabled, preset=preset, position="lower_middle", events=(event,))


def dialogues(document: str) -> list[str]:
    return [line for line in document.splitlines() if line.startswith("Dialogue:")]


def test_ass_time_uses_centiseconds() -> None:
    assert ass_time(0) == "0:00:00.00"
    assert ass_time(61.237) == "0:01:01.24"
    assert ass_time(3725.5) == "1:02:05.50"


def test_caption_events_highlight_the_spoken_word_and_accent_emphasised_words() -> None:
    document = build_ass(captions(), (), (), False, 10.0, DEFAULT, STYLES)

    [line] = dialogues(document)
    accent, primary = ass_color(DEFAULT.accent), ass_color(DEFAULT.primary)
    assert ",0:00:01.00,0:00:02.00,Caption," in line
    assert f"\\pos(540,{round(0.68 * 1920)})" in line
    assert f"\\t(0,0,\\c{accent})\\t(300,300,\\c{primary})}}WE" in line
    assert f"\\c{accent}" in line.split("}WE")[1] and "FLY" in line


def test_kinetic_captions_reveal_each_word_when_it_is_spoken_without_resizing_the_line() -> None:
    document = build_ass(captions("kinetic"), (), (), False, 10.0, DEFAULT, STYLES)

    [line] = dialogues(document)
    before_we, after_we = line.split("}WE")
    shadow = f"{opacity_to_alpha(STYLES.identity.shadow_opacity):02X}"
    assert "\\1a&HFF&\\3a&HFF&\\4a&HFF&" in before_we and f"\\1a&H00&\\3a&H00&\\4a&H{shadow}&" in before_we
    assert "\\t(0," in before_we and "\\t(300," in after_we and "FLY" in after_we
    assert "\\fscx80" not in line


def test_other_presets_show_every_word_of_the_event_at_once() -> None:
    document = build_ass(captions("bold_highlight"), (), (), False, 10.0, DEFAULT, STYLES)

    assert "\\1a&HFF&" not in dialogues(document)[0]


def test_pop_captions_colour_and_enlarge_the_green_and_red_words_only() -> None:
    green, red = ass_color(STYLES.tones.green.color), ass_color(STYLES.tones.red.color)
    event = CaptionEventSpec(start=1.0, end=2.0, words=(
        CaptionWordSpec(id="w_000001", text="I", start=1.0, end=1.1, emphasized=False),
        CaptionWordSpec(id="w_000002", text="lost", start=1.1, end=1.5, emphasized=False, tone="red"),
        CaptionWordSpec(id="w_000003", text="$10,000", start=1.5, end=1.9, emphasized=False, tone="green")))
    spec = CaptionSpec(enabled=True, preset="pop", position="box_lower", events=(event,))

    [line] = dialogues(build_ass(spec, (), (), False, 10.0, DEFAULT, STYLES))

    assert f"{BS}c{red}{BS}fscx91" in line and f"{BS}c{green}{BS}fscx91" in line
    assert line.count(f"{BS}c{ass_color(DEFAULT.primary)}") == 1 and "}I " in line


def test_tones_do_not_apply_to_presets_without_them() -> None:
    event = CaptionEventSpec(start=1.0, end=2.0, words=(
        CaptionWordSpec(id="w_000001", text="lost", start=1.0, end=1.5, emphasized=False, tone="red"),))
    spec = CaptionSpec(enabled=True, preset="bold_highlight", position="lower_middle", events=(event,))

    [line] = dialogues(build_ass(spec, (), (), False, 10.0, DEFAULT, STYLES))

    assert ass_color(STYLES.tones.red.color) not in line


def test_the_bar_text_colours_its_key_words_and_goes_back_to_white() -> None:
    overlay = OverlaySpec(text="Get rich quick keeps you broke", start=0.0, end=3.0, style="bar", position="bar_top",
                          animation="fade", purpose="hook")
    green, red, white = (ass_color(c) for c in (STYLES.tones.green.color, STYLES.tones.red.color, DEFAULT.primary))

    [line] = dialogues(build_ass(captions(enabled=False), (overlay,), (), False, 10.0, DEFAULT, STYLES))

    assert f"{{{BS}c{green}}}rich{{{BS}c{white}}}" in line and f"{{{BS}c{red}}}broke{{{BS}c{white}}}" in line
    assert line.count(f"{BS}c{green}") == 1 and line.count(f"{BS}c{red}") == 1


def test_the_profile_sets_the_colours() -> None:
    dramatic = STYLES.profiles["DRAMATIC"]

    document = build_ass(captions(), (), (), False, 10.0, dramatic, STYLES)

    assert ass_color(dramatic.accent) in document
    assert ass_color(DEFAULT.accent) not in document


def test_caption_style_keeps_text_inside_the_safe_side_margins() -> None:
    document = build_ass(captions(), (), (), False, 10.0, DEFAULT, STYLES)

    caption_style = next(line for line in document.splitlines() if line.startswith("Style: Caption,"))
    margin = round(1080 * max(STYLES.identity.safe_zone.left, STYLES.identity.safe_zone.right))
    assert caption_style.endswith(f",5,{margin},{margin},0,1")


def test_the_bar_text_has_its_own_size_and_side_margin() -> None:
    document = build_ass(captions(), (), (), False, 10.0, DEFAULT, STYLES)

    bar = next(line for line in document.splitlines() if line.startswith("Style: Overlay_bar,"))
    headline = next(line for line in document.splitlines() if line.startswith("Style: Overlay_headline,"))
    assert bar.startswith("Style: Overlay_bar,Arial Black,66,") and bar.endswith(",5,40,40,0,1")
    assert headline.startswith("Style: Overlay_headline,Arial Black,")


def test_overlays_use_their_style_box_and_keep_line_breaks() -> None:
    overlay = OverlaySpec(text="the strange part?\nnobody noticed", start=0.0, end=2.5, style="headline",
                          position="top", animation="pop", purpose="hook")

    document = build_ass(captions(enabled=False), (overlay,), (), False, 10.0, DEFAULT, STYLES)

    [line] = dialogues(document)
    assert "Overlay_headline" in line and "THE STRANGE PART?\\NNOBODY NOTICED" in line
    headline_style = next(line for line in document.splitlines() if line.startswith("Style: Overlay_headline,"))
    assert ",3,16," in headline_style


def test_cards_stack_the_title_and_a_smaller_subtitle_in_one_block_at_the_layout_position() -> None:
    card = CardSpec(start=3.0, end=5.0, title="20,000 unsubscribed", subtitle="in ten minutes", layout="top_half")

    document = build_ass(captions(enabled=False), (), (card,), False, 10.0, DEFAULT, STYLES)

    [line] = dialogues(document)
    assert f"\\pos(540,{round(0.24 * 1920)})" in line
    assert f"20,000 UNSUBSCRIBED\\N{{\\fs{STYLES.card.subtitle_size}\\b0}}in ten minutes" in line


def test_the_progress_bar_grows_over_the_whole_short() -> None:
    document = build_ass(captions(enabled=False), (), (), True, 12.5, DEFAULT, STYLES)

    [line] = dialogues(document)
    assert ",0:00:00.00,0:00:12.50,Bar," in line
    assert "\\p1" in line and "\\t(0,12500,\\fscx100)" in line
