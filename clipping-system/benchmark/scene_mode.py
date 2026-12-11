"""Benchmark du mode Scène HyperFrames contre le mode actuel (une vidéo par motion), sur un clip d'un projet.

Protocole : passages alternés A/B pour répartir la charge de la machine ; cache des vidéos du clip vidé avant chaque
passage « à froid » ; un passage « à cache plein » par mode ; temps séparés (vidéos de motion, audio, composition et
encodage) ; mémoire ajoutée par les processus node, chrome-headless-shell et ffmpeg, relevée toutes les 0,5 s avec
PowerShell ; PSNR image par image et empreinte audio entre les deux aperçus.

    .venv\\Scripts\\python.exe benchmark\\scene_mode.py <projet> <clip> [--passes 3] [--gap 4.0] [--out dossier]

Seuls les fichiers de cache des vidéos de ce clip sont supprimés (la liste est affichée). Rien n'est approuvé ni publié."""
import argparse
import json
import statistics
import subprocess
import threading
import time
from pathlib import Path

import cv2
import numpy as np

from clipper.assets import load_library
from clipper.cli_common import environment
from clipper.project import resolve_project_dir
from clipper.render import output_file, render_clip, validate_clip
from clipper.scene_manifest import build_manifests
from clipper.scene_render import hyperframes_version, scene_key

MODES = ("motion_asset", "hyperframes_scene")
CEILING_DB = 99.0
POLL_S = 0.5
POLLER = ("while ($true) { $p = Get-Process node,chrome-headless-shell,ffmpeg -ErrorAction SilentlyContinue; "
          "$m = ($p | Measure-Object WorkingSet64 -Sum).Sum; if (-not $m) { $m = 0 }; Write-Output $m; "
          f"Start-Sleep -Milliseconds {int(POLL_S * 1000)} }}")


def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "mean": None, "min": None, "max": None}
    return {"n": len(values), "mean": round(statistics.fmean(values), 1), "min": min(values), "max": max(values)}


def frame_psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = float(np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2))
    return CEILING_DB if mse == 0 else float(10 * np.log10(255**2 / mse))


class MemoryPoller:
    """Somme de la mémoire des processus de rendu, relevée en continu pendant un passage."""

    def __init__(self) -> None:
        self.samples: list[int] = []
        self._process = subprocess.Popen(["powershell", "-NoProfile", "-Command", POLLER], stdout=subprocess.PIPE,
                                         text=True)
        self._thread = threading.Thread(target=self._read, daemon=True)
        self._thread.start()

    def _read(self) -> None:
        for line in self._process.stdout:
            if line.strip().isdigit():
                self.samples.append(int(line))

    def mark(self) -> int:
        return len(self.samples)

    def peak_added_mb(self, start: int, baseline_samples: int = 3) -> float:
        base = statistics.median(self.samples[max(start - baseline_samples, 0):start] or [0])
        return round((max(self.samples[start:] or [0]) - base) / 1e6, 0)

    def stop(self) -> None:
        self._process.kill()


def cache_files(plan, settings, gap: float, toolchain_binary: Path) -> list[Path]:
    """Vidéos de motion du clip et de ses scènes : ce qu'il faut vider pour un passage à froid."""
    files = [Path(m.asset) for m in plan.motions if m.asset]
    version = hyperframes_version(toolchain_binary)
    for manifest in build_manifests(plan, gap, version):
        first = next(m for m in plan.motions if m.id == manifest.layers[0].motion_id)
        key = scene_key(manifest, settings.styles.tones, settings.styles.identity.fonts_dir)
        files.append(Path(first.asset).parent / f"scene_{key}.webm")
    return files


