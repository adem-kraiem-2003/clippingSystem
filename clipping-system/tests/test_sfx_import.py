import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest

from clipper.assets import AssetError, load_library
from clipper.sfx_import import ImportFile, attack_time, import_sounds, load_import_file
from tests.test_motion_catalog import REPO


def selection(**changes) -> ImportFile:
    base = {"root": "_packs", "license": "cc0", "packs": [{
        "name": "Test pack", "page": "https://example.org/pack", "folder": "pack",
        "items": [{"id": "beep_test", "file": "Audio/beep.wav", "category": "notification", "roles": ["ui.beep"]},
                  {"id": "beep_cut", "file": "Audio/beep.wav", "category": "notification", "roles": ["ui.beep"],
                   "start_s": 0.1, "duration_s": 0.2, "fade_out_s": 0.05}]}]}
    return ImportFile.model_validate({**base, **changes})


@pytest.fixture
def assets(tmp_path: Path, toolchain) -> Path:
    root = tmp_path / "assets"
    (root / "sfx" / "_packs" / "pack" / "Audio").mkdir(parents=True)
    for kind in ("music", "broll"):
        (root / kind).mkdir()
        shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
    (root / "sfx" / "library.yaml").write_text("# sons\nsounds: []\n", encoding="utf-8")
    subprocess.run([str(toolchain.ffmpeg), "-y", "-v", "error", "-f", "lavfi", "-i",
                    "sine=frequency=880:duration=0.5:sample_rate=44100",
                    "-af", "adelay=150|150,volume=0.8", str(root / "sfx" / "_packs" / "pack" / "Audio" / "beep.wav")],
                   check=True)
    return root


def test_the_attack_is_where_the_envelope_reaches_half_its_peak() -> None:
    samples = np.concatenate([np.zeros(4800), np.sin(np.linspace(0, 400, 9600)).astype(np.float32)])

    assert attack_time(samples, 48000) == pytest.approx(0.1, abs=0.005)
    assert attack_time(np.zeros(100), 48000) == 0.0


def test_imported_sounds_become_mono_48k_wavs_declared_with_their_origin(assets: Path, toolchain) -> None:
    entries = import_sounds(selection(), assets, toolchain.ffmpeg)

    library = load_library(assets)
    assert [s.id for s in library.sfx] == ["beep_test", "beep_cut"]
    first, cut = library.sfx
    assert first.license == "cc0" and "Test pack (https://example.org/pack), fichier Audio/beep.wav" in first.source
    assert first.impact_s == pytest.approx(0.15, abs=0.01) and cut.impact_s < 0.06
    assert "extrait de 0.1 s sur 0.2 s" in cut.source
    with wave.open(str(assets / "sfx" / "beep_cut.wav")) as wav:
        assert (wav.getframerate(), wav.getnchannels()) == (48000, 1)
        assert wav.getnframes() / 48000 == pytest.approx(0.2, abs=0.01)
    assert len(entries) == 2 and (assets / "sfx" / "library.yaml").read_text(encoding="utf-8").startswith("# sons")
    assert import_sounds(selection(), assets, toolchain.ffmpeg) == []


def test_a_file_outside_the_pack_is_refused(assets: Path, toolchain) -> None:
    bad = selection(packs=[{"name": "x", "page": "https://example.org", "folder": "pack", "items": [
        {"id": "escape", "file": "../../library.yaml", "category": "click", "roles": ["ui.click"]}]}])

    with pytest.raises(AssetError, match="sort du dossier"):
        import_sounds(bad, assets, toolchain.ffmpeg)


@pytest.mark.parametrize("changes, message", [
    ({"license": "original"}, "licence tierce"),
    ({"license": "cc-by"}, "attribution"),
])
def test_a_selection_needs_a_verified_third_party_licence(changes: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        selection(**changes)


def test_the_repo_kenney_selection_is_valid_and_uses_known_roles() -> None:
    from clipper.motion_catalog import load_catalog

    spec = load_import_file(REPO / "config" / "sfx_kenney.yaml")
    roles = {r for pack in spec.packs for item in pack.items for r in item.roles}

    assert spec.license == "cc0" and len({i.id for p in spec.packs for i in p.items}) >= 40
    assert roles <= set(load_catalog(REPO / "config" / "motions.yaml").sound_roles)
