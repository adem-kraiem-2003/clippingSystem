import json
import re
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np

from clipper.proc import ToolError, run
from clipper.render_models import AudioSpec, EndingSpec, MusicSpec, SfxSpec
from clipper.timeline import Segment

CHANNELS = 2
LEVEL_WINDOW_S = 0.05
GATE_DB = -50.0
SILENT_DB = -120.0
MAX_GAIN_DB = 24.0
LOUDNORM_RANGE_LU = 11
LOUDNORM_KEYS = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
PROTECT_HOP_S = 0.01
PROTECT_RELEASE_HOPS = 3
VOICED_FLOOR_DB = 15.0


def decode_audio(ffmpeg: Path, path: Path, sample_rate: int, filters: Sequence[str] | None = None) -> np.ndarray:
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-i", str(path), "-vn", "-ac", str(CHANNELS),
               "-ar", str(sample_rate)]
    if filters:
        command += ["-af", ",".join(filters)]
    result = subprocess.run([*command, "-f", "f32le", "pipe:1"], capture_output=True)
    if result.returncode != 0:
        raise ToolError(f"décodage audio impossible ({path.name}) : "
                        f"{result.stderr.decode('utf-8', 'replace').strip()[-300:]}")
    return np.frombuffer(result.stdout, "<f4").reshape(-1, CHANNELS).copy()


def voice_filters(audio: AudioSpec) -> list[str]:
    filters = [f"highpass=f={audio.highpass_hz:g}"] if audio.highpass_hz > 0 else []
    if audio.noise_reduction is not None:
        filters.append(f"afftdn=nr={audio.noise_reduction.reduction_db:g}:nf={audio.noise_reduction.floor_db:g}")
    return filters


