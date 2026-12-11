"""Troisième adaptation : la fenêtre de détourage du dernier mot d'affiche couvre aussi la dernière seconde tenue (`queue`),
sinon le mot passerait devant la tête pendant cette seconde. À lancer une seule fois, après adapter_outils_2.py.
"""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"
PATCHES = {
    "style_rl.py": [
        ('    (clip_dir / "windows.json").write_text(json.dumps(fx_windows(rows, blocks, card["clip"])), encoding="utf-8")\n',
         '    (clip_dir / "windows.json").write_text(json.dumps(tail_windows(fx_windows(rows, blocks, card["clip"]), blocks, montage.duration)), encoding="utf-8")\n', 1),
        ("def chained(windows: list) -> list:\n",
         'def tail_windows(windows: list, blocks: list, duration: float) -> list:\n'
         '    """Un détourage qui va jusqu\'au dernier bloc continue sur l\'image tenue qui suit."""\n'
         '    last = blocks[-1]["t1"]\n'
         '    return [{**w, "end": round(duration, 3)} if w.get("matte") and duration > last and w["end"] >= last - .01 else w for w in windows]\n\n\n'
         "def chained(windows: list) -> list:\n", 1),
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
