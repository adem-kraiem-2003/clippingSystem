import os
from pathlib import Path

import pytest

from clipper.config import PathsConfig
from clipper.env import configure_environment, nvidia_dll_dirs, prepend_to_path


def test_nvidia_dll_dirs_lists_only_bin_folders(tmp_path: Path) -> None:
    (tmp_path / "nvidia" / "cublas" / "bin").mkdir(parents=True)
    (tmp_path / "nvidia" / "cudnn" / "bin").mkdir(parents=True)
    (tmp_path / "nvidia" / "nvtx" / "include").mkdir(parents=True)

    dirs = nvidia_dll_dirs(tmp_path)

    assert dirs == [
        tmp_path / "nvidia" / "cublas" / "bin",
        tmp_path / "nvidia" / "cudnn" / "bin",
    ]


def test_nvidia_dll_dirs_is_empty_when_nvidia_packages_are_absent(tmp_path: Path) -> None:
    assert nvidia_dll_dirs(tmp_path) == []


def test_prepend_to_path_puts_new_dirs_first_without_duplicates(tmp_path: Path) -> None:
    first, second = tmp_path / "first", tmp_path / "second"

    result = prepend_to_path([first], f"{second}{os.pathsep}{first}")

    assert result.split(os.pathsep) == [str(first), str(second)]


def test_prepend_to_path_keeps_existing_path_when_nothing_to_add() -> None:
    existing = os.pathsep.join(["one", "two"])

    assert prepend_to_path([], existing) == existing


def test_configure_environment_puts_ffmpeg_then_deno_first_on_path(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "existing")
    monkeypatch.setenv("HF_HOME", "unused")
    monkeypatch.setenv("HF_HUB_DISABLE_SYMLINKS_WARNING", "0")
    paths = PathsConfig(ffmpeg_bin=tmp_path / "ffmpeg", deno_bin=tmp_path / "deno",
                        font_file=tmp_path / "font.ttf", hf_home=tmp_path / "hf", projects_dir=tmp_path / "projects",
                        assets_dir=tmp_path / "assets", face_model=tmp_path / "face.onnx")

    toolchain = configure_environment(paths)

    assert os.environ["PATH"].split(os.pathsep)[:2] == [str(tmp_path / "ffmpeg"), str(tmp_path / "deno")]
    assert os.environ["HF_HOME"] == str(tmp_path / "hf")
    assert toolchain.ffmpeg.parent == tmp_path / "ffmpeg"
    assert toolchain.deno.parent == tmp_path / "deno"
    assert toolchain.font_file == tmp_path / "font.ttf"
