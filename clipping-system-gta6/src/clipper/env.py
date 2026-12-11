import os
import sys
import sysconfig
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from clipper.config import PathsConfig

_EXECUTABLE_SUFFIX = ".exe" if sys.platform == "win32" else ""


@dataclass(frozen=True)
class Toolchain:
    ffmpeg: Path
    ffprobe: Path
    deno: Path
    font_file: Path


def nvidia_dll_dirs(site_packages: Path) -> list[Path]:
    return sorted(site_packages.glob("nvidia/*/bin"))


def prepend_to_path(dirs: Iterable[Path], current: str) -> str:
    added = [str(directory) for directory in dirs]
    kept = [entry for entry in current.split(os.pathsep) if entry and entry not in added]
    return os.pathsep.join([*added, *kept])


def configure_environment(paths: PathsConfig) -> Toolchain:
    dll_dirs = nvidia_dll_dirs(Path(sysconfig.get_paths()["purelib"]))
    os.environ["PATH"] = prepend_to_path([paths.ffmpeg_bin, paths.deno_bin, *dll_dirs],
                                         os.environ.get("PATH", ""))
    if sys.platform == "win32":
        for directory in dll_dirs:
            os.add_dll_directory(str(directory))
    os.environ["HF_HOME"] = str(paths.hf_home)
    os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
    return Toolchain(
        ffmpeg=paths.ffmpeg_bin / f"ffmpeg{_EXECUTABLE_SUFFIX}",
        ffprobe=paths.ffmpeg_bin / f"ffprobe{_EXECUTABLE_SUFFIX}",
        deno=paths.deno_bin / f"deno{_EXECUTABLE_SUFFIX}",
        font_file=paths.font_file,
    )
