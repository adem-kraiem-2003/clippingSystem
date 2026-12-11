"""Deuxième adaptation des outils : la clé de carte `queue` tient la dernière image après le dernier mot (fin nette sur une
phrase que la source enchaîne sans pause). À lancer une seule fois, après adapter_outils.py.
"""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"

PATCHES = {
    "edit_rl.py": [
        ("    return Montage(segments, timed, cursor)\n", '    return Montage(segments, timed, cursor + card.get("queue", 0))\n', 1),
        ("def render_voice(master: Path, segments: list, target: Path) -> None:\n", "def render_voice(master: Path, segments: list, target: Path, tail: float = 0.0) -> None:\n", 1),
        ('    graph = ";".join(chains) + f";{labels}concat=n={len(segments)}:v=0:a=1[out]"\n',
         '    graph = ";".join(chains) + f";{labels}concat=n={len(segments)}:v=0:a=1[cat];[cat]apad=pad_dur={tail:.3f}[out]"\n', 1),
    ],
    "compose_rl.py": [
        ("GRADE = None             # fonction appliquée à chaque image finale, si le style en demande une\n",
         "GRADE = None             # fonction appliquée à chaque image finale, si le style en demande une\n"
         "TAIL_S = 0.0             # durée pendant laquelle la dernière image reste à l'écran après le dernier bloc\n"
         "LAST_IMAGE = None\n", 1),
        ("        encoder.stdin.write(compose(current, block, at, beats).tobytes())\n",
         "        global LAST_IMAGE\n"
         "        LAST_IMAGE = compose(current, block, at, beats)\n"
         "        encoder.stdin.write(LAST_IMAGE.tobytes())\n", 1),
        ("    frames = sum(write_block(encoder, master, block, beats) for block in blocks)\n",
         "    frames = sum(write_block(encoder, master, block, beats) for block in blocks)\n"
         "    for _extra in range(round(TAIL_S * FPS)):\n"
         "        encoder.stdin.write(LAST_IMAGE.tobytes())\n", 1),
    ],
    "style_rl.py": [
        ('    E.render_voice(B.MASTER, montage.segments, clip_dir / "assets" / "sfx" / "voice.wav")\n    K.GRADE = None',
         '    E.render_voice(B.MASTER, montage.segments, clip_dir / "assets" / "sfx" / "voice.wav", card.get("queue", 0))\n'
         '    K.TAIL_S = card.get("queue", 0)\n    K.GRADE = None', 1),
    ],
}


def main() -> None:
    done = {}
    for name, patches in PATCHES.items():
        text = (TOOLS / name).read_text(encoding="utf-8")
        for old, new, count in patches:
            if text.count(old) != count:
                sys.exit(f"{name} : « {old[:60]}… » trouvé {text.count(old)} fois au lieu de {count} ; rien n'est écrit")
            text = text.replace(old, new)
        done[name] = text
    for name, text in done.items():
        with open(TOOLS / name, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print(f"adapté : {name} ({len(PATCHES[name])} remplacements)")


if __name__ == "__main__":
    main()
