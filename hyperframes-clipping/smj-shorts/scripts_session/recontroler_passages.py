"""Deuxième transcription, lente (faisceau large, sans voix de référence), de courts passages de la source d'un clip.

    D:\\clippingsystem\\clipping-system\\.venv\\Scripts\\python.exe -X utf8 scripts_session/recontroler_passages.py

Sert à trancher une différence entre les sous-titres et une transcription de l'audio final : on réécoute la source, pas le montage.
"""
import os
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

for dll_dir in sorted(Path(sysconfig.get_paths()["purelib"]).glob("nvidia/*/bin")):
    os.add_dll_directory(str(dll_dir))
    os.environ["PATH"] = f"{dll_dir}{os.pathsep}{os.environ['PATH']}"
os.environ["HF_HOME"] = "D:/tools/cache/huggingface"
from faster_whisper import WhisperModel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "source" / "audio_full.wav"
SPANS = [("« it'd be algorithmic feeds »", 1525.6, 1529.6), ("« they realize / realized »", 1516.6, 1519.4),
         ("« that they they patented »", 1530.2, 1533.0)]
PROMPT = "Anthony Johnson interview about social media addiction, algorithmic feeds, autoplay, pull to refresh, dopamine, freemium."
model = WhisperModel("large-v3-turbo", device="cuda", compute_type="int8_float16")
for label, a, b in SPANS:
    for beam in (5, 10):
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp) / "c.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(WAV), "-ac", "1", "-ar", "16000", str(clip)], check=True)
            segments, _ = model.transcribe(str(clip), language="en", beam_size=beam, temperature=0, vad_filter=False,
                                           initial_prompt=PROMPT if beam == 10 else None, word_timestamps=True)
            words = [(w.word.strip(), round(a + w.start, 2)) for s in segments for w in s.words]
            print(f"{label} (faisceau {beam}) : " + " ".join(f"{w}@{t}" for w, t in words))
