"""Transcription mot à mot des clips d'une campagne, sans créer de projet clipper : mêmes réglages que clipper
(D:\\clipping-system\\config\\hardware.yaml : large-v3-turbo, CUDA, int8_float16, anglais, VAD).
À lancer avec le Python de clipper (faster_whisper y est installé) :
    D:\\clipping-system\\.venv\\Scripts\\python.exe tools/transcribe_local.py assets/source/opb_01.mp4 [...]
Écrit à côté de chaque vidéo <nom>_words.json ([{"text", "start", "end"}]) et <nom>.txt (texte avec un horodatage par phrase)."""
import json
import os
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

MODEL, DEVICE, COMPUTE, LANGUAGE = "large-v3-turbo", "cuda", "int8_float16", "en"
HF_HOME = "D:/tools/cache/huggingface"     # cache des modèles de clipper : sans lui, le modèle serait retéléchargé

# comme clipper (src/clipper/env.py) : les DLL CUDA des paquets nvidia/* ne sont pas sur le PATH par défaut
for dll_dir in sorted(Path(sysconfig.get_paths()["purelib"]).glob("nvidia/*/bin")):
    os.add_dll_directory(str(dll_dir))
    os.environ["PATH"] = f"{dll_dir}{os.pathsep}{os.environ['PATH']}"
os.environ["HF_HOME"] = HF_HOME

from faster_whisper import WhisperModel  # noqa: E402


def transcribe(model: WhisperModel, video: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
                        str(wav)], check=True)
        segments, _info = model.transcribe(str(wav), language=LANGUAGE, word_timestamps=True, vad_filter=True,
                                           condition_on_previous_text=False)
        words, lines = [], []
        for seg in segments:
            lines.append(f"[{seg.start:6.1f}] {seg.text.strip()}")
            words += [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for w in seg.words or []]
    stem = video.with_suffix("")
    Path(f"{stem}_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    Path(f"{stem}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{video.name} : {len(words)} mots")


if __name__ == "__main__":
    whisper = WhisperModel(MODEL, device=DEVICE, compute_type=COMPUTE)
    for arg in sys.argv[1:]:
        transcribe(whisper, Path(arg))
