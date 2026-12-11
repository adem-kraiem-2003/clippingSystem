"""Style sobre pour les Shorts sentimentaux de Juvon (campagne Clingman Clips) : sous-titres doux, titres en serif,
fondu noir sous les sous-titres incrustés de la source, musique de fond, bips sur les gros mots.

S'appuie sur shorts.py ; les clips de la vidéo Cancún lisent leurs mots et leur suivi de visage dans le projet clipper
2026-10-29_spending-7-000-in-cancun-on-a-random."""
import json
import shutil
import subprocess
from pathlib import Path

import shorts as S

CANCUN_PROJECT = Path(r"D:\clipping-system\projects\2026-10-29_spending-7-000-in-cancun-on-a-random")
MUSIC_LIBRARY = Path(r"D:\clipping-system\assets\music")
CREAM, GOLD = "#F3ECD9", "#F5C451"
PROFANITY = {"fuck": "F***", "shit": "SH*T", "ass": "A**"}

SOFT_CSS = r"""
#progress { height: 4px; background: #F5C451; }
#topbar { font: 700 italic 44px "Serif"; color: #F3ECD9; text-shadow: 0 4px 20px rgba(0,0,0,.7); }
.cam video { filter: saturate(1.05) contrast(1.03); }
.vignette { background: radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,.5) 100%); }
/* sous-titres doux : mots atténués jusqu'à ce qu'ils soient dits, mot clé en or */
.cap { line-height: 1.18; animation: soft-cap .18s ease-out both; }
.cap .w { margin: 0 14px; }
.cap .w b { font: 700 76px "UI"; -webkit-text-stroke: 0; paint-order: normal; color: #fff; opacity: .4;
  text-shadow: 0 4px 22px rgba(0,0,0,.85), 0 1px 3px rgba(0,0,0,.9); animation: soft-on .22s ease-out var(--a) forwards; }
.cap .w.gold b, .cap .w.green b, .cap .w.red b { color: #F5C451; animation-name: soft-on; }
.cap .w.red i, .cap .w.green i, .cap .w.gold i { display: none; }
@keyframes soft-cap { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
@keyframes soft-on { from { opacity: .4; transform: translateY(5px); } to { opacity: 1; transform: none; } }
/* fondu noir sous la parole : masque les sous-titres incrustés de la source */
.plate-solid { position: absolute; left: 0; right: 0; bottom: 0; height: 340px;
  background: linear-gradient(to bottom, transparent 0, rgba(0,0,0,.97) 22%, #000 30%); }
.plate-lite { position: absolute; left: 0; right: 0; bottom: 0; height: 360px;
  background: linear-gradient(to bottom, transparent 0, rgba(0,0,0,.7) 100%); }
/* titre en serif qui monte puis s'efface */
.soft-title { position: absolute; left: 44px; right: 44px; animation: soft-rise .7s cubic-bezier(.16,1,.3,1) both,
  soft-out .35s ease-in var(--o) forwards; }
.soft-title em { display: block; font: 700 28px "UI"; font-style: normal; letter-spacing: .22em; color: var(--c, #F5C451);
  text-shadow: 0 2px 14px rgba(0,0,0,.8); }
.soft-title b { display: block; margin-top: 6px; font: 700 italic var(--fs, 80px)/1.02 "Serif"; color: #F3ECD9;
  text-shadow: 0 6px 28px rgba(0,0,0,.78); }
.soft-title i { display: block; width: 130px; height: 4px; margin-top: 14px; background: var(--c, #F5C451); border-radius: 2px;
  transform-origin: 0 50%; animation: strike .5s cubic-bezier(.16,1,.3,1) .2s both; }
@keyframes soft-rise { from { transform: translateY(26px); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes soft-out { to { opacity: 0; transform: translateY(-10px); } }
"""


def left_for(fx: float, x: float = 540) -> int:
    """Décalage horizontal de la vidéo pour que le point d'abscisse fx (fraction de la largeur source) tombe en x."""
    return int(round(min(0, max(-(S.SCALED_W - S.W), x - fx * S.SCALED_W))))


def use_cancun() -> None:
    S.SOURCE_PROJECT = CANCUN_PROJECT


def tone_amplitudes(src: Path, spans: list, sr: int = 16000) -> list:
    """Amplitude crête du bip pour chaque gros mot : niveau efficace de la voix autour du mot (1,5 s avant et après, mot
    exclu) x 0,9, borné. Un bip fixe était 1,7 fois plus fort que la voix dans le clip 003 (voix plus basse)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    amps = []
    for a, b in spans:
        before = audio[max(0, int((a - 1.5) * sr)): max(0, int((a - 0.2) * sr))]
        after = audio[int((b + 0.2) * sr): int((b + 1.5) * sr)]
        ctx = np.concatenate([before, after])
        rms = float(np.sqrt((ctx ** 2).mean())) if len(ctx) else 0.08
        amps.append(min(max(rms * 0.9 * 1.4142, 0.02), 0.3))
    return amps


def bleep_source(raw_id: str, name: str, spans: list) -> Path:
    """Copie la vidéo brute dans assets/video/<name>_source.mp4 avec un bip à la place de chaque (début, fin) en s,
    au niveau de la voix qui l'entoure (tone_amplitudes)."""
    src = CANCUN_PROJECT / "clips_raw" / f"{raw_id}_source.mp4"
    dst = S.ROOT / "assets" / "video" / f"{name}_source.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_file() and dst.stat().st_mtime > src.stat().st_mtime and dst.stat().st_mtime > Path(__file__).stat().st_mtime:
        return dst
    gate = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in spans) or "0"
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                    capture_output=True, text=True, check=True).stdout.strip())
    amps = tone_amplitudes(src, spans) if spans else []
    level = "+".join(f"{amp:.4f}*between(t,{a:.3f},{b:.3f})" for amp, (a, b) in zip(amps, spans)) or "0"
    tone = f"({level})*sin(2*PI*1000*t)"
    graph = (f"[0:a]volume=0:enable='{gate}'[m];aevalsrc='{tone}|{tone}':s=48000:d={duration:.3f}[t];"
             "[m][t]amix=inputs=2:normalize=0:duration=first[a]")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-filter_complex", graph,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    return dst