def one_pass(project_dir: Path, clip: str, mode: str, settings, toolchain, library, cold: bool, gap: float,
             poller: MemoryPoller) -> dict:
    configured = settings.pipeline.edit.render.model_copy(update={"motion_mode": mode, "scene_max_gap_s": gap})
    edit = settings.pipeline.edit.model_copy(update={"render": configured})
    mode_settings = settings.model_copy(update={"pipeline": settings.pipeline.model_copy(update={"edit": edit})})
    removed = []
    if cold:
        plan, _, _ = validate_clip(project_dir, clip, mode_settings, toolchain, library)
        for path in cache_files(plan, mode_settings, gap, settings.hardware.paths.hyperframes_bin):
            if path.is_file():
                path.unlink()
                removed.append(path.name)
    start = poller.mark()
    started = time.perf_counter()
    result = render_clip(project_dir, clip, "preview", mode_settings, toolchain, library, force=True, sync=False)
    wall = round(time.perf_counter() - started, 1)
    meta = json.loads(output_file(project_dir, clip, "preview", ".meta.json").read_text(encoding="utf-8"))
    return {"mode": mode, "cold": cold, "wall_s": wall, "timings_s": meta.get("timings_s"), "status": result.status,
            "qc": meta.get("qc"), "problems": meta.get("problems"), "removed": removed,
            "peak_added_mb": poller.peak_added_mb(start)}


def compare_videos(a: Path, b: Path) -> dict:
    left, right, psnr = cv2.VideoCapture(str(a)), cv2.VideoCapture(str(b)), []
    while True:
        ok_a, frame_a = left.read()
        ok_b, frame_b = right.read()
        if not (ok_a and ok_b):
            break
        psnr.append(frame_psnr(frame_a, frame_b))
    values = np.array(psnr)
    return {"frames": len(psnr), "mean_db": round(float(values.mean()), 1), "min_db": round(float(values.min()), 1),
            "min_at_s": round(int(values.argmin()) / 30, 2), "identical": int((values >= CEILING_DB).sum()),
            "below_40_db": int((values < 40).sum())}


def audio_md5(ffmpeg: Path, video: Path) -> str:
    result = subprocess.run([str(ffmpeg), "-v", "error", "-i", str(video), "-map", "0:a", "-f", "md5", "-"],
                            capture_output=True, text=True)
    return result.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project")
    parser.add_argument("clip")
    parser.add_argument("--passes", type=int, default=3)
    parser.add_argument("--gap", type=float, default=4.0)
    parser.add_argument("--out", type=Path, default=Path("benchmark/results"))
    args = parser.parse_args()
    settings, toolchain = environment()
    project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, args.project)
    library = load_library(settings.hardware.paths.assets_dir)
    args.out.mkdir(parents=True, exist_ok=True)
    poller = MemoryPoller()
    time.sleep(POLL_S * 4)
    runs, last = [], {}
    try:
        # Chaque passage à froid est suivi de son passage à cache plein avant de changer de mode : le passage à froid
        # de l'autre mode vide les fichiers du clip, donc un passage « plein » placé plus tard ne le serait pas.
        plan = [(mode, cold) for _ in range(args.passes) for mode in MODES for cold in (True, False)]
        for mode, cold in plan:
            run = one_pass(project_dir, args.clip, mode, settings, toolchain, library, cold, args.gap, poller)
            runs.append(run)
            print(f"{mode:>18} {'froid ' if cold else 'plein '} {run['wall_s']:6.1f} s  motions "
                  f"{run['timings_s']['motions']:5.1f}  encodage {run['timings_s']['composition_et_encodage']:5.1f}  "
                  f"mémoire +{run['peak_added_mb']:.0f} Mo  QC {run['qc']}  {run['problems'] or ''}")
            if cold:
                last[mode] = args.out / f"{args.clip}_{mode}.mp4"
                last[mode].write_bytes(output_file(project_dir, args.clip, "preview").read_bytes())
    finally:
        poller.stop()
    summary = {mode: {kind: summarize([r["wall_s"] for r in runs if r["mode"] == mode and r["cold"] == (kind == "cold")])
                      for kind in ("cold", "warm")} for mode in MODES}
    report = {"project": args.project, "clip": args.clip, "gap_s": args.gap, "passes": args.passes, "runs": runs,
              "summary_wall_s": summary,
              "video": compare_videos(last[MODES[0]], last[MODES[1]]),
              "audio_md5": {mode: audio_md5(toolchain.ffmpeg, last[mode]) for mode in MODES}}
    (args.out / f"{args.clip}_scene_mode.json").write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                                            encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("summary_wall_s", "video", "audio_md5")}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
