from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from clipper.assets import load_library
from clipper.cli import app
from clipper.motion_catalog import (
    CatalogError,
    fallback_chain,
    format_catalog,
    load_catalog,
    missing_roles,
    unknown_sound_roles,
)

REPO = Path(__file__).resolve().parents[1]
CATALOG = REPO / "config" / "motions.yaml"
REFERENCE_MOTIONS = {"phone_mockup", "orbit", "glass_type", "checklist", "zoom_through", "couch_wall", "paper_cut",
                     "cover_story", "ui_world", "chart_grow", "frame_break", "headline_wipe", "digital_zoom",
                     "doodle_boil", "green_screen", "pull_back_reveal"}
runner = CliRunner()


def raw_catalog() -> dict:
    return yaml.safe_load(CATALOG.read_text(encoding="utf-8"))


def write(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "motions.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return path


def test_the_repo_catalog_holds_the_16_reference_motions_and_the_available_fallbacks() -> None:
    catalog = load_catalog(CATALOG)

    assert REFERENCE_MOTIONS <= set(catalog.motions)
    assert {catalog.motions[m].lot for m in REFERENCE_MOTIONS} == {"1a", "1b", "2"}
    assert all(catalog.motions[m].family == "mask" for m in ("frame_break", "green_screen", "couch_wall"))
    assert {"list_scene", "halo_image", "money_burst", "punch_in"} <= {
        m for m, motion in catalog.motions.items() if motion.status == "available"}


def test_every_fallback_chain_ends_on_an_available_technique_or_nothing() -> None:
    catalog = load_catalog(CATALOG)

    for motion_id in catalog.motions:
        chain = fallback_chain(catalog, motion_id)
        assert all(catalog.motions[m].status == "available" for m in chain[-1:]) or chain == []
    assert fallback_chain(catalog, "ui_world") == ["phone_mockup", "headline_wipe", "headline_text"]


@pytest.mark.parametrize("change, message", [
    (lambda d: d["motions"]["orbit"].update(fallback="spinner"), "repli inconnu"),
    (lambda d: d["motions"]["orbit"].update(good_for=["birthday"]), "type de passage inconnu"),
    (lambda d: d["motions"]["orbit"]["sfx"]["cues"][0].update(roles=["transition.boing"]), "rôle sonore inconnu"),
    (lambda d: d["motions"]["orbit"].update(inspiration=["spielberg"]), "créateur inconnu"),
    (lambda d: d["motions"]["orbit"].update(min_s=9.0), "min_s"),
    (lambda d: d["motions"]["frame_break"].update(inputs=[]), "masque"),
    (lambda d: d["recipes"]["punchy"].update(prefer=["laser_show"]), "recette punchy"),
    (lambda d: d["motions"]["couch_wall"]["sfx"].update(probability=0.5), "sans son"),
])
def test_an_inconsistent_catalog_is_refused_with_a_readable_reason(tmp_path: Path, change, message) -> None:
    data = raw_catalog()
    change(data)

    with pytest.raises(CatalogError, match=message):
        load_catalog(write(tmp_path, data))


def test_a_fallback_loop_is_refused(tmp_path: Path) -> None:
    data = raw_catalog()
    data["motions"]["headline_text"]["fallback"] = "headline_wipe"

    with pytest.raises(CatalogError, match="boucle"):
        load_catalog(write(tmp_path, data))


def test_an_unreadable_catalog_is_a_user_error(tmp_path: Path) -> None:
    path = tmp_path / "motions.yaml"
    path.write_text("motions: [unclosed", encoding="utf-8")

    with pytest.raises(CatalogError, match="catalogue des motions"):
        load_catalog(path)


def test_the_sound_library_roles_are_known_and_the_missing_roles_are_listed() -> None:
    catalog, library = load_catalog(CATALOG), load_library(REPO / "assets")

    missing = missing_roles(catalog, library)

    assert unknown_sound_roles(catalog, library) == []
    assert missing == []
    reduced = library.model_copy(update={"sfx": tuple(s for s in library.sfx if "ui.glitch" not in s.roles)})
    assert missing_roles(catalog, reduced) == ["ui.glitch"]


def test_the_catalog_listing_shows_status_family_and_hypothesis() -> None:
    text = format_catalog(load_catalog(CATALOG))
    catalog = load_catalog(CATALOG)

    assert "Chart Grow" in text and catalog.motions["chart_grow"].status in text
    assert "barres qui poussent" in text


def test_the_cli_lists_the_catalog(monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(REPO / "config"))

    result = runner.invoke(app, ["motion", "list"])

    assert result.exit_code == 0, result.output
    assert "Pull-Back Reveal" in result.output and "rôles sans son" in result.output