def _fade(piece: np.ndarray, samples: int) -> np.ndarray:
    count = min(samples, len(piece) // 2)
    if count <= 0:
        return piece
    ramp = np.linspace(0.0, 1.0, count, dtype=np.float32)[:, None]
    faded = piece.copy()
    faded[:count] *= ramp
    faded[len(faded) - count:] *= ramp[::-1]
    return faded


def assemble_voice(voice: np.ndarray, segments: Sequence[Segment], sample_rate: int,
                   join_fade_ms: float) -> np.ndarray:
    total = round(segments[-1].out_end * sample_rate)
    out = np.zeros((total, CHANNELS), np.float32)
    fade = round(join_fade_ms / 1000 * sample_rate)
    for segment in segments:
        if segment.kind == "freeze":
            continue
        first, last = round(segment.out_start * sample_rate), min(round(segment.out_end * sample_rate), total)
        start = round(segment.src_start * sample_rate)
        piece = voice[start:start + last - first]
        if len(piece) < last - first:
            piece = np.concatenate([piece, np.zeros((last - first - len(piece), CHANNELS), np.float32)])
        out[first:last] = _fade(piece, fade)
    return out


def active_level_db(signal: np.ndarray, window_s: float = LEVEL_WINDOW_S, sample_rate: int = 48000) -> float:
    if len(signal) == 0:
        return SILENT_DB
    size = min(max(int(window_s * sample_rate), 1), len(signal))
    usable = len(signal) - len(signal) % size
    power = np.mean(signal[:usable].reshape(-1, size, signal.shape[1]) ** 2, axis=(1, 2))
    active = power[10 * np.log10(power + 1e-20) > GATE_DB]
    return float(10 * np.log10(np.mean(active))) if len(active) else SILENT_DB


def matching_gain(target_db: float, level_db: float) -> float:
    return 10 ** (min(target_db - level_db, MAX_GAIN_DB) / 20)


def _as_stereo(sound: np.ndarray) -> np.ndarray:
    return np.repeat(sound[:, None], CHANNELS, axis=1) if sound.ndim == 1 else sound


def _edges(sound: np.ndarray, fade_in_s: float, fade_out_s: float, sample_rate: int) -> np.ndarray:
    if not fade_in_s and not fade_out_s:
        return sound
    return sound * _edge_fades(len(sound), fade_in_s, fade_out_s, sample_rate)[:, None]


def _during_speech(start_s: float, end_s: float, speech: Sequence[tuple[float, float]]) -> bool:
    return any(a < end_s and start_s < b for a, b in speech)


def place_sfx(length: int, effects: Sequence[SfxSpec], voice_level_db: float, sample_rate: int,
              load: Callable[[str], np.ndarray], speech: Sequence[tuple[float, float]] = ()) -> np.ndarray:
    """Pose chaque effet à son niveau (relatif à la voix), avec ses fondus ; pendant la parole, un effet qui déclare
    un plafond (`voice_cap_db`) ne dépasse jamais la voix moins ce plafond."""
    track = np.zeros((length, CHANNELS), np.float32)
    for effect in effects:
        sound = _edges(_as_stereo(load(effect.asset.file)), effect.fade_in_s, effect.fade_out_s, sample_rate)
        gain_db = effect.gain_db
        end_s = effect.at + len(sound) / sample_rate
        if effect.voice_cap_db is not None and _during_speech(effect.at, end_s, speech):
            gain_db = min(gain_db, effect.voice_cap_db)
        gain = matching_gain(voice_level_db + gain_db, active_level_db(sound, sample_rate=sample_rate))
        start = round(effect.at * sample_rate)
        stop = min(start + len(sound), length)
        if stop > start:
            track[start:stop] += sound[:stop - start] * gain
    return track


def _window_power(signal: np.ndarray, size: int) -> np.ndarray:
    usable = len(signal) - len(signal) % size
    power = np.mean(signal[:usable].reshape(-1, size, signal.shape[1]) ** 2, axis=(1, 2))
    if usable < len(signal):
        power = np.append(power, np.mean(signal[usable:] ** 2))
    return power


def _smooth_gain(gain: np.ndarray, attack: int, release: int) -> np.ndarray:
    """Le gain descend vite (attaque) et remonte lentement (relâchement) : pas de pompage audible."""
    out = np.empty_like(gain)
    level = 1.0
    for index, target in enumerate(gain.tolist()):
        coefficient = attack if target < level else release
        level += (target - level) / max(coefficient, 1)
        out[index] = level
    return out


def _floor_power(reference_db: float | None) -> float:
    """Puissance sous laquelle une fenêtre de voix est une pause (VOICED_FLOOR_DB sous le niveau habituel)."""
    return 0.0 if reference_db is None else 10 ** ((reference_db - VOICED_FLOOR_DB) / 10)


def _guard_power(voice: np.ndarray, hop: int, span: int, count: int, floor: float) -> np.ndarray:
    """Pour chaque pas, la plus basse puissance de voix parmi les fenêtres de 50 ms qui le couvrent et qui contiennent
    de la vraie parole (au-dessus de `floor`) ; l'infini s'il n'y en a aucune (pause : rien à protéger). Ce sont
    exactement les fenêtres que la mesure peut compter, donc la protection n'est jamais plus lâche que la mesure."""
    hops = _window_power(voice, hop)
    padded = np.pad(hops, (span // 2, span - span // 2 - 1), mode="edge")
    sliding = np.convolve(padded, np.ones(span) / span, mode="valid")
    around = np.pad(sliding, (span // 2, span - span // 2 - 1), mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(around, span)
    return np.where(windows > floor, windows, np.inf).min(axis=1)[:count]


def protect_voice(effects: np.ndarray, voice: np.ndarray, speech: Sequence[tuple[float, float]], sample_rate: int,
                  guard_db: float, window_s: float = LEVEL_WINDOW_S, hop_s: float = PROTECT_HOP_S,
                  reference_db: float | None = None) -> np.ndarray:
    """Pendant la parole, ramène les effets sous la voix locale moins `guard_db`. Les effets sont mesurés par pas de
    10 ms (une attaque ne passe pas entre deux fenêtres) et comparés aux fenêtres de parole de 50 ms qui les couvrent.
    Hors parole et dans les pauses (voix très en dessous de `reference_db`), les effets gardent tout leur impact.
    La voix n'est jamais touchée."""
    if not speech or not effects.any():
        return effects
    hop = max(int(hop_s * sample_rate), 1)
    span = max(round(window_s / hop_s), 1)
    sfx_power = _window_power(effects, hop)
    voice_power = _guard_power(voice, hop, span, len(sfx_power), _floor_power(reference_db))
    talking = np.zeros(len(sfx_power), bool)
    for start, end in speech:
        talking[max(int(start * sample_rate) // hop - span, 0):int(np.ceil(end * sample_rate / hop)) + span] = True
    allowed = voice_power * 10 ** (guard_db / 10)
    gain = np.ones(len(sfx_power))
    loud = talking & np.isfinite(allowed) & (sfx_power > allowed) & (sfx_power > 1e-12)
    gain[loud] = np.sqrt(allowed[loud] / sfx_power[loud])
    limited = np.minimum(gain, 1.0)
    neighbours = np.lib.stride_tricks.sliding_window_view(np.pad(limited, 1, mode="edge"), 3).min(axis=1)
    smoothed = _smooth_gain(neighbours, attack=1, release=PROTECT_RELEASE_HOPS)
    centers = (np.arange(len(smoothed)) + 0.5) * hop
    per_sample = np.interp(np.arange(len(effects)), centers, smoothed)
    return (effects * per_sample[:, None]).astype(np.float32)


def dip_envelope(length: int, dips: Sequence[tuple[float, float]], sample_rate: int, ramp_s: float = 0.05
                 ) -> np.ndarray:
    """Enveloppe de la musique : 1 partout, 0 pendant chaque silence après un impact, avec de courtes rampes."""
    envelope = np.ones(length, np.float32)
    ramp = max(round(ramp_s * sample_rate), 1)
    for start_s, end_s in dips:
        start, end = round(start_s * sample_rate), round(end_s * sample_rate)
        if end <= 0 or start >= length:
            continue
        envelope[max(start, 0):min(end, length)] = 0.0
        down = np.linspace(1.0, 0.0, ramp, dtype=np.float32)
        lo = max(start - ramp, 0)
        envelope[lo:start] = np.minimum(envelope[lo:start], down[ramp - (start - lo):])
        hi = min(end + ramp, length)
        envelope[end:hi] = np.minimum(envelope[end:hi], down[::-1][:hi - end])
    return envelope


def masking_report(voice: np.ndarray, effects: np.ndarray, speech: Sequence[tuple[float, float]],
                   sample_rate: int, cap_db: float, window_s: float = LEVEL_WINDOW_S,
                   reference_db: float | None = None) -> dict:
    """Écart le plus fort (dB) entre les effets et la voix sur des fenêtres de 50 ms pendant la parole, et durée
    totale où les effets dépassent voix + `cap_db` : la voix doit rester intelligible. Les fenêtres de pause (voix
    très en dessous de `reference_db`) ne comptent pas."""
    size = max(int(window_s * sample_rate), 1)
    worst, over_cap, over_voice = -120.0, 0, 0
    floor = _floor_power(reference_db)
    for start_s, end_s in speech:
        first, last = round(start_s * sample_rate), min(round(end_s * sample_rate), len(voice))
        for offset in range(first, last - size + 1, size):
            voice_power = float(np.mean(voice[offset:offset + size] ** 2))
            sfx_power = float(np.mean(effects[offset:offset + size] ** 2))
            if sfx_power <= 1e-12 or voice_power <= 1e-12 or voice_power < floor:
                continue
            excess = 10 * np.log10(sfx_power / voice_power)
            worst = max(worst, excess)
            over_cap += excess > cap_db
            over_voice += excess > 0
    seconds = size / sample_rate
    return {"worst_excess_db": round(worst, 1), "over_cap_s": round(over_cap * seconds, 3),
            "over_voice_s": round(over_voice * seconds, 3), "cap_db": cap_db}


def _duck_mask(length: int, speech: Sequence[tuple[float, float]], spec: MusicSpec, sample_rate: int) -> np.ndarray:
    mask = np.zeros(length, np.float32)
    for start, end in speech:
        mask[max(round((start - spec.duck_margin_s) * sample_rate), 0):
             min(round((end + spec.duck_margin_s) * sample_rate), length)] = 1.0
    width = max(round(spec.duck_smooth_s * sample_rate), 1)
    padded = np.concatenate([np.zeros(1), np.cumsum(np.pad(mask, (width // 2, width - width // 2), mode="edge"))])
    return ((padded[width:] - padded[:-width]) / width)[:length].astype(np.float32)


def _edge_fades(length: int, fade_in_s: float, fade_out_s: float, sample_rate: int) -> np.ndarray:
    envelope = np.ones(length, np.float32)
    fade_in, fade_out = min(round(fade_in_s * sample_rate), length), min(round(fade_out_s * sample_rate), length)
    if fade_in:
        envelope[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    if fade_out:
        envelope[length - fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    return envelope


def music_bed(track: np.ndarray, spec: MusicSpec, length: int, speech: Sequence[tuple[float, float]],
              voice_level_db: float, sample_rate: int, dips: Sequence[tuple[float, float]] = ()) -> np.ndarray:
    track = _as_stereo(track)
    piece = track[min(round(spec.offset_s * sample_rate), max(len(track) - 1, 0)):]
    looped = np.tile(piece, (int(np.ceil(length / max(len(piece), 1))), 1))[:length]
    base = matching_gain(voice_level_db + spec.level_db, active_level_db(track, sample_rate=sample_rate))
    ducking = 10 ** (spec.ducking_db * _duck_mask(length, speech, spec, sample_rate) / 20)
    envelope = base * ducking * _edge_fades(length, spec.fade_in_s, spec.fade_out_s, sample_rate)
    if dips:
        envelope = envelope * dip_envelope(length, dips, sample_rate)
    return (looped * envelope[:, None]).astype(np.float32)


def apply_ending(mix: np.ndarray, ending: EndingSpec, sample_rate: int) -> np.ndarray:
    if ending.type != "fade_out":
        return mix
    return (mix * _edge_fades(len(mix), 0.0, ending.duration_s, sample_rate)[:, None]).astype(np.float32)


def write_raw(path: Path, samples: np.ndarray) -> None:
    path.write_bytes(np.ascontiguousarray(samples, dtype="<f4").tobytes())


def raw_input_args(path: Path, sample_rate: int) -> list[str]:
    return ["-f", "f32le", "-ar", str(sample_rate), "-ac", str(CHANNELS), "-i", str(path)]


def measure_loudness(ffmpeg: Path, raw_path: Path, sample_rate: int, target_lufs: float,
                     true_peak_db: float) -> dict[str, str]:
    result = run([ffmpeg, "-hide_banner", "-nostats", *raw_input_args(raw_path, sample_rate), "-af",
                  f"loudnorm=I={target_lufs:g}:TP={true_peak_db:g}:LRA={LOUDNORM_RANGE_LU}:print_format=json",
                  "-f", "null", "-"])
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", result.stderr)
    if result.returncode != 0 or found is None:
        raise ToolError(f"mesure de loudness impossible : {result.stderr.strip()[-300:]}")
    return json.loads(found.group())


def loudnorm_filter(measured: dict[str, str], target_lufs: float, true_peak_db: float) -> str:
    values = ":".join(f"{key.replace('input_', 'measured_').replace('target_', '')}={measured[key]}"
                      for key in LOUDNORM_KEYS)
    return (f"loudnorm=I={target_lufs:g}:TP={true_peak_db:g}:LRA={LOUDNORM_RANGE_LU}:{values}:linear=true"
            ":print_format=none")
