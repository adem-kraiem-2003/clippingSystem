"""Sons des motions : chaque instant interne d'une motion (apparition, élément, pic, fin) peut appeler un rôle sonore
du catalogue. Le moteur choisit le fichier (caractère sonore de la stratégie, intensité, rotation sans répétition
rapprochée), cale l'attaque du son sur l'image exacte de l'événement, puis allège ce qui fatiguerait l'oreille.

Les effets écrits dans la section `sfx` du plan restent tels quels : seuls les sons ajoutés par les motions peuvent
être retirés, et ils le sont avec un avertissement."""
import hashlib
from collections.abc import Sequence
from typing import NamedTuple

from clipper.assets import Library, SoundAsset, sound_duration
from clipper.motion_catalog import Catalog
from clipper.render_models import AssetUse, MotionSpec, SfxSpec
from clipper.styles import SoundStyle, Strategy
from clipper.vocab import SfxLevel

TICK_ROLES = frozenset({"text.tick", "text.click", "data.tick", "text.blip", "ui.click"})
DIP_ROLES = frozenset({"accent.cinematic_hit", "accent.bass_impact"})
LEVEL_ORDER: dict[SfxLevel, int] = {"subtle": 0, "normal": 1, "strong": 2}
SAME_ROLE_GAP_S = 0.25
MAX_SIMULTANEOUS = 2
WINDOW_S = 10.0
REUSE_GAP_S = 10.0
FADE_IN_S, FADE_OUT_S = 0.005, 0.03
VOICE_CAP_DB = -6.0
LONG_SOUND_S = 1.0
LONG_VOICE_CAP_DB = -10.0
DIP_S = 0.3
EPSILON = 1e-6


class Cue(NamedTuple):
    t: float
    roles: tuple[str, ...]
    level: SfxLevel
    priority: int
    motion: str


