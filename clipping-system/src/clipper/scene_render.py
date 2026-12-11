"""Rendu d'une scène HyperFrames : plusieurs motions d'une même couche dans une seule page, rendue en une vidéo WebM
transparente, mise en cache par le contenu du manifeste.

Chaque couche garde le HTML et le CSS de son gabarit, inchangés : son CSS est imbriqué sous `#layer-N` (les règles
globales `@keyframes`, `@font-face` et `@property` sont remontées au niveau de la page), et un script ajoute à chaque
animation de la couche le décalage de son début, en images entières. Tout échec (manifeste invalide, HyperFrames absent,
rendu en erreur) laisse les motions rendues une à une par `motion_assets`, qui reste le mode par défaut."""
import hashlib
import json
import re
import time
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

from clipper.assets import AssetError
from clipper.motion_assets import _prepare
from clipper.motion_templates import DRIVER_SCRIPT, FONT_FILES, TEMPLATES_DIR, base_css, build_motion, stage_size
from clipper.proc import run
from clipper.render_models import MotionSpec, RenderPlan
from clipper.scene_manifest import SceneManifest, build_manifests, group_motions, validate_manifest
from clipper.styles import Tones

SCENE_VERSION = 1
MODE = "hyperframes_scene"
KEYFRAMES = re.compile(r"@keyframes\s+[\w-]+\s*\{(?:[^{}]|\{[^{}]*\})*\}")
PROPERTY = re.compile(r"@property\s+--[\w-]+\s*\{[^}]*\}")
FONT_FACE = re.compile(r"@font-face\s*\{[^}]*\}")
ROOT = re.compile(r":root\s*\{[^}]*\}")
BODY = re.compile(r"body\s*\{[^}]*\}")
STYLE = re.compile(r"<style>(.*?)</style>", re.S)
SHIFT_SCRIPT = ("const OFFSETS = {offsets};\n"
                "for (const [id, offset] of Object.entries(OFFSETS)) {{\n"
                "  const root = document.getElementById(id);\n"
                "  for (const a of root.getAnimations({{ subtree: true }})) {{\n"
                "    if (a.effect.target === root) continue;\n"
                "    a.effect.updateTiming({{ delay: a.effect.getTiming().delay + offset * 1000 }});\n"
                "  }}\n"
                "}}")


class SceneEntry(NamedTuple):
    """Où lire une motion dans la vidéo de sa scène : le fichier et le décalage de son premier image."""
    video: Path
    offset_frames: int


class SceneVideo(NamedTuple):
    path: Path
    frames: int
    width: int
    height: int
    motions: tuple[str, ...]


class SceneOutcome(NamedTuple):
    entries: dict[str, SceneEntry]
    videos: tuple[SceneVideo, ...]
    report: dict[str, Any]


def _hoist(css: str, page_rules: bool) -> tuple[list[str], str]:
    """Sépare le CSS d'une couche : règles globales à remonter, règles à imbriquer sous la couche."""
    hoisted = [*FONT_FACE.findall(css), *PROPERTY.findall(css), *KEYFRAMES.findall(css)]
    scoped = css
    for pattern in (KEYFRAMES, PROPERTY, FONT_FACE, *((ROOT, BODY) if page_rules else ())):
        scoped = pattern.sub("", scoped)
    return hoisted, scoped


def scene_page(manifest: SceneManifest, tones: Tones) -> str:
    hoisted: list[str] = []
    scoped_css, layers, offsets = [], [], {}
    root_variables = ""
    for layer in manifest.layers:
        duration = layer.end - layer.start
        page = build_motion(layer.type, layer.params, duration)
        base = base_css(tones, manifest.width, manifest.height, duration, stage_size(layer.type))
        root_variables = root_variables or ROOT.search(base).group(0)
        base_hoisted, base_scoped = _hoist(base, True)
        local = "\n".join(STYLE.findall(page.body))
        local_hoisted, local_scoped = _hoist(local, False)
        hoisted += base_hoisted + local_hoisted
        scoped_css.append(f"#layer-{layer.z} {{\n{base_scoped}\n{local_scoped}\n}}")
        offsets[f"layer-{layer.z}"] = round(layer.offset_frames / manifest.fps, 4)
        layers.append(f'<div id="layer-{layer.z}" class="scene-layer" style="animation-delay:'
                      f'{offsets[f"layer-{layer.z}"]:.4f}s">\n<div class="m-stage">\n{STYLE.sub("", page.body)}\n'
                      f"</div>\n</div>")
    duration = manifest.frames / manifest.fps
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width={manifest.width}, height={manifest.height}">\n'
            f"<title>{manifest.scene_id}</title>\n<style>\n{chr(10).join(dict.fromkeys(hoisted))}\n{root_variables}\n"
            f"body {{ margin: 0; background: transparent; }}\n"
            ".scene-layer { position: absolute; inset: 0; animation: scene-show 1ms linear both; }\n"
            "@keyframes scene-show { from { opacity: 0; } to { opacity: 1; } }\n"
            f"{chr(10).join(scoped_css)}\n</style>\n</head>\n<body>\n"
            f'<div id="root" data-composition-id="{manifest.scene_id.replace("_", "-")}" data-start="0" '
            f'data-width="{manifest.width}" data-height="{manifest.height}" data-duration="{duration:g}" '
            f'data-no-timeline style="position:relative;width:{manifest.width}px;height:{manifest.height}px;'
            f'overflow:hidden">\n{chr(10).join(layers)}\n</div>\n'
            f"<script>{SHIFT_SCRIPT.format(offsets=json.dumps(offsets))}</script>\n</body>\n</html>\n")


