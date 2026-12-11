"""Comparaison GTA_RAW / GTA_STANDARD / GTA_ADVANCED d'un même clip : trois aperçus, une planche, un tableau.

Chaque variante est préparée dans `gta/compare/<stratégie>/` : copie du projet par liens physiques (aucun espace en
plus, aucun fichier du projet modifié) et plan d'édition ajusté aux limites de la stratégie (légendes, zooms, effets,
motions, textes, transitions, musique). Les aperçus passent par le rendu habituel, avec ses contrôles.
"""
import copy
import json
import os
import shutil
from pathlib import Path

import cv2
import numpy as np

from clipper.assets import Library
from clipper.config import Settings
from clipper.edit_store import edit_file, raw_meta
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.render import render_clip
from clipper.resolve import ResolveError, _allowed_count

STRATEGIES = ("GTA_RAW", "GTA_STANDARD", "GTA_ADVANCED")
COMPARE_DIR = Path("gta") / "compare"
SKIP = {"compare", "previews", "finals", "clips_final", "qc", "logs"}
SHEET_TIMES = (0.2, 0.5, 0.8)
HEAVY = {".mp4", ".wav", ".npz", ".webm", ".mkv", ".mov", ".m4a"}
TILE_WIDTH = 270


def variant(edit: dict, strategy: str, settings: Settings, minutes: float) -> dict:
    """Plan d'édition ramené aux limites de la stratégie (le contenu choisi ne change pas, seulement l'habillage)."""
    rules = settings.styles.strategies[strategy]
    plan = copy.deepcopy(edit)
    plan["style"] = {**plan["style"], "strategy": strategy, "reason": f"comparaison {strategy}"}
    captions = plan.get("captions", {})
    if captions.get("preset") not in rules.caption_presets:
        plan["captions"] = {**captions, "preset": rules.caption_presets[0]}
    for key, limit in (("zooms", rules.max_zooms_per_min), ("sfx", rules.max_sfx_per_min),
                       ("motions", rules.max_motions_per_min)):
        plan[key] = list(plan.get(key) or [])[:_allowed_count(limit, minutes * 60)]  # même quota que le moteur
    plan["text_overlays"] = list(plan.get("text_overlays") or [])[:rules.max_overlays]
    plan["cuts"] = [{**cut, "transition": cut.get("transition") if cut.get("transition") in rules.transitions
                     else "cut"} if "transition" in cut else cut for cut in plan.get("cuts") or []]
    if rules.music == "never" and (plan.get("music") or {}).get("enabled"):
        plan["music"] = {"enabled": False, "reason": f"{strategy} : pas de musique"}
    return plan


def _link_tree(source: Path, target: Path) -> None:
    for path in source.rglob("*"):
        relative = path.relative_to(source)
        if relative.parts and relative.parts[0] in SKIP or "compare" in relative.parts:
            continue
        destination = target / relative
        if path.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            continue
        if path.suffix.lower() not in HEAVY:
            # Petits fichiers copiés : un rendu qui les réécrirait sur place ne doit jamais toucher l'original.
            shutil.copy2(path, destination)
            continue
        try:
            os.link(path, destination)  # médias lourds, seulement lus : même fichier, aucun espace en plus
        except OSError:
            shutil.copy2(path, destination)


def _frames(ffmpeg: Path, video: Path, duration: float) -> list[np.ndarray]:
    import subprocess

    tiles = []
    for share in SHEET_TIMES:
        out = subprocess.run([str(ffmpeg), "-v", "error", "-ss", f"{share * duration:.3f}", "-i", str(video),
                              "-frames:v", "1", "-vf", f"scale={TILE_WIDTH}:-2", "-f", "image2pipe", "-c:v", "png",
                              "pipe:1"], capture_output=True).stdout
        image = cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR) if out else None
        tiles.append(image)
    return tiles


def compare_strategies(project_dir: Path, clip_id: str, settings: Settings, toolchain: Toolchain,
                       library: Library) -> dict:
    edit = read_json(edit_file(project_dir, clip_id))
    meta = raw_meta(project_dir, clip_id)
    minutes = max(float(meta.get("end", 0)) - float(meta.get("start", 0)), 1.0) / 60
    root = project_dir / COMPARE_DIR
    rows = []
    for strategy in STRATEGIES:
        folder = root / strategy
        _link_tree(project_dir, folder)
        target_edit = edit_file(folder, clip_id)  # copie (pas un lien) : la variante ne touche pas l'original
        target_edit.write_text(json.dumps(variant(edit, strategy, settings, minutes), ensure_ascii=False, indent=2),
                               encoding="utf-8")
        try:
            result = render_clip(folder, clip_id, "preview", settings, toolchain, library, force=True)
            render = read_json(folder / "edit" / f"{clip_id}.render.json")
            rows.append({"strategy": strategy, "status": result.status, "file": str(result.path),
                         "problems": result.problems, "duration_s": render["timeline"]["duration"],
                         "captions": render["captions"]["preset"], "zooms": len(render["zooms"]),
                         "sfx": len(render["sfx"]), "motions": len(render["motions"]),
                         "flashes": len(render["flashes"]), "music": render["music"] is not None,
                         "layouts": sorted({s["layout"] for s in render["layouts"]})})
        except ResolveError as exc:
            rows.append({"strategy": strategy, "status": "refused", "problems": exc.messages})
    sheet = _sheet(rows, toolchain, root / f"{clip_id}_compare.jpg")
    document = {"clip_id": clip_id, "variants": rows, "sheet": sheet}
    write_json_atomic(root / f"{clip_id}_compare.json", document)
    (root / f"{clip_id}_compare.md").write_text(_table(document), encoding="utf-8")
    return document


def _sheet(rows: list[dict], toolchain: Toolchain, out: Path) -> str | None:
    columns = []
    for row in rows:
        if row.get("status") not in ("ok", "failed") or not Path(row.get("file", "")).is_file():
            continue
        tiles = [t for t in _frames(toolchain.ffmpeg, Path(row["file"]), row["duration_s"]) if t is not None]
        if not tiles:
            continue
        header = np.zeros((40, tiles[0].shape[1], 3), np.uint8)
        cv2.putText(header, row["strategy"], (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
        columns.append(np.vstack([header, *tiles]))
    if not columns:
        return None
    height = min(c.shape[0] for c in columns)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), np.hstack([c[:height] for c in columns]))
    return str(out)


def _table(document: dict) -> str:
    lines = [f"# Comparaison des stratégies GTA : {document['clip_id']}", "",
             "Le contenu choisi est le même ; seul l'habillage change. La note reste la vôtre.", "",
             "| Stratégie | État | Durée | Légendes | Zooms | Effets | Motions | Flash | Musique | Cadrages |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for row in document["variants"]:
        if row["status"] == "refused":
            lines.append(f"| {row['strategy']} | refusée : {'; '.join(row['problems'])} |  |  |  |  |  |  |  |  |")
            continue
        lines.append(f"| {row['strategy']} | {row['status']} | {row['duration_s']:.1f} s | {row['captions']} | "
                     f"{row['zooms']} | {row['sfx']} | {row['motions']} | {row['flashes']} | "
                     f"{'oui' if row['music'] else 'non'} | {', '.join(row['layouts'])} |")
    if document.get("sheet"):
        lines += ["", f"Planche : `{document['sheet']}` (une colonne par stratégie, à 20, 50 et 80 % du clip)."]
    return "\n".join(lines) + "\n"
