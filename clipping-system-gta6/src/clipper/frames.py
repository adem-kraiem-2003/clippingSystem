import math
from pathlib import Path

from clipper.config import Settings
from clipper.env import Toolchain
from clipper.jsonio import read_json
from clipper.proc import run_checked
from clipper.project import ProjectError, load_project


def filter_path(path: Path) -> str:
    return path.as_posix().replace(":", "\\:")


def contact_sheet_command(ffmpeg: Path, source: Path, start: float, end: float, out_path: Path, count: int,
                          columns: int, width: int, font_file: Path) -> list[str]:
    duration = end - start
    rows = math.ceil(count / columns)
    interval = duration / count
    graph = (f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{interval:.6f})',scale={width}:-2,"
             f"drawtext=fontfile='{filter_path(font_file)}':text='%{{pts\\:hms\\:{start:.3f}}}':x=8:y=8"
             f":fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6,tile={columns}x{rows}")
    return [str(ffmpeg), "-y", "-hide_banner", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{duration:.3f}",
            "-i", str(source), "-vf", graph, "-frames:v", "1", "-q:v", "4", str(out_path)]


def make_contact_sheet(toolchain: Toolchain, source: Path, start: float, end: float, out_path: Path, count: int,
                       columns: int, width: int) -> Path:
    if end <= start:
        raise ProjectError(f"intervalle vide : {start:.1f}-{end:.1f} s")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run_checked(contact_sheet_command(toolchain.ffmpeg, source, start, end, out_path, count, columns, width,
                                      toolchain.font_file))
    return out_path


def zone_sheets(project_dir: Path, settings: Settings, toolchain: Toolchain, ranks: list[int] | None,
                top: int) -> list[Path]:
    project = load_project(project_dir)
    signals_path = project_dir / "signals" / "signals.json"
    if not signals_path.is_file():
        raise ProjectError("signaux absents : lancer d'abord `clipper signals`")
    zones = read_json(signals_path)["hot_zones"]
    selected = [z for z in zones if z["rank"] in ranks] if ranks else zones[:top]
    missing = sorted(set(ranks or []) - {z["rank"] for z in zones})
    if missing:
        raise ProjectError(f"zones inconnues : {missing} (zones disponibles : 1 à {len(zones)})")
    config = settings.pipeline.frames
    return [make_contact_sheet(toolchain, Path(project.media.path), z["start"], z["end"],
                               project_dir / "signals" / "frames" / f"zone_{z['rank']:02d}.jpg",
                               config.per_zone, config.columns, config.width) for z in selected]


def range_sheet(project_dir: Path, settings: Settings, toolchain: Toolchain, start: float, end: float) -> Path:
    project = load_project(project_dir)
    config = settings.pipeline.frames
    out_path = project_dir / "signals" / "frames" / f"range_{int(start)}-{int(end)}.jpg"
    return make_contact_sheet(toolchain, Path(project.media.path), start, min(end, project.media.duration_s), out_path,
                              config.per_zone, config.columns, config.width)
