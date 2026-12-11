from collections.abc import Callable

import numpy as np

PEAK = 0.89
SEED = 20260929
BEAT_S = 0.5
BAR_S = 2.0
CHORD_S = 4.0
BED_S = 64.0
PROGRESSION_HZ = (
    (110.00, 220.00, 261.63, 329.63),
    (87.31, 174.61, 220.00, 261.63),
    (130.81, 196.00, 261.63, 329.63),
    (98.00, 196.00, 246.94, 293.66),
)


def _time(duration: float, sample_rate: int) -> np.ndarray:
    return np.arange(int(duration * sample_rate)) / sample_rate


def _normalise(signal: np.ndarray) -> np.ndarray:
    peak = float(np.max(np.abs(signal))) or 1.0
    return (signal / peak * PEAK).astype(np.float32)


def _fade_edges(signal: np.ndarray, sample_rate: int, seconds: float = 0.004) -> np.ndarray:
    count = min(int(seconds * sample_rate), len(signal) // 2)
    ramp = np.linspace(0.0, 1.0, count)
    faded = signal.copy()
    faded[:count] *= ramp
    faded[len(faded) - count:] *= ramp[::-1]
    return faded


def _sweep(frequency: np.ndarray, sample_rate: int) -> np.ndarray:
    return np.sin(2 * np.pi * np.cumsum(frequency) / sample_rate)


def _swept_lowpass(noise: np.ndarray, cutoff: np.ndarray, sample_rate: int) -> np.ndarray:
    alpha = 1 - np.exp(-2 * np.pi * cutoff / sample_rate)
    out = np.empty_like(noise)
    level = 0.0
    for i, (sample, weight) in enumerate(zip(noise.tolist(), alpha.tolist())):
        level += weight * (sample - level)
        out[i] = level
    return out


def _box_smooth(signal: np.ndarray, width: int) -> np.ndarray:
    padded = np.concatenate([np.zeros(1), np.cumsum(signal)])
    smoothed = (padded[width:] - padded[:-width]) / width
    return np.concatenate([smoothed, np.full(width - 1, smoothed[-1])])


def whoosh(rng: np.random.Generator, sample_rate: int, duration: float = 0.55, peak_at: float = 0.55) -> np.ndarray:
    t = _time(duration, sample_rate) / duration
    shape = np.where(t < peak_at, t / peak_at, (1 - t) / (1 - peak_at))
    cutoff = 250 + 5200 * shape ** 2
    body = _swept_lowpass(rng.standard_normal(len(t)), cutoff, sample_rate)
    body = body - _box_smooth(body, 64)
    return _normalise(_fade_edges(body * shape ** 1.4, sample_rate))


def transition(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    return whoosh(rng, sample_rate, duration=0.35, peak_at=0.8)


def pop(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(0.12, sample_rate)
    tone = _sweep(380 + 700 * np.exp(-t / 0.018), sample_rate) * np.exp(-t / 0.035)
    return _normalise(_fade_edges(tone, sample_rate, 0.002))


def click(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(0.03, sample_rate)
    tick = rng.standard_normal(len(t)) * np.exp(-t / 0.002) + 0.5 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.004)
    return _normalise(_fade_edges(tick, sample_rate, 0.001))


def hit(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(0.45, sample_rate)
    body = _sweep(50 + 110 * np.exp(-t / 0.05), sample_rate) * np.exp(-t / 0.12)
    snap = _box_smooth(rng.standard_normal(len(t)), 6) * np.exp(-t / 0.008)
    return _normalise(_fade_edges(body + 0.6 * snap, sample_rate, 0.002))


def impact(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(1.2, sample_rate)
    boom = _sweep(38 + 60 * np.exp(-t / 0.12), sample_rate) * np.exp(-t / 0.35)
    crack = _box_smooth(rng.standard_normal(len(t)), 20) * np.exp(-t / 0.06)
    tail = _box_smooth(rng.standard_normal(len(t)), 120) * np.exp(-t / 0.4)
    return _normalise(_fade_edges(boom + 0.8 * crack + 1.5 * tail, sample_rate, 0.002))


def riser(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    duration = 1.8
    t = _time(duration, sample_rate)
    progress = t / duration
    phase_input = 180 * 8 ** progress
    tone = _sweep(phase_input, sample_rate) + 0.4 * _sweep(2 * phase_input, sample_rate)
    air = (rng.standard_normal(len(t)) - _box_smooth(rng.standard_normal(len(t)), 32)) * progress ** 2
    return _normalise(_fade_edges((tone + 0.5 * air) * progress ** 1.6, sample_rate, 0.04))


def _bell(t: np.ndarray, frequency: float, start: float) -> np.ndarray:
    local = np.clip(t - start, 0, None)
    partials = sum(weight * np.sin(2 * np.pi * frequency * n * local)
                   for n, weight in ((1, 1.0), (2, 0.35), (3, 0.15)))
    attack = np.clip(local / 0.003, 0, 1)
    return np.where(t >= start, partials * np.exp(-local / 0.16) * attack, 0.0)


def notification(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(0.7, sample_rate)
    return _normalise(_fade_edges(_bell(t, 880.0, 0.0) + _bell(t, 1318.5, 0.11), sample_rate))


def _metal(t: np.ndarray, frequency: float, start: float, decay_s: float) -> np.ndarray:
    local = np.clip(t - start, 0, None)
    partials = sum(weight * np.sin(2 * np.pi * frequency * ratio * local)
                   for ratio, weight in ((1.0, 1.0), (2.76, 0.5), (5.4, 0.25), (8.93, 0.12)))
    return np.where(t >= start, partials * np.exp(-local / decay_s) * np.clip(local / 0.002, 0, 1), 0.0)


def cash(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Caisse enregistreuse : le tiroir qui claque, la clochette qui tinte, quelques pièces qui tombent."""
    t = _time(1.0, sample_rate)
    thump = 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03)
    drawer = _box_smooth(rng.standard_normal(len(t)), 8) * np.exp(-t / 0.018) + thump
    bell = _metal(t, 2093.0, 0.07, 0.34) + 0.8 * _metal(t, 2637.0, 0.095, 0.3)
    coins = sum(0.35 * _metal(t, frequency, start, 0.05)
                for frequency, start in ((4800.0, 0.16), (5600.0, 0.21), (5100.0, 0.27), (6200.0, 0.33)))
    return _normalise(_fade_edges(0.9 * drawer + 0.45 * bell + coins, sample_rate))


def reverse_whoosh(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Souffle qui enfle et s'arrête net : il aspire vers une coupe (l'attaque est à la fin)."""
    return whoosh(rng, sample_rate, duration=0.6, peak_at=0.94)


def reverse_swell(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Souffle inversé de cymbale : du bruit de plus en plus clair et fort, coupé net à 1,2 s."""
    duration = 1.2
    t = _time(duration, sample_rate)
    progress = t / duration
    air = _swept_lowpass(rng.standard_normal(len(t)), 600 + 9000 * progress ** 2, sample_rate)
    air = air - _box_smooth(air, 24)
    tone = 0.25 * np.sin(2 * np.pi * 110 * t) * progress ** 3
    shaped = (air + tone) * np.expm1(4 * progress) / np.expm1(4)
    return _normalise(_fade_edges(shaped, sample_rate, 0.003))


def _key_click(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(0.04, sample_rate)
    snap = rng.standard_normal(len(t)) * np.exp(-t / 0.0025)
    body = 0.6 * np.sin(2 * np.pi * rng.uniform(1700, 2300) * t) * np.exp(-t / 0.006)
    thump = 0.5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.01)
    return snap + body + thump


def typewriter(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Six frappes de machine à écrire irrégulières, à poser sous un texte qui s'écrit."""
    starts = np.cumsum([0.0, *rng.uniform(0.07, 0.115, 5)])
    events = [(float(s), _key_click(rng, sample_rate) * rng.uniform(0.7, 1.0)) for s in starts]
    track = _place(int((starts[-1] + 0.08) * sample_rate), events, sample_rate)
    return _normalise(_fade_edges(track, sample_rate, 0.002))


def record_scratch(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Disque rayé : un aller-retour de hauteur sur un bruit filtré, pour couper net une phrase."""
    duration = 0.5
    t = _time(duration, sample_rate)
    progress = t / duration
    glide = np.where(progress < 0.45, 900 - 1500 * progress, 225 + 900 * (progress - 0.45))
    tone = _sweep(glide, sample_rate) + 0.5 * _sweep(2 * glide, sample_rate)
    grit = _swept_lowpass(rng.standard_normal(len(t)), 900 + 2500 * np.abs(np.sin(np.pi * progress * 2)), sample_rate)
    envelope = np.clip(progress / 0.03, 0, 1) * np.exp(-progress * 2.2)
    return _normalise(_fade_edges((0.6 * tone + 2.5 * grit) * envelope, sample_rate, 0.003))


def cartoon_boing(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Boing de dessin animé : note qui monte avec un vibrato qui s'éteint."""
    duration = 0.6
    t = _time(duration, sample_rate)
    vibrato = 1 + 0.12 * np.sin(2 * np.pi * 17 * t) * np.exp(-t / 0.25)
    pitch = (180 + 340 * (1 - np.exp(-t / 0.05))) * vibrato
    tone = _sweep(pitch, sample_rate) + 0.3 * _sweep(2 * pitch, sample_rate)
    return _normalise(_fade_edges(tone * np.exp(-t / 0.22), sample_rate, 0.002))


def ambience_light(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    """Ambiance légère de 8 s : souffle doux de pièce et deux notes tenues, bouclable (fondus aux extrémités)."""
    duration = 8.0
    t = _time(duration, sample_rate)
    room = _box_smooth(rng.standard_normal(len(t)), 40)
    room = room - _box_smooth(room, 400)
    shimmer = sum(0.04 * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + i))
                  for i, f in enumerate((523.25, 783.99)))
    return _normalise(_fade_edges(6 * room + shimmer, sample_rate, 1.0)) * 0.5


def _pad(t: np.ndarray, chord_s: float, level: float) -> np.ndarray:
    signal = np.zeros_like(t)
    fade = min(0.8, chord_s / 4)
    chords = int(np.ceil(t[-1] / chord_s)) + 1
    for index in range(chords):
        start = index * chord_s - fade
        window = (t >= start) & (t < start + chord_s + 2 * fade)
        local = t[window] - start
        envelope = np.minimum(np.minimum(local / fade, 1), np.minimum((chord_s + 2 * fade - local) / fade, 1))
        notes = PROGRESSION_HZ[index % len(PROGRESSION_HZ)]
        voices = sum(np.sin(2 * np.pi * f * local) + 0.25 * np.sin(4 * np.pi * f * local)
                     + 0.6 * np.sin(2 * np.pi * f * 1.003 * local) for f in notes[1:])
        bass = np.sin(2 * np.pi * notes[0] * local)
        signal[window] += (0.18 * voices + 0.3 * bass) * envelope
    return signal * level


def pad_calm(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(BED_S, sample_rate)
    tremolo = 1 + 0.08 * np.sin(2 * np.pi * 0.2 * t)
    return _normalise(_fade_edges(_pad(t, CHORD_S, 1.0) * tremolo, sample_rate, 0.5))


def _place(length: int, events: list[tuple[float, np.ndarray]], sample_rate: int) -> np.ndarray:
    track = np.zeros(length)
    for start, shape in events:
        first = int(start * sample_rate)
        stop = min(first + len(shape), length)
        track[first:stop] += shape[:stop - first]
    return track


def pulse_upbeat(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(BED_S, sample_rate)
    beats = np.arange(0, BED_S, BEAT_S)
    x = _time(0.3, sample_rate)
    kick = _sweep(45 + 105 * np.exp(-x / 0.03), sample_rate) * np.exp(-x / 0.12)
    noise = rng.standard_normal(int(0.05 * sample_rate))
    hat = (noise - _box_smooth(noise, 4)) * np.exp(-_time(0.05, sample_rate) / 0.02)
    tail = _time(0.9, sample_rate)
    roots = [PROGRESSION_HZ[int(bar // BAR_S) % len(PROGRESSION_HZ)][0] / 2 for bar in np.arange(0, BED_S, BAR_S / 2)]
    bass = [(start, np.sin(2 * np.pi * root * tail) * np.exp(-tail / 0.25))
            for start, root in zip(np.arange(0, BED_S, BAR_S / 2), roots)]
    drums = (0.9 * _place(len(t), [(b, kick) for b in beats], sample_rate)
             + 0.25 * _place(len(t), [(b + BEAT_S / 2, hat) for b in beats], sample_rate)
             + 0.5 * _place(len(t), bass, sample_rate))
    return _normalise(_fade_edges(drums + _pad(t, BAR_S, 0.35), sample_rate, 0.3))


def tension_drone(rng: np.random.Generator, sample_rate: int) -> np.ndarray:
    t = _time(BED_S, sample_rate)
    drone = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * (f + 0.4) * t) for f in (55.0, 82.4, 110.0))
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 8.0 - np.pi / 2)
    rumble = _box_smooth(rng.standard_normal(len(t)), 400) * 12
    x = _time(0.4, sample_rate)
    pulse = np.sin(2 * np.pi * 50 * x) * np.exp(-x / 0.09)
    beats = _place(len(t), [(start, pulse) for start in np.arange(0.75, BED_S, 1.5)], sample_rate)
    return _normalise(_fade_edges((0.35 * drone + rumble) * swell + 0.5 * beats, sample_rate, 1.0))


RECIPES: dict[str, Callable[[np.random.Generator, int], np.ndarray]] = {
    "whoosh": whoosh, "transition": transition, "pop": pop, "click": click, "hit": hit, "impact": impact,
    "riser": riser, "notification": notification, "cash": cash, "reverse_whoosh": reverse_whoosh,
    "reverse_swell": reverse_swell, "typewriter": typewriter, "record_scratch": record_scratch,
    "cartoon_boing": cartoon_boing, "ambience_light": ambience_light, "pad_calm": pad_calm,
    "pulse_upbeat": pulse_upbeat, "tension_drone": tension_drone,
}


def render_recipe(name: str, sample_rate: int) -> np.ndarray:
    return RECIPES[name](np.random.default_rng(SEED), sample_rate)
