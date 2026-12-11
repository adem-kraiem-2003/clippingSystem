import shutil
import wave
from pathlib import Path
from typing import get_args

import numpy as np
import pytest

from clipper.assets import AssetError, asset_problems, find_music, find_sfx, generate_missing, load_library
from clipper.synth import RECIPES
from clipper.vocab import SfxCategory

REPO_ASSETS = Path(__file__).resolve().parents[1] / "assets"


@pytest.fixture
def library_dir(tmp_path: Path) -> Path:
    for kind in ("sfx", "music", "broll"):
        (tmp_path / kind).mkdir()
        shutil.copy(REPO_ASSETS / kind / "library.yaml", tmp_path / kind / "library.yaml")
    return tmp_path


def test_repo_library_covers_every_sfx_category_with_a_known_recipe() -> None:
    library = load_library(REPO_ASSETS)

    assert {s.category for s in library.sfx} == set(get_args(SfxCategory))
    recipes = [a.source.removeprefix("generated:") for a in (*library.sfx, *library.music)
               if a.source.startswith("generated:")]
    assert set(recipes) <= set(RECIPES)


def test_generate_missing_writes_deterministic_48k_wavs_for_sound_effects(library_dir: Path) -> None:
    library = load_library(library_dir)

    written = generate_missing(library, 48000, kinds=("sfx",))
    first = {p.name: p.read_bytes() for p in written}
    for path in written:
        path.unlink()
    generate_missing(load_library(library_dir), 48000, kinds=("sfx",))

    assert len(written) == sum(s.source.startswith("generated:") for s in library.sfx)
    assert all((library_dir / "sfx" / name).read_bytes() == data for name, data in first.items())
    with wave.open(str(library_dir / "sfx" / "whoosh_soft.wav")) as wav:
        assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (48000, 1, 2)
        assert 0.2 < wav.getnframes() / 48000 < 2.0


def test_the_cash_register_is_a_short_loud_enough_notification_variant(library_dir: Path) -> None:
    library = load_library(library_dir)
    generate_missing(library, 48000, kinds=("sfx",))

    sound = find_sfx(library, "notification", "cash_register")

    with wave.open(str(library_dir / "sfx" / sound.file)) as wav:
        samples = np.frombuffer(wav.readframes(wav.getnframes()), np.int16)
        assert 0.6 < wav.getnframes() / 48000 < 1.2
    assert np.abs(samples).max() > 0.8 * 32767 and np.abs(samples[:480]).max() > 0.3 * 32767
    assert find_sfx(library, "notification", None).id != "cash_register"


@pytest.mark.parametrize("recipe, seconds", [("reverse_whoosh", 0.6), ("reverse_swell", 1.2)])
def test_reversed_sounds_peak_at_the_end_where_their_impact_is_declared(recipe: str, seconds: float) -> None:
    from clipper.synth import render_recipe

    sound = np.abs(render_recipe(recipe, 48000))
    loudest = int(np.argmax(sound))

    assert len(sound) == round(seconds * 48000)
    assert loudest / len(sound) > 0.85 and sound[: len(sound) // 4].max() < 0.3 * sound.max()


def test_every_sound_declares_an_impact_inside_its_own_duration(library_dir: Path) -> None:
    from clipper.assets import sound_duration

    library = load_library(library_dir)
    generate_missing(library, 48000, kinds=("sfx",))

    for sound in library.sfx:
        folder = library_dir if sound.source.startswith("generated:") else REPO_ASSETS
        duration = sound_duration(folder / "sfx" / sound.file)
        assert sound.roles, sound.id
        assert duration is None or sound.impact_s <= duration + 1e-3, sound.id


def test_generate_missing_skips_files_that_already_exist(library_dir: Path) -> None:
    library = load_library(library_dir)
    generate_missing(library, 48000, kinds=("sfx",))

    assert generate_missing(library, 48000, kinds=("sfx",)) == []


def test_asset_problems_report_missing_files_and_missing_attribution(library_dir: Path) -> None:
    library = load_library(library_dir)
    asset = library.sfx[0].model_copy(update={"license": "cc-by", "attribution": None})

    problems = asset_problems(asset, library.root / "sfx")

    assert any("introuvable" in p for p in problems)
    assert any("attribution" in p for p in problems)


def test_find_sfx_and_find_music_resolve_ids_and_refuse_unknown_ones(library_dir: Path) -> None:
    library = load_library(library_dir)

    assert find_sfx(library, "whoosh", None).id == "whoosh_soft"
    assert find_sfx(library, "whoosh", "whoosh_soft").id == "whoosh_soft"
    assert find_music(library, "pad_calm").id == "pad_calm"
    with pytest.raises(AssetError, match="hit_punch"):
        find_sfx(library, "whoosh", "hit_punch")
    with pytest.raises(AssetError, match="jazz"):
        find_music(library, "jazz")


def test_generate_missing_writes_the_music_beds(library_dir: Path) -> None:
    written = generate_missing(load_library(library_dir), 48000, kinds=("music",))

    assert len(written) == 3
    with wave.open(str(written[0])) as wav:
        assert wav.getnframes() / 48000 == pytest.approx(64, abs=0.5)


def test_find_sfx_varies_within_a_category_when_told_what_was_just_heard(library_dir: Path) -> None:
    library = load_library(library_dir)
    generate_missing(library, 48000, kinds=("sfx",))
    imported = library.sfx[0].model_copy(update={"id": "pop_other", "category": "pop", "file": "pop_other.wav"})
    (library_dir / "sfx" / "pop_other.wav").write_bytes((library_dir / "sfx" / "pop_bubble.wav").read_bytes())
    library = library.model_copy(update={"sfx": (*library.sfx, imported)})

    assert find_sfx(library, "pop", None).id == "pop_bubble"
    assert find_sfx(library, "pop", None, ["pop_bubble"]).id == "pop_other"
    assert find_sfx(library, "pop", None, ["pop_bubble", "pop_other"]).id == "pop_bubble"
    assert find_sfx(library, "pop", "pop_bubble", ["pop_bubble"]).id == "pop_bubble"
