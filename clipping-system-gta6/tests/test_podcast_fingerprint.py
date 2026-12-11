"""Non-régression podcast : le travail GTA6_LIVESTREAM ne doit rien changer à ces empreintes (phase 0)."""
import json

import pytest

from tests.podcast_fingerprint import REFERENCE, compute


@pytest.fixture(scope="module")
def current() -> dict:
    return compute()


@pytest.fixture(scope="module")
def reference() -> dict:
    return json.loads(REFERENCE.read_text(encoding="utf-8"))


@pytest.mark.parametrize("part", ["settings", "hardware_without_paths", "editorial_profiles", "schemas",
                                  "render_plans"])
def test_podcast_fingerprints_are_unchanged(current: dict, reference: dict, part: str) -> None:
    # Seules les entrées de la référence (phase 0) doivent rester identiques ; un ajout (profil GTA) est permis.
    changed = {key: (value, current[part].get(key)) for key, value in reference[part].items()
               if key in current[part] and current[part][key] != value}
    missing = sorted(set(reference[part]) - set(current[part]))
    assert not changed and not missing, (f"{part} a changé : {changed} ; disparus : {missing}. Si ce changement "
                                         "podcast est voulu et validé : python -m tests.podcast_fingerprint --write")
