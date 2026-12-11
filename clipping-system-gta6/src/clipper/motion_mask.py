"""Détourage de la personne (lot 2, familles mask) pour la vérification des motions.

Le masque par image vient du modèle u2net_human_seg (ONNX, chargé depuis paths.mask_model de config/hardware.yaml) :
la segmentation s'applique au contenu réel de la bande (ce que le compositeur de production a rendu avant tout effet),
stabilisée par vote majoritaire sur trois images consécutives, mesurée (couverture, stabilité des IoU consécutives) et
mise en cache en PNG. Les trois techniques de lot 2 se composent directement sur les images rendues : frame_break
(la personne détourée grossit et casse la barre noire du haut au pic), green_screen (fond illustré remplacé derrière
la personne, assombri pour garder le sous-titre lisible) et couch_wall (texte peint sur le mur, derrière la personne
qui passe devant). Aucun masque n'est inventé : sans modèle, sans image de fond avec licence vérifiée, sans personne
détectable ou sans zone de mur dégagée, l'échec est honnête et alimente la preuve de vérification."""
import hashlib
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, NamedTuple

import cv2
import numpy as np

from clipper.assets import asset_path, load_library
from clipper.jsonio import read_json, write_json_atomic
from clipper.render_models import RenderPlan

MASK_VERSION = 1
INPUT_SIZE = (320, 320)
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
BINARY = 128
COVER_MIN = 0.02
COVER_MAX = 0.92
EMPTY_SHARE_MAX = 0.05
STABILITY_MIN = 0.75
STABILITY_SHARE_MIN = 0.8
EFFECT_RAMP_S = 0.3
BREAK_RAMP_S = 0.2
BREAK_FACTOR_DEFAULT = 1.35
BREAK_FACTOR_MAX = 1.6
HEAD_ANCHOR = 0.35
HEAD_SHARE = 0.30
BAR_TRIGGER = 10
BAR_GUARD_PX = 4
OVERFLOW_MIN_PX = 4000
LANDING_MAX_PX = 200
FACE_MATCH_MIN = 0.82
FACE_HINT_PX = 350
BG_CHANGE_SHARE_MIN = 0.12
BG_CHANGE_TRIGGER = 12
CRF_CORE_MAX = 6.0  # plancher mesuré de l'aller-retour mp4 (~3) + marge de détourage
RETURN_DIFF_MAX = CRF_CORE_MAX
CORE_DIFF_MAX = CRF_CORE_MAX
CAPTION_GREY_MAX = 135
WALL_SHARE_MAX = 0.05
WALL_STD_MAX = 75.0
WALL_RECT_SHARE = 0.30
WALL_HEAD_GAP = 0.05
WALL_WIDTH_SHARE = 0.44
WALL_MIN_SHARE = 0.14
TEXT_DRAW_TRIGGER = 40
TEXT_SHARE_MIN = 0.012
TEXT_DIFF_MIN = 60
OCCLUSION_MAX_PX = 30


class MaskError(RuntimeError):
    """Échec honnête du détourage ou d'une technique de lot 2 (modèle absent, personne absente, image sans licence…)."""


class MaskSet(NamedTuple):
    """Masques stabilisés et contenus de bande correspondants, gardés en mémoire vive le temps d'une vérification ;
    key : la clé de cache du dossier de masques."""
    masks: list[np.ndarray]
    bands: list[np.ndarray]
    key: str


def _smoothstep(share: float) -> float:
    clipped = min(max(share, 0.0), 1.0)
    return clipped * clipped * (3.0 - 2.0 * clipped)


def param_float(params: dict, key: str, default: float) -> float:
    try:
        value = float(params.get(key, default))
    except (TypeError, ValueError):
        return default
    return value if value > 0.0 else default


def effect_weight(t_local: float, at: float, hold: float, total: float, ramp: float) -> float:
    """Fenêtre d'effet : montée douce avant l'instant demandé (at), plateau pendant le maintien (hold), retour
    progressif à la fin de la fenêtre ; toujours nul au tout début pour que la première image serve de base."""
    fade_in = max(min(ramp, at), 1e-3)
    if t_local <= at - fade_in:
        return 0.0
    if t_local < at:
        return _smoothstep((t_local - (at - fade_in)) / fade_in)
    if t_local <= at + hold:
        return 1.0
    fade_out = max(total - (at + hold), 1e-3)
    return 1.0 - _smoothstep((t_local - (at + hold)) / fade_out)


