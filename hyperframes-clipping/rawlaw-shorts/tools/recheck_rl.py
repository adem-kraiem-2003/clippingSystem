"""Deuxième transcription, plus lente, de passages contenant des chiffres ou des noms."""
import os, subprocess, sys, sysconfig, tempfile
from pathlib import Path
for d in sorted(Path(sysconfig.get_paths()["purelib"]).glob("nvidia/*/bin")):
    os.add_dll_directory(str(d)); os.environ["PATH"] = f"{d}{os.pathsep}{os.environ['PATH']}"
os.environ["HF_HOME"] = "D:/tools/cache/huggingface"
from faster_whisper import WhisperModel
ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "source" / "audio_full.wav"
SPANS = [("drive-thru", 1284, 1304), ("docket", 243, 253), ("35 ans", 170, 178), ("turns", 378, 394), ("Laettner", 818, 826),
         ("Ultima", 441, 446), ("ending 14", 3141, 3155), ("Wemby", 600, 612)]
model = WhisperModel("large-v3-turbo", device="cuda", compute_type="int8_float16")
for name, a, b in SPANS:
    with tempfile.TemporaryDirectory(dir=str(ROOT / "tmp")) as tmp:
        clip = Path(tmp) / "c.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(WAV), str(clip)], check=True)
        segs, _ = model.transcribe(str(clip), language="en", beam_size=8, temperature=0, vad_filter=False,
                                   initial_prompt="John Morgan interview. Numbers and names are spelled exactly: Laettner, Ultima, Wemby.")
        print(f"[{name}] " + " ".join(s.text.strip() for s in segs))