def wants_sound(clip_id: str, motion: MotionSpec, mode: str, probability: float) -> bool:
    """`on` toujours, `none` jamais ; `auto` suit la probabilité du catalogue, tirée de façon reproductible."""
    if mode != "auto":
        return mode == "on"
    digest = hashlib.sha256(f"{clip_id}:{motion.id}:{motion.type}".encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") / 2 ** 32 < probability


def motion_cues(clip_id: str, motions: Sequence[MotionSpec], modes: dict[str, str], catalog: Catalog,
                allowed: bool) -> list[Cue]:
    cues = []
    for motion in motions:
        entry = catalog.motions[motion.type]
        if not allowed or not wants_sound(clip_id, motion, modes.get(motion.id, "auto"), entry.sfx.probability):
            continue
        for cue in entry.sfx.cues:
            for event in motion.events:
                if event.at == cue.at:
                    cues.append(Cue(event.t, cue.roles, cue.level, motion.priority, motion.id))
    return sorted(cues, key=lambda c: c.t)


def _rank(sound: SoundAsset, cue: Cue, character: Sequence[str]) -> tuple:
    taste = min((character.index(c) for c in sound.character if c in character), default=len(character))
    level = abs(LEVEL_ORDER[sound.intensity or "subtle"] - LEVEL_ORDER[cue.level])
    return taste, level, sound.priority, sound.id


def pick_sound(cue: Cue, library: Library, character: Sequence[str], last_used: dict[str, float],
               clip_id: str) -> SoundAsset | None:
    """Le meilleur son pour le rôle, en écartant ceux déjà entendus depuis moins de REUSE_GAP_S."""
    directory = library.root / "sfx"
    candidates = sorted((s for s in library.sfx if set(s.roles) & set(cue.roles) and (directory / s.file).is_file()),
                        key=lambda s: _rank(s, cue, character))
    if not candidates:
        return None
    best = _rank(candidates[0], cue, character)[:2]
    pool = [s for s in candidates if _rank(s, cue, character)[:2] == best] or candidates
    offset = int(hashlib.sha256(f"{clip_id}:{cue.roles[0]}".encode("utf-8")).hexdigest(), 16) % len(pool)
    rotated = pool[offset:] + pool[:offset]
    fresh = [s for s in rotated if cue.t - last_used.get(s.id, -1e9) >= REUSE_GAP_S]
    others = [s for s in candidates if s not in pool and cue.t - last_used.get(s.id, -1e9) >= REUSE_GAP_S]
    return (fresh or others or sorted(candidates, key=lambda s: last_used.get(s.id, -1e9)))[0]


def place_cues(clip_id: str, cues: Sequence[Cue], library: Library, sound: SoundStyle, strategy: Strategy
               ) -> tuple[list[SfxSpec], list[str]]:
    placed, missing, last_used = [], [], {}
    directory = library.root / "sfx"
    for cue in cues:
        chosen = pick_sound(cue, library, strategy.sound_character, last_used, clip_id)
        if chosen is None:
            missing.append(f"motion {cue.motion} : aucun son pour {' / '.join(cue.roles)} à {cue.t:.2f} s")
            continue
        last_used[chosen.id] = cue.t
        length = sound_duration(directory / chosen.file)
        cap = LONG_VOICE_CAP_DB if (length or 0) > LONG_SOUND_S else VOICE_CAP_DB
        role = next(r for r in cue.roles if r in chosen.roles)
        placed.append(SfxSpec(
            at=round(max(cue.t - chosen.impact_s, 0.0), 3), category=chosen.category, level=cue.level,
            gain_db=sound.sfx_db[cue.level], impact_s=chosen.impact_s, duration_s=length, fade_in_s=FADE_IN_S,
            fade_out_s=FADE_OUT_S, voice_cap_db=cap, role=role, origin=f"motion:{cue.motion}",
            priority=cue.priority, asset=AssetUse(asset_id=chosen.id, file=str(directory / chosen.file),
                                                  license=chosen.license, source=chosen.source,
                                                  attribution=chosen.attribution)))
    return placed, missing


def _impact(effect: SfxSpec) -> float:
    return effect.at + effect.impact_s


def _span(effect: SfxSpec) -> tuple[float, float]:
    return effect.at, effect.at + (effect.duration_s or 0.3)


def _weight(effect: SfxSpec) -> tuple:
    return effect.origin == "plan", LEVEL_ORDER[effect.level], -effect.priority


def is_tick(effect: SfxSpec) -> bool:
    return effect.role in TICK_ROLES and (effect.duration_s or 0) <= 0.2


def thin(effects: Sequence[SfxSpec], strategy: Strategy, strategy_name: str, duration: float
         ) -> tuple[list[SfxSpec], list[str]]:
    """Retire des sons ajoutés par les motions : même rôle à moins de 0,25 s, plus de deux sons superposés, plafond par
    fenêtre de 10 s (tous sons confondus), budget par minute des effets de motion (les tics courts n'y comptent pas).
    Les effets écrits dans le plan ne sont jamais retirés."""
    kept = sorted(effects, key=_impact)
    notes = []

    def drop(effect: SfxSpec, why: str) -> None:
        kept.remove(effect)
        notes.append(f"son {effect.asset.asset_id} de {effect.origin} à {_impact(effect):.2f} s retiré : {why}")

    for first, second in zip(list(kept), list(kept)[1:]):
        if first in kept and second in kept and first.role and first.role == second.role and \
                _impact(second) - _impact(first) < SAME_ROLE_GAP_S:
            loser = min((first, second), key=_weight)
            if loser.origin != "plan":
                drop(loser, f"même rôle ({loser.role}) à moins de {SAME_ROLE_GAP_S:g} s")
    for effect in list(kept):
        start, end = _span(effect)
        together = [e for e in kept if _span(e)[0] < end - EPSILON and start < _span(e)[1] - EPSILON]
        if len(together) > MAX_SIMULTANEOUS:
            loser = min((e for e in together if e.origin != "plan"), key=_weight, default=None)
            if loser is not None and loser in kept:
                drop(loser, f"plus de {MAX_SIMULTANEOUS} sons en même temps")
    for effect in list(kept):
        window = [e for e in kept if 0 <= _impact(e) - _impact(effect) < WINDOW_S]
        while len(window) > strategy.max_sfx_per_10s:
            loser = min((e for e in window if e.origin != "plan"), key=lambda e: (not is_tick(e), *_weight(e)),
                        default=None)
            if loser is None:
                break
            drop(loser, f"plus de {strategy.max_sfx_per_10s} sons en 10 s (stratégie {strategy_name})")
            window.remove(loser)
    budget = strategy.max_motion_sfx_per_min
    allowed = max(1, int(budget * duration / 60 + EPSILON)) if budget else 0
    counted = [e for e in kept if e.origin != "plan" and not is_tick(e)]
    while len(counted) > allowed:
        loser = min(counted, key=_weight)
        drop(loser, f"plus de {allowed} effets de motion sur le clip (stratégie {strategy_name})")
        counted.remove(loser)
    return kept, notes


def music_dips(effects: Sequence[SfxSpec]) -> tuple[tuple[float, float], ...]:
    """Impact puis court silence : la musique s'efface 0,3 s après chaque coup grave (la voix n'est jamais coupée)."""
    return tuple((round(_impact(e), 3), round(_impact(e) + DIP_S, 3)) for e in effects if e.role in DIP_ROLES)
