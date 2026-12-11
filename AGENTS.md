# AGENTS.md

Workspace with two independent trees; nothing builds here. Read the instruction files of the tree you work in — they are the detailed, authoritative ones.

## Layout

- `clipping-system/` — git repo. Python 3.12 pipeline (Whisper, FFmpeg, YuNet) turning long-form videos into 9:16 Shorts: Claude writes JSON plans, Python validates and executes them. Start with its `AGENTS.md` + `CLAUDE.md`; usage and measured facts in `README.md`. CLI: `.venv\Scripts\clipper.exe`.
- `hyperframes-clipping/` — NOT a git repo. One self-contained folder per clipping campaign:
  - `juvon-shorts/`, `opb-shorts/` — standard HyperFrames authoring projects, each with its own `AGENTS.md`/`CLAUDE.md` (commands: `npm run check` after every composition edit, `npm run render`, preview via `npx hyperframes preview --background`).
  - `lhm-shorts/` (+ episode delivery in `LHM_PUBLICATION_episode_01/`) — no AGENTS.md: rules and frozen style live in `BRIEF_LHM.md` + `PLAYBOOK_LHM.md`.
  - `rawlaw-shorts/` — rules in `BRIEF_RAWLAW.md`. Compositions are **generated** by `tools/*_rl.py` (never hand-edit `clips/<id>/index.html` — `build_rl.py` regenerates it); render with bash `tools/render_rl.sh <id>` (build → HyperFrames render → `master.py` → 720p preview), which sets `HYPERFRAMES_SKIP_SKILLS=1` and copies clip config from the LHM anchor `lhm-shorts/clips/lhm_01n3/`.
  - `motion-library/` — cross-campaign research, nothing wired into the engine; `evidence/` holds third-party images for internal study only, never publish.

## Stale absolute paths — the tree was moved

`hyperframes-clipping` used to live at `D:\hyperframes-clipping`. Scripts, playbooks and render logs still hardcode that old root (e.g. `FONTS` in `build_rl.py`, `LHM=` in `render_rl.sh`), but `D:\hyperframes-clipping` **no longer exists** — everything is now under `D:\clippingsystem\hyperframes-clipping\`. Fix the path in the script you need (or create a junction); don't copy old paths into new code and don't trust old docs' path quotes.

## Environment

- Windows + PowerShell, but several tool scripts are bash (`tools/*.sh`): run them from Git Bash.
- Two Pythons in play: `clipping-system` uses its own `.venv` (3.12, invoke as `.venv\Scripts\python.exe -m ...`); `hyperframes-clipping` tools run on the **global** Python (3.9, has numpy) invoked as `python -X utf8 ...`.
- HyperFrames CLI pinned at `0.8.141` everywhere (npm scripts use `npx --yes hyperframes@0.8.141`; a local copy sits in `D:\tools\hyperframes-0.8.141`). Don't upgrade ad hoc — the pin exists so re-renders stay identical.

## Conventions

- User-facing text is French (briefs, playbooks, audits, docs, CLI output); identifiers and code stay English.
- Each campaign's validated style (typography, camera, sound) is frozen in its BRIEF/PLAYBOOK and explicitly not a variable to experiment with — treat changing it as needing the user's sign-off; working method is audit → diagnosis → plan → prototype on one clip → comparison → validation → deploy.
- `*_archive_*` and `*_sauvegarde_*` folders are read-only snapshots; don't edit or "clean" them.
- Source masters often live outside the workspace (Downloads, Frame.io, drive copies) and are referenced by absolute path — never copy or move them; confirm path presence before running generation scripts.
- Money-bearing campaigns (ClipLaunch rates, submission windows) — never download, publish, or submit a URL without asking; rules per project brief (`BRIEF_LHM.md`, `BRIEF_RAWLAW.md`).