def music_tag(name: str, duration: float, mean_db: float = -33.0, fade_in: float = 1.5, fade_out: float = 1.8,
              track: int = 4) -> str:
    """Fond musical local (pad généré) découpé à la durée du clip, avec fondus, calé sur un niveau moyen sous la voix."""
    out = S.OUT / "assets" / "sfx" / f"music_{name}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(MUSIC_LIBRARY / f"{name}.wav"),
                    "-t", f"{duration:.3f}", "-af",
                    f"afade=t=in:d={fade_in},afade=t=out:st={duration - fade_out:.3f}:d={fade_out}", str(out)], check=True)
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "volumedetect", "-f", "null", "-"],
                           capture_output=True, text=True, errors="replace").stderr
    level = float(probe.split("mean_volume:")[1].split("dB")[0])
    gain = 10 ** ((mean_db - level) / 20)
    return (f'<audio id="music" src="assets/sfx/music_{name}.wav" data-start="0" data-duration="{duration:.3f}" '
            f'data-track-index="{track}" data-volume="{gain:.3f}" data-audio-group="master"></audio>')


def title(tag: str, text: str, y: int, dur: float, fs: int = 80, color: str = GOLD) -> str:
    """Titre en serif avec une étiquette ; `dur` = durée du calque (le titre s'efface 0,35 s avant la fin)."""
    return (f'<div class="soft-title" style="top:{y}px;--o:{max(dur - .35, .1):.3f}s;--fs:{fs}px;--c:{color}">'
            f'<em>{tag}</em><b>{text}</b><i></i></div>')


def shots_and_cameras(spec: list, edit: S.Edit) -> tuple:
    """spec : (enveloppe, début source, fin source, abscisse du visage en fraction, y d'origine, échelle début, échelle fin,
    suivi du visage ? (clip brut à lire) ou None). Renvoie (SHOTS, CAMERAS) pour S.video_tags et S.page."""
    shots, cameras = [], {}
    for cam, a, b, fx, oy, s0, s1, track in spec:
        left = left_for(fx)
        shots.append((cam, a, b, left))
        scale = [(edit.out(a), s0), (edit.out(b), s1)]
        follow = []
        if track:
            follow = [(edit.out(t), x) for t, x in S.face_track(track, a, b, left)]
        cameras[cam] = S.Camera(origin=(540, oy), left=left, scale=scale, follow=follow)
    return shots, cameras


def build_clip(raw: str, name: str, headline: str, edit: S.Edit, spec: list, overlays: list, tones: dict, sfx: list,
               topbar: str, music: str = "pad_calm", mean_db: float = -33.0) -> str:
    """Page HyperFrames complète d'un clip Cancún : bips, projet, plans, sous-titres, sons et musique."""
    use_cancun()
    censored = bleep_source(raw, name, bleep_spans(raw))
    S.prepare_project(name)
    shutil.copy2(censored, S.OUT / "assets" / "video" / censored.name)
    shots, cameras = shots_and_cameras(spec, edit)
    ws = S.words(raw, edit)
    video = f"assets/video/{name}_source.mp4"
    return S.page(name.replace("_", "-"), f"{name} — {headline}", edit.duration, S.video_tags(video, shots, edit), cameras,
                  overlays, S.captions(ws, edit.duration, [], tones, PROFANITY),
                  S.sfx_tags(sfx) + "\n" + music_tag(music, edit.duration, mean_db), topbar, SOFT_CSS)


def write_index(html: str, edit: S.Edit, sfx: list) -> None:
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{S.OUT.name}/index.html écrit, {edit.duration} s, {len(sfx)} sons")


def load_words(raw_id: str) -> list:
    return json.loads((CANCUN_PROJECT / "clips_raw" / f"{raw_id}_words.json").read_text(encoding="utf-8"))


def bleep_spans(raw_id: str, edit_range: tuple = (0.0, 1e9)) -> list:
    """Intervalles (début, fin) des gros mots du clip brut, avec une petite marge, pour le bip."""
    spans = []
    for w in load_words(raw_id):
        key = w["word"].strip().strip(".,?!").lower()
        if key in PROFANITY or key == "motherfucker":
            spans.append((max(w["start"] - .03, 0), w["end"] + .05))
    return spans