class MaskModel:
    """Modèle u2net_human_seg chargé depuis un chemin : la session CPU n'est créée qu'à la première image détourée.
    La sortie du modèle est bornée [0, 1] (sigmoïde dans le graphe) : un seuil fixe de 0,5 binarise de façon stable."""

    def __init__(self, path: Path) -> None:
        self._path = Path(path)
        self._session: Any = None
        digest = hashlib.sha256()
        with open(self._path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        self._sha = digest.hexdigest()

    @property
    def sha(self) -> str:
        return self._sha

    def masks(self, bands: Sequence[np.ndarray]) -> list[np.ndarray]:
        if self._session is None:
            import onnxruntime as ort

            self._session = ort.InferenceSession(str(self._path), providers=["CPUExecutionProvider"])
        result = []
        for band in bands:
            small = cv2.resize(band, INPUT_SIZE)[:, :, ::-1]
            normalized = ((small / 255.0) - MEAN) / STD
            batch = normalized.transpose(2, 0, 1)[None].astype(np.float32)
            output = self._session.run(None, {self._session.get_inputs()[0].name: batch})[0][0, 0]
            mask = cv2.resize(output.astype(np.float32), (band.shape[1], band.shape[0]))
            result.append(((mask > 0.5).astype(np.uint8)) * 255)
        return result


def _stabilize(masks: Sequence[np.ndarray]) -> list[np.ndarray]:
    """Vote majoritaire sur trois images consécutives : une fausse alerte isolée ne peut ni faire apparaître ni faire
    disparaître la personne ; les images extrêmes gardent leur valeur binaire d'origine."""
    stack = np.stack(masks)
    result = []
    for position in range(len(masks)):
        window = stack[max(0, position - 1):position + 2]
        if len(window) < 3:
            result.append(masks[position])
        else:
            result.append(((window.sum(axis=0) >= (2 * BINARY * len(window)) // 3).astype(np.uint8)) * 255)
    return result


def quality_report(masks: Sequence[np.ndarray]) -> tuple[dict[str, Any], list[str]]:
    """Mesures de qualité du détourage : une couverture crédible (la personne fait partie de la bande), peu d'images
    vides et un masque tranche d'image en image. Tout écart est retourné comme problème, pas comme avertissement."""
    counts = [float(np.mean(mask > BINARY)) for mask in masks]
    coverage = float(np.mean(counts))
    empty = sum(1 for count in counts if count < 1e-4) / len(counts)
    ious = []
    previous = masks[0] > BINARY
    for mask in masks[1:]:
        current = mask > BINARY
        union = int(np.sum(previous | current))
        ious.append(int(np.sum(previous & current)) / union if union else 1.0)
        previous = current
    stable = (float(np.mean([score >= STABILITY_MIN for score in ious])) if ious else 1.0)
    mean_iou = float(np.mean(ious)) if ious else 1.0
    metrics = {"coverage": coverage, "empty_share": empty, "mean_iou": mean_iou, "stable_share": stable}
    problems = []
    if coverage < COVER_MIN:
        problems.append(f"personne détectée dans à peine {coverage:.3f} de la bande ({COVER_MIN} minimum)")
    if coverage > COVER_MAX:
        problems.append(f"détourage trop large : {coverage:.3f} de la bande ({COVER_MAX} maximum)")
    if empty > EMPTY_SHARE_MAX:
        problems.append(f"{empty:.0%} des images sans personne ({EMPTY_SHARE_MAX:.0%} maximum)")
    if stable < STABILITY_SHARE_MIN:
        problems.append(f"détourage instable : {stable:.0%} des paires d'images franches (IoU {STABILITY_MIN} au moins)")
    return metrics, problems


def prepare_masks(cache_root: Path, motion_id: str, model_sha: str, fingerprint: str, bands: Sequence[np.ndarray],
                  segment: Callable[[Sequence[np.ndarray]], list[np.ndarray]]) -> MaskSet:
    """Masques en cache : la clé porte la version, le sha du modèle, le plan rendu (edit_hash, styles_hash), la
    fenêtre, la bande et les paramètres ; sans cache, la segmentation tourne puis la stabilisation est appliquée."""
    token = "|".join((str(MASK_VERSION), model_sha, fingerprint))
    key = hashlib.sha256(token.encode()).hexdigest()[:20]
    target = cache_root / motion_id / key
    meta = target / "meta.json"
    if meta.is_file():
        saved = read_json(meta)
        if saved.get("schema_version") == MASK_VERSION and saved.get("count") == len(bands):
            masks = []
            for index in range(len(bands)):
                cover = cv2.imread(str(target / f"{index:05d}.png"), cv2.IMREAD_GRAYSCALE)
                if cover is None:
                    break
                masks.append(cover)
            if len(masks) == len(bands):
                return MaskSet(masks, list(bands), key)
    raw = segment(bands)
    if len(raw) != len(bands):
        raise MaskError(f"segmentation incomplète : {len(raw)} masques pour {len(bands)} images")
    masks = _stabilize(raw)
    target.mkdir(parents=True, exist_ok=True)
    for index, mask in enumerate(masks):
        ok, png = cv2.imencode(".png", mask)
        if not ok:
            raise MaskError("écriture du masque en échec dans le cache du détourage")
        png.tofile(str(target / f"{index:05d}.png"))
    write_json_atomic(meta, {"schema_version": MASK_VERSION, "count": len(masks)})
    return MaskSet(masks, list(bands), key)


def mask_at(masks: Sequence[np.ndarray], first: int, t_global: float, fps: float) -> np.ndarray | None:
    index = round(t_global * fps) - first
    return masks[index] if 0 <= index < len(masks) else None


def caption_rect(plan: RenderPlan, settings: Any, band: tuple[int, int]) -> tuple[int, int, int, int] | None:
    """Rect des sous-titres dans l'image composée (mêmes positions et marges que la vérification de bande) : aucun
    rect si les sous-titres tombent hors de la bande (barres noires) ou si le preset est inconnu."""
    positions = settings.styles.identity.positions
    if plan.captions.position not in positions:
        return None
    y = round(float(positions[plan.captions.position]) * 1920)
    if not band[0] <= y < band[0] + band[1]:
        return None
    preset = settings.styles.caption_presets.get(plan.captions.preset)
    margin = max(round(preset.font_size * 0.75), 8) if preset is not None else 60
    x0 = round(float(settings.styles.identity.safe_zone.left) * 1080)
    x1 = 1080 - round(float(settings.styles.identity.safe_zone.right) * 1080)
    return (x0, y - margin, x1, y + margin)


def _bbox(binary: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.where(binary)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def _core(binary: np.ndarray, pixels: int = 3) -> np.ndarray:
    """Noyau du masque : bord érodé pour les mesures (le liseré du détourage change par conception)."""
    kernel = np.ones((2 * pixels + 1, 2 * pixels + 1), np.uint8)
    return cv2.erode(binary.astype(np.uint8), kernel, iterations=2).astype(bool)


def _check(name: str, expected: str, measured: str, ok: bool) -> dict[str, Any]:
    return {"name": name, "expected": expected, "measured": measured, "ok": ok}


def _expose(video: Path, times: Sequence[float], fps: float) -> list[np.ndarray | None]:
    """Images d'un mp4 composé, lues dans l'ordre du plus ancien au plus récent (les instants en double dédoublés)."""
    ordered = sorted(set(times))
    capture = cv2.VideoCapture(str(video))
    try:
        frames = {}
        for moment in ordered:
            capture.set(cv2.CAP_PROP_POS_FRAMES, round(moment * fps))
            ok, frame = capture.read()
            frames[round(moment * fps)] = frame if ok else None
        return [frames[round(moment * fps)] for moment in times]
    finally:
        capture.release()


def _diff_pixels(current: np.ndarray | None, base: np.ndarray | None, trigger: float) -> int:
    if current is None or base is None or current.shape != base.shape:
        return 0
    change = np.abs(current.astype(np.int16) - base.astype(np.int16)).max(axis=2)
    return int(np.sum(change > trigger))


def _diff_mean(current: np.ndarray | None, base: np.ndarray | None) -> float:
    if current is None or base is None or current.shape != base.shape:
        return 0.0
    return float(np.mean(np.abs(current.astype(np.int16) - base.astype(np.int16))))


def _change_share(current: np.ndarray | None, base: np.ndarray | None, trigger: int = 10) -> float:
    if current is None or base is None or current.shape != base.shape:
        return 0.0
    change = np.abs(current.astype(np.int16) - base.astype(np.int16)).max(axis=2)
    return float(np.mean(change > trigger))


def compose_frame_break(canvas: np.ndarray, band: tuple[int, int], mask: np.ndarray, params: dict,
                        weight01: float) -> np.ndarray:
    """Frame Break : la personne détourée grossit d'un facteur ancré dans le haut du corps (le visage reste bien en
    place) et casse ainsi la barre noire du haut au pic ; weight01 règle taille et position (0 au début, 1 au pic)."""
    if weight01 <= 0.0:
        return canvas
    top, height = band
    box = mask > BINARY
    if not box.any():
        raise MaskError("frame_break : personne détourée absente sur cette image")
    x0, y0, x1, y1 = _bbox(box)
    anchor_x = float(np.mean(np.where(box.any(axis=0))[0]))
    anchor_y = float(y0 + HEAD_ANCHOR * (y1 - y0))
    factor = min(param_float(params, "factor", BREAK_FACTOR_DEFAULT), BREAK_FACTOR_MAX)
    scale = 1.0 + (factor - 1.0) * weight01
    band_pixels = canvas[top:top + height]
    resized = cv2.resize(band_pixels, (int(round(canvas.shape[1] * scale)), int(round(height * scale))),
                         interpolation=cv2.INTER_CUBIC)
    mask_resized = cv2.resize(mask, (resized.shape[1], resized.shape[0]), interpolation=cv2.INTER_LINEAR)
    alpha = np.clip((mask_resized.astype(np.float32) / 255.0 - 0.30) / 0.40, 0.0, 1.0)
    left = anchor_x - scale * anchor_x
    top_origin = top + anchor_y - scale * anchor_y
    rows0 = max(0, int(round(top_origin)))
    cols0 = max(0, int(round(left)))
    rows1 = min(canvas.shape[0], int(round(top_origin)) + resized.shape[0])
    cols1 = min(canvas.shape[1], int(round(left)) + resized.shape[1])
    if rows1 <= rows0 or cols1 <= cols0:
        raise MaskError("frame_break : agrandissement de la personne sort du cadre")
    source_rows = slice(rows0 - int(round(top_origin)), rows1 - int(round(top_origin)))
    source_cols = slice(cols0 - int(round(left)), cols1 - int(round(left)))
    weight = alpha[source_rows, source_cols][:, :, None]
    region = canvas[rows0:rows1, cols0:cols1].astype(np.float32)
    blended = resized[source_rows, source_cols].astype(np.float32) * weight + region * (1.0 - weight)
    canvas[rows0:rows1, cols0:cols1] = np.clip(blended, 0, 255).astype(np.uint8)
    return canvas


def compose_green_screen(canvas: np.ndarray, band: tuple[int, int], mask: np.ndarray, background: np.ndarray,
                         weight01: float, dim: float) -> np.ndarray:
    """Green Screen : le fond illustré (image de la bibliothèque B-roll, licence vérifiée) remplace la vidéo derrière
    la personne ; le fond est assombri, la personne reste la vidéo d'origine à chaque instant."""
    if weight01 <= 0.0:
        return canvas
    top, height = band
    alpha = mask.astype(np.float32) / 255.0
    alpha = alpha[:, :, None]
    base = canvas[top:top + height].astype(np.float32)
    back = background.astype(np.float32) * dim
    mix = back * (1.0 - alpha) + base * alpha
    blended = base * (1.0 - weight01) + mix * weight01
    canvas[top:top + height] = np.clip(blended, 0, 255).astype(np.uint8)
    return canvas


def compose_couch_wall(canvas: np.ndarray, band: tuple[int, int], mask: np.ndarray, params: dict,
                       weight01: float, rect: tuple[int, int, int, int]) -> np.ndarray:
    """Couch Wall : un texte court peint sur le mur du décor (blanc avec ombre sombre, comme une peinture posée),
    derrière la personne détourée qui passe devant ; apparition et disparition en fondu via weight01."""
    if weight01 <= 0.0:
        return canvas
    text = str(params.get("text") or "").strip()
    if not text:
        raise MaskError("couch_wall : texte absent des paramètres de l'échantillon")
    top, height = band
    x0, y0, x1, y1 = rect
    x0l, y0l, x1l, y1l = x0, y0 - top, x1, y1 - top
    rect_w, rect_h = x1l - x0l, y1l - y0l
    if rect_w <= 8 or rect_h <= 8:
        raise MaskError("couch_wall : zone de mur trop étroite pour peindre le texte")
    (raw_w, raw_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 1)
    scale = min((rect_w * 0.92) / max(raw_w, 1.0), (rect_h * 0.52) / max(raw_h, 1.0))
    if scale <= 0.05:
        raise MaskError("couch_wall : texte de l'échantillon trop long pour la zone de mur")
    text_w, text_h = int(round(raw_w * scale)), int(round(raw_h * scale))
    thickness = max(2, int(round(text_h * 0.12)))
    stroke = max(2, thickness // 2)
    shadow = max(4, thickness // 2)
    center_x = round((x0l + x1l) / 2 - text_w / 2)
    baseline = round((y0l + y1l) / 2 + text_h / 2)
    shadow_mask = cv2.putText(np.zeros((height, canvas.shape[1]), np.uint8), text,
                              (center_x + shadow, baseline + shadow), cv2.FONT_HERSHEY_SIMPLEX, scale, 255,
                              thickness, cv2.LINE_AA)
    glyph_mask = cv2.putText(np.zeros((height, canvas.shape[1]), np.uint8), text, (center_x, baseline),
                             cv2.FONT_HERSHEY_SIMPLEX, scale, 255, stroke, cv2.LINE_AA)
    alpha_g = glyph_mask.astype(np.float32) / 255.0
    alpha_s = np.clip(shadow_mask.astype(np.float32) / 255.0 - alpha_g, 0.0, 1.0)
    canvas_band = canvas[top:top + height].astype(np.float32)
    mask = (mask.astype(np.float32) / 255.0)[:, :, None]
    painted = canvas_band * (1.0 - weight01 * alpha_s[:, :, None])
    painted = painted * (1.0 - weight01 * alpha_g[:, :, None]) + 255.0 * weight01 * alpha_g[:, :, None]
    restored = painted * (1.0 - mask) + canvas_band * mask
    canvas[top:top + height] = np.clip(restored, 0, 255).astype(np.uint8)
    return canvas


def wall_rect(masks: Sequence[np.ndarray], band: tuple[int, int], safe: tuple[float, float],
              caption: tuple[int, int, int, int] | None) -> tuple[int, int, int, int]:
    """Zone de mur au-dessus de la tête : plafond posé juste au-dessus du haut du détourage (décile haut de la
    position de la tête), largeur calée sur le safe zone de gauche. Échec honnête si la personne occupe presque
    toute la bande, si la zone est trop étroite ou si elle chevauche le rect des sous-titres."""
    top, height = band
    tops = []
    for mask in masks:
        rows = np.any(mask > BINARY, axis=1)
        tops.append(int(np.argmax(rows)) if rows.any() else height)
    head = int(np.percentile(tops, 90))
    gap = round(WALL_HEAD_GAP * height)
    y1 = top + (head - gap)
    y0 = y1 - round(WALL_RECT_SHARE * height)
    if head <= gap or y1 - y0 < round(WALL_MIN_SHARE * height):
        raise MaskError("couch_wall : pas de mur libre au-dessus de la personne dans cette fenêtre")
    x0 = round(safe[0] * 1080)
    x1 = min(x0 + round(WALL_WIDTH_SHARE * 1080), round((1.0 - safe[1]) * 1080))
    if caption is not None:
        capx0, capy0, capx1, capy1 = caption
        if y0 < capy1 and y1 > capy0 and x1 > capx0 and x0 < capx1:
            raise MaskError("couch_wall : la zone de mur chevauche la zone des sous-titres")
    return (x0, max(y0, top), x1, y1)


def _head_patch(frame: np.ndarray, mask: np.ndarray, band: tuple[int, int],
                scale: float) -> tuple[np.ndarray, np.ndarray] | None:
    """Tête extraite de l'image de base (30 % du haut du détourage), agrandie comme au pic du Frame Break ; le second
    tableau (poids) borne la mesure aux pixels de la personne, pour que le fond autour de la tête ne pèse pas."""
    x0, y0, x1, y1 = _bbox(mask > BINARY)
    top, _height = band
    span = x1 - x0
    center = (x0 + x1) / 2
    rows = slice(top + y0, top + min(round(y0 + HEAD_SHARE * (y1 - y0)), y1))
    cols = slice(max(0, round(center - 0.35 * span)), min(1080, round(center + 0.35 * span)))
    crop = frame[rows, cols]
    if crop.size == 0:
        return None
    person = cv2.resize(mask[y0:y0 + (rows.stop - rows.start), cols].astype(np.uint8), None, fx=scale, fy=scale,
                        interpolation=cv2.INTER_LINEAR)
    weights = (person > 128).astype(np.uint8) * 255
    if not weights.any():
        return None
    return cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC), weights


def frame_break_checks(video: Path, fps: float, band: tuple[int, int], masks: Sequence[np.ndarray],
                       params: dict, window: tuple[float, float]) -> list[dict[str, Any]]:
    """Preuves image par image pour Frame Break : la personne casse la barre noire du haut au pic, la barre est rendue
    à la fin et la tête agrandie reste visible à sa place (les sous-titres sont gravés après la bande, ils reviennent
    toujours au-dessus du corps, rien à mesurer ici). Le mp4 composé ne contient que la fenêtre : tout se lit en
    temps locaux (0 = première image de la fenêtre)."""
    top, _height = band
    dur = window[1] - window[0]
    prem, peak, final = 0.0, param_float(params, "at_s", 1.0), dur - 1.0 / fps
    prem_frame, peak_frame, final_frame = _expose(video, [prem, peak, final], fps)
    rows_guarded = slice(BAR_GUARD_PX, top - BAR_GUARD_PX)
    cols = slice(0, 1080)
    prem_bars = prem_frame[rows_guarded, cols] if prem_frame is not None else None
    checks = []
    overflow = _diff_pixels(peak_frame[rows_guarded, cols] if peak_frame is not None else None, prem_bars,
                            BAR_TRIGGER)
    checks.append(_check("dépassement", f"au moins {OVERFLOW_MIN_PX} px de personne dans la barre du haut au pic",
                         f"{overflow} px", overflow >= OVERFLOW_MIN_PX))
    landing = _diff_pixels(final_frame[rows_guarded, cols] if final_frame is not None else None, prem_bars,
                           BAR_TRIGGER)
    checks.append(_check("atterrissage", f"barre noire rendue en fin de fenêtre ({LANDING_MAX_PX} px au plus)",
                         f"{landing} px", landing <= LANDING_MAX_PX))
    base_mask = masks[0]
    if (base_mask > BINARY).any() and prem_frame is not None and peak_frame is not None:
        factor = min(param_float(params, "factor", BREAK_FACTOR_DEFAULT), BREAK_FACTOR_MAX)
        zone = peak_frame[max(0, top - FACE_HINT_PX):, :]
        # La courbe de zoom avance entre l'image de base et le pic : la tête agrandie est cherchée à quelques
        # pour-cents de taille près, autour du facteur demandé, et le meilleur score fait foi (la dérive de zoom
        # n'est pas un échec du détourage). La corrélation est pondérée par les pixels de la personne : le fond
        # autour de la tête ne doit pas décider de la présence du visage.
        scores = []
        for drift in (0.94, 0.97, 1.0, 1.03, 1.06):
            found = _head_patch(prem_frame, base_mask, band, factor * drift)
            if found is None:
                continue
            patch, weights = found
            if patch.shape[0] >= zone.shape[0] or patch.shape[1] > zone.shape[1]:
                continue
            window = cv2.matchTemplate(zone, patch, cv2.TM_CCORR_NORMED, mask=weights)
            valid = window[np.isfinite(window)]
            if valid.size:
                scores.append(float(np.max(valid)))
        if scores:
            score = max(scores)
            checks.append(_check("visage au poste",
                                 f"la tête agrandie reste visible au pic (corrélation personne {FACE_MATCH_MIN:g})",
                                 f"{score:.2f}", score >= FACE_MATCH_MIN))
    return checks


def green_screen_checks(video: Path, fps: float, band: tuple[int, int], masks: Sequence[np.ndarray],
                        bands: Sequence[np.ndarray], params: dict, caption: tuple[int, int, int, int] | None,
                        window: tuple[float, float]) -> list[dict[str, Any]]:
    """Preuves pour Green Screen : le fond illustré est vraiment posé hors de la personne, la personne reste la vidéo
    d'origine, le fond assombri garde le sous-titre lisible, la bande récupère la vidéo d'origine à la fin. Le mp4
    composé ne contient que la fenêtre : tout se lit en temps locaux."""
    top, height = band
    at = param_float(params, "at_s", 1.0)
    hold = param_float(params, "hold_s", 0.9)
    final = (window[1] - window[0]) - 1.0 / fps
    samples = [at + hold * share for share in (0.45, 0.9)]
    hold_frames = _expose(video, samples + [final], fps)
    checks = []
    changed, preserved = [], []
    for position, sample_t in enumerate(samples):
        canvas_frame = hold_frames[position] if position < len(hold_frames) else None
        mask = mask_at(masks, 0, sample_t, fps)
        band_frame = bands[round(sample_t * fps)] if 0 <= round(sample_t * fps) < len(bands) else None
        if canvas_frame is None or mask is None or band_frame is None:
            continue
        core = _core(mask > BINARY)
        if not np.any(core):
            continue
        diff = np.abs(canvas_frame[top:top + height].astype(np.float32) - band_frame.astype(np.float32)).max(axis=2)
        preserved.append(float(np.mean(diff[core])))
        changed.append(_change_share(canvas_frame[top:top + height], band_frame, trigger=BG_CHANGE_TRIGGER))
    if preserved:
        checks.append(_check("personne préservée",
                             f"la personne détourée reste la vidéo d'origine (diff moyenne {CORE_DIFF_MAX} au plus)",
                             " ; ".join(f"{value:.1f}" for value in preserved), max(preserved) <= CORE_DIFF_MAX))
    if changed:
        checks.append(_check("fond remplacé",
                             f"au moins {BG_CHANGE_SHARE_MIN:.0%} des pixels de la bande changent de fond",
                             " ; ".join(f"{value:.0%}" for value in changed),
                             min(changed) >= BG_CHANGE_SHARE_MIN))
    if caption is not None:
        greys = []
        for position in range(len(samples)):
            canvas_frame = hold_frames[position] if position < len(hold_frames) else None
            if canvas_frame is None:
                continue
            piece = canvas_frame[caption[1]:caption[3], caption[0]:caption[2]]
            greys.append(float(np.mean(cv2.cvtColor(piece, cv2.COLOR_BGR2GRAY))))
        if greys:
            checks.append(_check("sous-titres lisibles",
                                 f"le fond assombri garde le sous-titre lisible ({CAPTION_GREY_MAX} de gris au plus)",
                                 " ; ".join(f"{value:.0f}" for value in greys), max(greys) <= CAPTION_GREY_MAX))
    final_canvas = hold_frames[-1] if hold_frames else None
    final_index = round(final * fps)
    base_final = bands[final_index] if 0 <= final_index < len(bands) else None
    if base_final is not None and final_canvas is not None:
        retour = _diff_mean(final_canvas[top:top + height], base_final)
        checks.append(_check("retour",
                             f"bande rendue à la vidéo d'origine à la dernière image (diff moyenne "
                             f"{RETURN_DIFF_MAX} au plus)", f"{retour:.1f}", retour <= RETURN_DIFF_MAX))
    return checks


def couch_wall_checks(video: Path, fps: float, band: tuple[int, int], masks: Sequence[np.ndarray],
                      bands: Sequence[np.ndarray], params: dict, rect: tuple[int, int, int, int],
                      window: tuple[float, float]) -> list[dict[str, Any]]:
    """Preuves pour Couch Wall : le texte peint apparaît vraiment sur le mur (surface et contraste mesurés contre la
    vidéo d'origine), la personne le masque (aucune lettre devant elle), la zone n'empiète pas sur le visage, le mur
    est assez uni et la bande récupère la vidéo d'origine à la fin. Le mp4 composé ne contient que la fenêtre : tout
    se lit en temps locaux."""
    top, height = band
    at = param_float(params, "at_s", 1.0)
    hold = param_float(params, "hold_s", 0.9)
    prem, final = 0.0, (window[1] - window[0]) - 1.0 / fps
    samples = [at + hold * share for share in (0.45, 0.9)]
    prem_frame = _expose(video, [prem], fps)[0]
    hold_frames = _expose(video, samples + [final], fps)
    rect_rows = slice(rect[1], rect[3])
    rect_cols = slice(rect[0], rect[2])
    checks = []
    shares, contrasts, occlusions, overlaps = [], [], [], []
    for position, sample_t in enumerate(samples):
        canvas_frame = hold_frames[position] if position < len(hold_frames) else None
        mask = mask_at(masks, 0, sample_t, fps)
        band_frame = bands[round(sample_t * fps)] if 0 <= round(sample_t * fps) < len(bands) else None
        if canvas_frame is None or band_frame is None:
            continue
        drawn = np.abs(canvas_frame[rect_rows, rect_cols].astype(np.int16)
                       - band_frame[rect_rows, rect_cols].astype(np.int16)).max(axis=2)
        shares.append(float(np.mean(drawn > TEXT_DRAW_TRIGGER)))
        contrasts.append(float(np.max(drawn)))
        if mask is not None:
            inside = _core(mask > BINARY)[rect[1] - top:rect[3] - top, rect[0]:rect[2]]
            if inside.any():
                occlusions.append(int(np.sum((drawn > 10) & inside)))
            overlaps.append(float(np.mean((mask > BINARY)[rect[1] - top:rect[3] - top, rect[0]:rect[2]])))
    if shares:
        checks.append(_check("texte posé",
                             f"lettres visibles sur le mur ({TEXT_SHARE_MIN:.1%} du rect au moins, contraste "
                             f"{TEXT_DIFF_MIN} au moins)",
                             " ; ".join(f"surface {value:.3f}, contraste {contrast:.0f}"
                                        for value, contrast in zip(shares, contrasts)),
                             min(shares) >= TEXT_SHARE_MIN and min(contrasts) >= TEXT_DIFF_MIN))
    if occlusions:
        checks.append(_check("occlusion", f"aucune lettre visible devant la personne ({OCCLUSION_MAX_PX} px au plus)",
                             " ; ".join(str(value) for value in occlusions), max(occlusions) <= OCCLUSION_MAX_PX))
    if overlaps:
        checks.append(_check("visage dégagé", f"la personne occupe au plus {WALL_SHARE_MAX:.0%} du rect de mur",
                             " ; ".join(f"{value:.0%}" for value in overlaps), max(overlaps) <= WALL_SHARE_MAX))
    if prem_frame is not None:
        wall = prem_frame[rect_rows, rect_cols]
        std = float(np.std(cv2.cvtColor(wall, cv2.COLOR_BGR2GRAY)))
        checks.append(_check("mur assez uni", f"support de peinture homogène (écart-type {WALL_STD_MAX:g} au plus)",
                             f"{std:.0f}", std <= WALL_STD_MAX))
    final_canvas = hold_frames[-1] if hold_frames else None
    final_index = round(final * fps)
    base_final = bands[final_index] if 0 <= final_index < len(bands) else None
    if base_final is not None and final_canvas is not None:
        retour = _diff_mean(final_canvas[top:top + height], base_final)
        checks.append(_check("retour",
                             f"bande rendue à la vidéo d'origine à la dernière image (diff moyenne "
                             f"{RETURN_DIFF_MAX} au plus)", f"{retour:.1f}", retour <= RETURN_DIFF_MAX))
    return checks


def checks_for(motion_id: str, video: Path, fps: float, band: tuple[int, int], masks: Sequence[np.ndarray],
               bands: Sequence[np.ndarray], params: dict, caption: tuple[int, int, int, int] | None,
               window: tuple[float, float],
               rect: tuple[int, int, int, int] | None = None) -> list[dict[str, Any]]:
    """Les mesures de vérification propres à chaque technique de lot 2, prises sur le mp4 composé."""
    if motion_id == "frame_break":
        return frame_break_checks(video, fps, band, masks, params, window)
    if motion_id == "green_screen":
        return green_screen_checks(video, fps, band, masks, bands, params, caption, window)
    if motion_id == "couch_wall" and rect is not None:
        return couch_wall_checks(video, fps, band, masks, bands, params, rect, window)
    raise MaskError(f"mesures de vérification inconnues pour la technique de lot 2 : {motion_id}")


def green_background(params: dict, assets_dir: Path, band: tuple[int, int]) -> np.ndarray:
    """Fond illustré du Green Screen : image de la bibliothèque B-roll (id dans params['image']), licence vérifiée,
    recadrée (cover) à la taille de la bande. Échec honnête si l'id est absent, inconnu ou n'est pas une image."""
    image_id = params.get("image")
    if not isinstance(image_id, str) or not image_id:
        raise MaskError("green_screen : id d'image de fond absent des paramètres de l'échantillon")
    library = load_library(assets_dir)
    entry = next((item for item in library.broll if item.id == image_id), None)
    if entry is None:
        raise MaskError(f"green_screen : image « {image_id} » absente de la bibliothèque B-roll")
    if entry.kind != "image":
        raise MaskError(f"green_screen : « {image_id} » est un B-roll vidéo, pas une image de fond")
    backdrop = cv2.imread(str(asset_path(library, "broll", entry)))
    if backdrop is None:
        raise MaskError(f"green_screen : image de fond illisible ({entry.file})")
    top, height = band
    source_h, source_w = backdrop.shape[:2]
    scale = max(1080 / source_w, height / source_h)
    resized = cv2.resize(backdrop, (int(round(source_w * scale)), int(round(source_h * scale))),
                         interpolation=cv2.INTER_AREA)
    left = (resized.shape[1] - 1080) // 2
    crop_top = (resized.shape[0] - height) // 2
    return resized[crop_top:crop_top + height, left:left + 1080]