def _digest(data: bytes | str) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def scene_key(manifest: SceneManifest, tones: Tones, fonts_dir: Path | None = None) -> str:
    """Clé de cache : manifeste (couches, textes, version et options de HyperFrames), gabarits, polices, couleurs et
    scripts. Tout ce qui peut changer un pixel de la vidéo change la clé."""
    templates = {t: [_digest((TEMPLATES_DIR / "_base.css").read_text(encoding="utf-8")),
                     _digest((TEMPLATES_DIR / f"{t}.html").read_text(encoding="utf-8"))]
                 for t in sorted({layer.type for layer in manifest.layers})}
    fonts = {name: _digest((fonts_dir / name).read_bytes()) for name in FONT_FILES
             if fonts_dir is not None and (fonts_dir / name).is_file()}
    payload = {"scene_version": SCENE_VERSION, "manifest": manifest.model_dump(mode="json"),
               "tones": [tones.green.color, tones.red.color], "templates": templates, "fonts": fonts,
               "scripts": [_digest(DRIVER_SCRIPT), _digest(SHIFT_SCRIPT)]}
    return _digest(json.dumps(payload, sort_keys=True))[:20]


@cache
def hyperframes_version(binary: Path) -> str:
    result = run([binary, "--version"])
    version = (result.stdout or "").strip().splitlines()[-1:] if result.returncode == 0 else []
    if not version:
        raise AssetError(f"version de HyperFrames illisible ({binary})")
    return version[0].strip()


def _render(manifest: SceneManifest, page: str, video: Path, hyperframes: Path, fonts_dir: Path) -> None:
    work = video.parent / "work" / video.stem
    video.parent.mkdir(parents=True, exist_ok=True)
    _prepare(work, page, fonts_dir)
    partial = video.with_name(f"{video.stem}.partial.webm")
    result = run([hyperframes, "render", "-o", partial, "--fps", f"{manifest.fps:g}", "--format", manifest.render.format,
                  "--quality", manifest.render.quality], cwd=work)
    if result.returncode != 0 or not partial.is_file():
        partial.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout).strip()[-600:]
        raise AssetError(f"rendu HyperFrames de la scène {manifest.scene_id} en échec : {detail}")
    partial.replace(video)


def _prepare_scene(manifest: SceneManifest, plan: RenderPlan, known: dict[str, MotionSpec], hyperframes: Path,
                   fonts_dir: Path, tones: Tones, record: dict[str, Any]) -> Path:
    problems = validate_manifest(manifest, plan)
    if problems:
        raise AssetError("; ".join(problems))
    video = Path(known[manifest.layers[0].motion_id].asset).parent / f"scene_{scene_key(manifest, tones, fonts_dir)}.webm"
    record["video"] = str(video)
    if video.is_file():
        record["cached"] = True
        return video
    started = time.perf_counter()
    _render(manifest, scene_page(manifest, tones), video, hyperframes, fonts_dir)
    record["render_s"] = round(time.perf_counter() - started, 1)
    return video


def prepare_scenes(plan: RenderPlan, max_gap_s: float, hyperframes: Path | None, fonts_dir: Path, tones: Tones
                   ) -> SceneOutcome:
    """Rend les scènes d'un plan et dit où lire chaque motion regroupée. Une scène en échec n'est pas une erreur : ses
    motions restent hors de la table, donc rendues une à une, et la raison est notée dans le rapport."""
    if not group_motions(plan.motions, max_gap_s):
        return SceneOutcome({}, (), {"mode": MODE, "scenes": []})
    problem, version = None, "inconnue"
    if hyperframes is None or not hyperframes.is_file():
        problem = "HyperFrames introuvable : renseigner paths.hyperframes_bin dans config/hardware.yaml"
    else:
        try:
            version = hyperframes_version(hyperframes)
        except AssetError as exc:
            problem = str(exc)
    known = {m.id: m for m in plan.motions}
    entries: dict[str, SceneEntry] = {}
    videos: list[SceneVideo] = []
    scenes = []
    for manifest in build_manifests(plan, max_gap_s, version):
        record: dict[str, Any] = {"scene_id": manifest.scene_id, "motions": [l.motion_id for l in manifest.layers],
                                  "frames": manifest.frames, "size": [manifest.width, manifest.height],
                                  "cached": False, "render_s": 0.0, "video": None, "fallback": None}
        scenes.append(record)
        try:
            if problem is not None:
                raise AssetError(problem)
            video = _prepare_scene(manifest, plan, known, hyperframes, fonts_dir, tones, record)
        except (AssetError, ValueError, OSError) as exc:
            record["fallback"] = str(exc)
            continue
        entries.update({l.motion_id: SceneEntry(video, l.offset_frames) for l in manifest.layers})
        videos.append(SceneVideo(video, manifest.frames, manifest.width, manifest.height, tuple(record["motions"])))
    return SceneOutcome(entries, tuple(videos), {"mode": MODE, "hyperframes_version": version, "scenes": scenes})
