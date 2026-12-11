import subprocess
from pathlib import Path

from clipper.frames import contact_sheet_command, make_contact_sheet
from clipper.proc import run_checked


def test_contact_sheet_command_samples_evenly_and_stamps_absolute_times() -> None:
    command = contact_sheet_command(Path("ffmpeg"), Path("src.mp4"), 3497.8, 3533.8, Path("sheet.jpg"),
                                    count=6, columns=3, width=426, font_file=Path("C:/Windows/Fonts/arial.ttf"))

    assert command[command.index("-ss") + 1] == "3497.800"
    assert command[command.index("-t") + 1] == "36.000"
    graph = command[command.index("-vf") + 1]
    assert "gte(t-prev_selected_t\\,6.000000)" in graph
    assert "pts\\:hms\\:3497.800" in graph
    assert "fontfile='C\\:/Windows/Fonts/arial.ttf'" in graph
    assert graph.endswith("tile=3x2")


def test_make_contact_sheet_writes_one_mosaic_image(toolchain, sample_video: Path, tmp_path: Path) -> None:
    sheet = make_contact_sheet(toolchain, sample_video, 0.0, 6.0, tmp_path / "sheet.jpg", count=4, columns=2, width=160)

    size = run_checked([toolchain.ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "csv=p=0", sheet]).stdout.strip()
    assert size == "320,180"


def test_each_tile_shows_the_moment_its_label_announces(toolchain, tmp_path: Path) -> None:
    clock = tmp_path / "clock.mp4"
    run_checked([toolchain.ffmpeg, "-y", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                 "color=c=black:s=160x90:r=10:d=6,format=rgb24,geq=r='255*T/6':g=0:b=0",
                 "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv444p", clock])
    sheet = make_contact_sheet(toolchain, clock, 0.0, 6.0, tmp_path / "sheet.png", count=3, columns=3, width=160)

    decoded = subprocess.run([str(toolchain.ffmpeg), "-hide_banner", "-v", "error", "-i", str(sheet), "-vf",
                              "scale=3:1:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
                             capture_output=True, check=True).stdout
    tile_reds = [decoded[i * 3] for i in range(3)]
    assert all(abs(red - 255 * moment / 6) <= 25 for red, moment in zip(tile_reds, (0, 2, 4))), tile_reds
