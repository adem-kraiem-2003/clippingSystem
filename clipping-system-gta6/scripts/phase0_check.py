"""Phase 0 environment check and hardware benchmark.

Run from the repo root, one stage at a time:
    fixtures | versions | transcribe [--device D --compute-type T] | render | ytdlp URL
"""

import argparse
import json
import re
import subprocess
import sys
import threading
import time
from importlib import metadata
from pathlib import Path

from clipper.config import HardwareConfig, load_hardware_config
from clipper.env import Toolchain, configure_environment

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "scripts" / "phase0"
REFERENCE_SSML = FIXTURE_DIR / "speech_en.ssml"
TTS_SCRIPT = FIXTURE_DIR / "make_speech.ps1"
TTS_VOICE = "Microsoft Zira Desktop"
WORK_DIR = ROOT / "projects" / "_phase0"
SOURCE_VIDEO = WORK_DIR / "source_en_1080p.mp4"
SOURCE_AUDIO = WORK_DIR / "speech_en.wav"
NUMBER_WORDS = {"1": "one", "3": "three", "5": "five", "8": "eight", "10": "ten"}
MAX_AV_GAP_S = 0.1
PACKAGES = ["faster-whisper", "ctranslate2", "yt-dlp", "yt-dlp-ejs", "scenedetect",
            "opencv-python", "pysubs2", "onnxruntime", "av", "pydantic", "pytest"]


def run(command: list, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run([str(part) for part in command], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kwargs)


def run_checked(command: list, **kwargs) -> subprocess.CompletedProcess:
    result = run(command, **kwargs)
    if result.returncode != 0:
        raise RuntimeError(f"{Path(str(command[0])).name} failed ({result.returncode}): "
                           f"{result.stderr.strip()[-400:]}")
    return result


class VramSampler:
    def __init__(self, interval_s: float = 0.25) -> None:
        self._interval_s = interval_s
        self._samples: list[int] = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self.baseline_mib = 0

    @staticmethod
    def _read_used_mib() -> int:
        query = ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"]
        return int(run(query).stdout.strip().splitlines()[0])

    def _poll(self) -> None:
        while not self._stop.is_set():
            self._samples.append(self._read_used_mib())
            self._stop.wait(self._interval_s)

    def __enter__(self) -> "VramSampler":
        self.baseline_mib = self._read_used_mib()
        self._thread.start()
        return self

    def __exit__(self, *_exc) -> None:
        self._stop.set()
        self._thread.join()

    @property
    def peak_mib(self) -> int:
        return max(self._samples, default=self.baseline_mib)


def normalise(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9']+", text.lower().replace(",", ""))
    return [NUMBER_WORDS.get(token, token) for token in tokens]


def word_error_rate(reference: list[str], hypothesis: list[str]) -> float:
    previous = list(range(len(hypothesis) + 1))
    for i, ref_word in enumerate(reference, start=1):
        current = [i]
        for j, hyp_word in enumerate(hypothesis, start=1):
            substitution = previous[j - 1] + (ref_word != hyp_word)
            current.append(min(previous[j] + 1, current[j - 1] + 1, substitution))
        previous = current
    return previous[-1] / len(reference)


def long_gaps(words: list[dict], min_gap_s: float = 0.8) -> list[dict]:
    return [{"after": before["word"], "at_s": round(before["end"], 2),
             "gap_s": round(after["start"] - before["end"], 2)}
            for before, after in zip(words, words[1:])
            if after["start"] - before["end"] >= min_gap_s]


def probe_duration(toolchain: Toolchain, path: Path) -> float:
    result = run_checked([toolchain.ffprobe, "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path])
    return float(result.stdout.strip())


def fixtures_stage(toolchain: Toolchain) -> dict:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    run_checked(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", TTS_SCRIPT,
                 "-Ssml", REFERENCE_SSML, "-Out", SOURCE_AUDIO, "-Voice", TTS_VOICE])
    audio_s = probe_duration(toolchain, SOURCE_AUDIO)
    run_checked([toolchain.ffmpeg, "-y", "-hide_banner", "-v", "error",
                 "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-i", SOURCE_AUDIO,
                 "-t", f"{audio_s:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                 "-movflags", "+faststart", SOURCE_VIDEO])
    return {"audio": SOURCE_AUDIO.name, "audio_s": round(audio_s, 2),
            "video": SOURCE_VIDEO.name, "video_s": round(probe_duration(toolchain, SOURCE_VIDEO), 2),
            "video_mb": round(SOURCE_VIDEO.stat().st_size / 1e6, 1)}


def transcribe_stage(config: HardwareConfig, device: str, compute_type: str) -> dict:
    from faster_whisper import WhisperModel
    from faster_whisper.utils import download_model

    settings = config.whisper
    started = time.perf_counter()
    download_model(settings.model)
    download_s = time.perf_counter() - started

    with VramSampler() as vram:
        started = time.perf_counter()
        model = WhisperModel(settings.model, device=device, compute_type=compute_type)
        load_s = time.perf_counter() - started

        started = time.perf_counter()
        segments, info = model.transcribe(str(SOURCE_AUDIO), language=settings.language,
                                          word_timestamps=True, vad_filter=settings.vad_filter,
                                          condition_on_previous_text=settings.condition_on_previous_text)
        words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                  "probability": round(w.probability, 3)}
                 for segment in segments for w in segment.words]
        transcribe_s = time.perf_counter() - started

    out_path = WORK_DIR / f"words_{device}_{compute_type}.json"
    out_path.write_text(json.dumps(words, indent=1), encoding="utf-8")
    reference = normalise(re.sub(r"<[^>]+>", " ", REFERENCE_SSML.read_text(encoding="utf-8")))
    hypothesis = normalise(" ".join(w["word"] for w in words))
    return {
        "device": device, "compute_type": compute_type, "model": settings.model,
        "download_s": round(download_s, 1), "load_s": round(load_s, 1),
        "audio_s": round(info.duration, 1), "transcribe_s": round(transcribe_s, 1),
        "speed_x_realtime": round(info.duration / transcribe_s, 1),
        "vram_peak_mib": vram.peak_mib, "vram_baseline_mib": vram.baseline_mib,
        "word_count": len(words), "reference_word_count": len(reference),
        "wer": round(word_error_rate(reference, hypothesis), 3),
        "pauses_found": long_gaps(words), "words_file": str(out_path.relative_to(ROOT)),
        "text": " ".join(w["word"] for w in words),
    }


def build_captions(words: list[dict], path: Path, words_per_event: int = 3) -> None:
    import pysubs2

    subs = pysubs2.SSAFile()
    subs.info["PlayResX"], subs.info["PlayResY"] = "1080", "1920"
    subs.styles["Default"] = pysubs2.SSAStyle(
        fontname="Arial", fontsize=84, bold=True, outline=6, shadow=0, marginv=420,
        primarycolor=pysubs2.Color(255, 255, 255), outlinecolor=pysubs2.Color(0, 0, 0),
        alignment=pysubs2.Alignment.BOTTOM_CENTER)
    for i in range(0, len(words), words_per_event):
        chunk = words[i:i + words_per_event]
        subs.events.append(pysubs2.SSAEvent(
            start=int(chunk[0]["start"] * 1000), end=int(chunk[-1]["end"] * 1000),
            text=" ".join(w["word"] for w in chunk)))
    subs.save(str(path))


def encode_vertical(toolchain: Toolchain, config: HardwareConfig, encoder: str, out_name: str) -> dict:
    settings = config.encode
    video_args = (["-c:v", "h264_nvenc", "-preset", settings.nvenc.preset, "-rc", "vbr",
                   "-cq", str(settings.nvenc.cq), "-b:v", "0"] if encoder == "h264_nvenc"
                  else ["-c:v", "libx264", "-preset", settings.x264.preset, "-crf", str(settings.x264.crf)])
    command = [toolchain.ffmpeg, "-y", "-hide_banner", "-nostats", "-loglevel", "error",
               "-i", SOURCE_VIDEO.name,
               "-vf", "crop=608:1080:656:0,scale=1080:1920:flags=lanczos,ass=captions.ass",
               "-af", f"loudnorm=I={settings.target_lufs}:TP=-1.5:LRA=11",
               *video_args, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", settings.audio_bitrate,
               "-ar", "48000", "-movflags", "+faststart", out_name]
    started = time.perf_counter()
    result = run(command, cwd=WORK_DIR)
    elapsed = time.perf_counter() - started
    out_path = WORK_DIR / out_name
    return {"encoder": encoder, "ok": result.returncode == 0, "stderr": result.stderr.strip()[:400],
            "elapsed_s": round(elapsed, 1), "size_mb": round(out_path.stat().st_size / 1e6, 1)
            if out_path.exists() else None}


def filter_log(toolchain: Toolchain, path: Path, stream_flag: str, filter_args: list[str]) -> str:
    return run_checked([toolchain.ffmpeg, "-hide_banner", "-i", path, *filter_args, stream_flag,
                        "-f", "null", "-"]).stderr


def quality_report(toolchain: Toolchain, path: Path) -> dict:
    probe = json.loads(run_checked([toolchain.ffprobe, "-v", "error", "-show_streams", "-show_format",
                                    "-of", "json", path]).stdout)
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    decode = run([toolchain.ffmpeg, "-v", "error", "-i", path, "-f", "null", "-"])
    black = filter_log(toolchain, path, "-an", ["-vf", "blackdetect=d=0.5:pix_th=0.10"])
    freeze = filter_log(toolchain, path, "-an", ["-vf", "freezedetect=n=-60dB:d=2"])
    silence = filter_log(toolchain, path, "-vn", ["-af", "silencedetect=noise=-35dB:d=0.8"])
    decode_errors = decode.stderr.strip()[:300] or (f"exit code {decode.returncode}" if decode.returncode else None)
    av_gap_s = abs(float(video["duration"]) - float(audio[0]["duration"])) if audio else None
    return {
        "file": path.name, "duration_s": round(float(probe["format"]["duration"]), 2),
        "av_gap_s": round(av_gap_s, 3) if av_gap_s is not None else None,
        "av_gap_ok": av_gap_s is not None and av_gap_s <= MAX_AV_GAP_S,
        "video": f'{video["codec_name"]} {video["width"]}x{video["height"]} {video["pix_fmt"]}',
        "audio": f'{audio[0]["codec_name"]} {audio[0]["sample_rate"]}Hz' if audio else None,
        "decode_errors": decode_errors,
        "black_segments": len(re.findall(r"black_start", black)),
        "frozen_segments": len(re.findall(r"freeze_start", freeze)),
        "silences": [{"start": float(s), "duration": float(d)}
                     for s, d in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_duration: ([\d.]+)",
                                            silence)],
    }


def render_stage(toolchain: Toolchain, config: HardwareConfig) -> dict:
    words = json.loads((WORK_DIR / f"words_{config.whisper.device}_{config.whisper.compute_type}.json")
                       .read_text(encoding="utf-8"))
    build_captions(words, WORK_DIR / "captions.ass")
    runs = [encode_vertical(toolchain, config, "h264_nvenc", "short_nvenc.mp4"),
            encode_vertical(toolchain, config, "libx264", "short_x264.mp4")]
    reports = [quality_report(toolchain, WORK_DIR / name)
               for name, item in zip(("short_nvenc.mp4", "short_x264.mp4"), runs) if item["ok"]]
    run_checked([toolchain.ffmpeg, "-y", "-v", "error", "-ss", "12", "-i", WORK_DIR / "short_nvenc.mp4",
                 "-frames:v", "1", WORK_DIR / "frame_nvenc.png"])
    return {"encodes": runs, "quality": reports}


def versions_stage(toolchain: Toolchain) -> dict:
    import ctranslate2

    installed = {}
    for package in PACKAGES:
        try:
            installed[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            installed[package] = None
    return {
        "python": sys.version.split()[0], "packages": installed,
        "ffmpeg": run_checked([toolchain.ffmpeg, "-version"]).stdout.splitlines()[0],
        "deno": run_checked([toolchain.deno, "--version"]).stdout.splitlines()[0],
        "cuda_devices": ctranslate2.get_cuda_device_count(),
        "cuda_compute_types": sorted(ctranslate2.get_supported_compute_types("cuda")),
        "cpu_compute_types": sorted(ctranslate2.get_supported_compute_types("cpu")),
    }


def ytdlp_stage(url: str) -> dict:
    executable = Path(sys.executable).parent / "yt-dlp.exe"
    base = [executable, "-v", "--simulate", "--no-playlist", "-f", "bv*[height<=1080]+ba/b",
            "--print", "%(title)s | %(duration)ss | %(height)sp | %(format_id)s"]
    default = run([*base, url])
    challenge = run([*base, "--extractor-args", "youtube:player_client=mweb", url])
    return {
        "version": run([executable, "--version"]).stdout.strip(),
        "returncode": default.returncode, "stdout": default.stdout.strip(),
        "js_runtimes": re.findall(r"JS runtimes: (.+)", default.stderr),
        "deno_solved_challenge": "Solving JS challenges using deno" in challenge.stderr,
        "problems": [line for line in default.stderr.splitlines() if line.startswith(("WARNING", "ERROR"))][:5],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    transcribe = stages.add_parser("transcribe")
    transcribe.add_argument("--device")
    transcribe.add_argument("--compute-type")
    stages.add_parser("fixtures")
    stages.add_parser("versions")
    stages.add_parser("render")
    stages.add_parser("ytdlp").add_argument("url")
    args = parser.parse_args()

    config = load_hardware_config(ROOT / "config" / "hardware.yaml")
    toolchain = configure_environment(config.paths)
    if args.stage == "fixtures":
        result = fixtures_stage(toolchain)
    elif args.stage == "transcribe":
        result = transcribe_stage(config, args.device or config.whisper.device,
                                  args.compute_type or config.whisper.compute_type)
    elif args.stage == "render":
        result = render_stage(toolchain, config)
    elif args.stage == "ytdlp":
        result = ytdlp_stage(args.url)
    else:
        result = versions_stage(toolchain)
    report = json.dumps(result, indent=1)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    (WORK_DIR / f"results_{args.stage}.json").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
