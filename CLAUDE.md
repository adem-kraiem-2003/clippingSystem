# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Workspace overview

This is a workspace root (not a git repo) containing two trees for turning long-form videos into 9:16 Shorts. Identify which tree your task belongs to, then read its own `AGENTS.md` + `CLAUDE.md` (or brief/playbook, see the table below) — they are the authoritative, detailed instructions. `AGENTS.md` at this root is an older, shorter variant of this file (it predates `smj-shorts/`).

Resuming work? Read `docs/HANDOFF_SESSION_2026-11-10.md` (user's standing rules, campaign status table, session history), then the campaign's own state file: `hyperframes-clipping/smj-shorts/ETAT_DU_PROJET.md` for the newest campaign, or the `rawlaw-campagne-4` skill for Raw Law. `docs/CAMPAIGN_4_ANALYSIS_REPORT.md` is another LLM's opinion on Raw Law (checked in `rawlaw-shorts/AVIS_RAPPORT_CAMPAGNE_4.md`), not a spec.

## Trees

### `clipping-system/` — Python pipeline (git repo)

Automated pipeline: Source → Transcription (Whisper) → Signals (audience heatmap, comments, audio energy) → Plan → Extraction → Edit → Preview → Render → QC. Claude writes JSON plans (`clip_plan.json`, `edit/clip_XXX.edit.json`); Python validates and executes with FFmpeg/YuNet. Plans never reach FFmpeg unvalidated.

**CLI**: `.venv\Scripts\clipper.exe` (one command per stage: `new`, `transcribe`, `signals`, `plan`, `extract`, `edit`, `preview`, `render`, `qc`, `campaign`, `agents`).

**Key commands** (PowerShell, from `clipping-system/`):
```powershell
.\.venv\Scripts\python.exe -m pytest                     # tests (excludes slow by default)
.\.venv\Scripts\python.exe -m pytest -m slow             # GPU/Whisper tests
.\.venv\Scripts\python.exe -m pytest tests/test_plan.py::test_name  # single test
.\.venv\Scripts\python.exe scripts\phase0_check.py fixtures|versions|transcribe|render
```

**Architecture**: Project state is files only (`projects/<date>_<title>/`, git-ignored); no database. Config via pydantic (`extra="forbid"`) merging `config/*.yaml`. `schemas/*.json` are generated from pydantic models, not hand-edited — a test fails if they drift. Two human checkpoints enforced in code: plan approval before extraction, preview approval before final render. See `clipping-system/CLAUDE.md` for full details.

**Skills**: the decision steps are packaged as `/clip*` skills in `clipping-system/.claude/skills/` (`/clip`, `/clip-auto`, `/clip-analyze`, `/clip-plan`, `/clip-edit`, …); read the relevant one before writing a plan.

**Sub-project**: `remotion-shorts/` is a separate Node/Remotion app with its own `CLAUDE.md` (`npm run dev`, `npm run lint`).

### `hyperframes-clipping/` — HyperFrames campaigns (not a git repo)

One folder per clipping campaign, each using the HyperFrames framework (HTML compositions, GSAP timelines, `data-*` attributes). Campaign-specific rules live in each campaign's brief; the rules that most often bite are listed here.

| Campaign | Instructions | Specifics |
|---|---|---|
| `juvon-shorts/`, `opb-shorts/` | Own `AGENTS.md` + `CLAUDE.md` | Standard HyperFrames projects: `npm run check` after edits, `npm run render`, `npx hyperframes preview --background`. `juvon-shorts/` also has its own `.claude/skills/`. |
| `lhm-shorts/` | `BRIEF_LHM.md` + `PLAYBOOK_LHM.md` | Typography is frozen and verified by `tools/score_lhm.py` (fingerprint); no motion graphics except charts of numbers said aloud. Render: `tools/render_lhm.sh`. |
| `rawlaw-shorts/` | `BRIEF_RAWLAW.md` + `PLAYBOOK_RAWLAW.md`, skill `rawlaw-campagne-4` | Word-by-word YAML cards in `cartes/`; compositions are **generated**. Logo + handle must stay visible all clip long. |
| `smj-shorts/` (Reach × Social Media Justice, newest) | `ETAT_DU_PROJET.md` (read first), `BRIEF_SMJ.md`, `DIRECTION_CREATIVE.md` | **No AI-generated content** (one strike = permanent ban from all Reach campaigns), **no logos of any kind**, `#SocialMediaJustice` in every caption. Two styles: Style 1 "v7" and Style 2 "Le Dossier" (`style2_premium_storytelling/`). |
| `motion-library/` | `README.md`, `CATALOGUE_REFERENCES.md` (R01–R37) | Cross-campaign research; nothing wired into the engine; `evidence/` is internal only, never publish. |
| `LHM_PUBLICATION_episode_01/`, `LHM_A_TRANSFERER/`, `SMJ_PUBLICATION/` | — | Generated delivery folders (copies of finals + `PUBLICATION.md/.csv`). Regenerate with `tools/publish_*.py` instead of hand-editing. |

**Generated compositions**: in `rawlaw-shorts/` and `smj-shorts/`, `clips/<id>/index.html` is written by `tools/build_rl.py` / the style modules — change the YAML card or the `tools/` module, never the HTML. The `index.html.vN_*` files beside it are intentional history.

**The campaigns share an engine.** `rawlaw-shorts` and `smj-shorts` are forks of the LHM tooling and still depend on `lhm-shorts/`: render scripts copy `hyperframes.json`/`package.json`/`meta.json` from the anchor `lhm-shorts/clips/lhm_01n3/`, mastering (`-14 LUFS`, −1.5 dBTP) is `lhm-shorts/tools/master.py`, and SMJ runs with `PYTHONPATH` containing both `smj-shorts/tools` and `lhm-shorts/tools`. Don't move or rename `lhm-shorts/`.

**Render entry points** (Git Bash, from the campaign folder; the scripts export `HYPERFRAMES_SKIP_SKILLS=1`):
```bash
bash tools/render_rl.sh <id>                  # rawlaw: build → render → master → 720p preview
bash tools/render_style.sh <id> page          # rawlaw: re-render only; reads clips/<id>/state.json, NOT the YAML card
bash tools/render_smj_v7.sh <card> base|matte|page|snap t1,t2   # smj: stages; `page` = compose+render+checks
bash tools/render_lhm.sh                      # lhm
```
Run long renders detached (`nohup … & disown`).

## Environment

- **OS**: Windows + PowerShell. Bash scripts (`tools/*.sh`) run from Git Bash.
- **Three Python invocations**:
  - `clipping-system/.venv` — Python 3.12, invoked as `.venv\Scripts\python.exe -m ...`
  - `hyperframes-clipping` tools — global Python 3.9 (has numpy), invoked as `python -X utf8 ...`
  - the background-removal step (`tools/matte_rl.py`) runs on the `clipping-system` venv interpreter **with `PYTHONPATH=""`**; the render scripts already do this.
- **HyperFrames CLI**: pinned at `0.8.141` everywhere (npm scripts use `npx --yes hyperframes@0.8.141`; the `.sh` scripts call the local copy `D:\tools\hyperframes-0.8.141\node_modules\.bin\hyperframes.cmd`). Don't upgrade ad hoc — the pin ensures re-renders stay identical.
- **External tools** (not pip packages): FFmpeg, Deno, Whisper model, YuNet face model — paths set in `clipping-system/config/hardware.yaml`.
- **`configure_environment`**: Must call `clipper.env.configure_environment()` before importing `faster_whisper` or heavy models (adds FFmpeg/Deno/CUDA DLLs to `PATH`, sets `HF_HOME`). Without it, GPU transcription fails.
- **Bash tool**: commands larger than ~8 KB get truncated — write big files with the Write tool or in chunks under ~5 KB. Don't do Python string replacements containing `\n` inside shell f-strings; use Edit.

## Stale absolute paths

`hyperframes-clipping` used to live at `D:\hyperframes-clipping`, which **no longer exists**. Scripts and playbooks still hardcode that old root — everything is now under `D:\clippingsystem\hyperframes-clipping\`. Fix paths in scripts you touch; don't copy old paths into new code or trust path quotes in old docs.

## Conventions

- **Language**: User-facing text is French (briefs, playbooks, docs, CLI output); identifiers and code stay English. Text published *by a campaign* follows the campaign audience (SMJ and Raw Law captions and on-screen text are US English).
- **Frozen styles**: Each campaign's validated style (typography, camera, sound) is frozen in its BRIEF/PLAYBOOK. Changing it requires the user's sign-off; working method is audit → diagnosis → plan → prototype on one clip → comparison → validation → deploy.
- **Read-only snapshots**: `*_archive_*` and `*_sauvegarde_*` folders — don't edit or clean.
- **Source masters**: Often live outside the workspace (Downloads, Frame.io, drives) referenced by absolute path — never copy or move them; confirm the path exists before running generation scripts.

## User's standing rules (from `docs/HANDOFF_SESSION_2026-11-10.md`)

- **Nothing is downloaded, published, submitted or committed without the user's explicit OK** (file name, source, licence, size when downloading). Only pre-approved exception: open-source animations (Noto emoji, CC BY 4.0 — needs an attribution line). Money-bearing campaigns (ClipLaunch, Reach rates, 30-minute submission windows): never submit a URL.
- **Never delete, move or overwrite an existing file.** Keep the previous version first (`*_v1_note7.mp4`, `archive_*.py`, `.vN_avant_*`); new versions get a new key (`lhm_01n3`, `s02s2`, …). No `rm -rf`.
- **Claude cannot hear audio**: list the passages the user must listen to. **Never give a quality score because checks pass** — the user's note is the only note.
- **No unrequested generated thumbnails/images**; no AI-generated content at all where the campaign forbids it.
- **YouTube tags must come from keywords measured with vidIQ**, never invented phrases (vidIQ credits are scarce: a keyword search or title score costs 5; 3 left as of 12 Nov 2026, refill 1 Dec 2026).
- Prefer an existing open-source library/animation before writing a new one; order of phases: plan → research → references → code.

## Hard rules (clipping-system)

- Edit plans anchor on word IDs (`w_000011`, `w_000013:end`, `@start`), never raw timestamps.
- Cut on measured silences, never exactly on a Whisper word end (word timings are ~100 ms off).
- Claude never drives FFmpeg directly — it decides *what* to cut; Python executes *how*.
- Never modify source videos or `clips_raw/` by hand.
- Never approve plans or previews on the user's behalf.
- Campaign watermark PNG is never recreated; `--placeholder` is preview-only.
- Agent tests use `tests/agent_fakes.py::FakeClient`, never Ollama.

## Hard rules (hyperframes-clipping)

- Always run `npm run check` after editing any `.html` composition (juvon/opb/standalone HyperFrames projects).
- Never hand-edit generated `clips/<id>/index.html` (rawlaw, smj) — see above.
- Campaign briefs override general instructions when they conflict (e.g. SMJ forbids logos and AI content that other campaigns allow). Re-read the brief before reusing a technique from another campaign.
- Displayed text must be words actually spoken; add no figure or fact that is not in the clip.

## Skills

Global (`~/.claude/skills`): `clipping-playbook` (editing styles, cameras, B-roll, sounds, checks, publication — all campaigns), `choisir-motion` (decide which motion each passage gets, or none, before rendering), `rawlaw-campagne-4`, `hyperframes*`, `yt-*` and `ig-*` for packaging. `clipping-system/.claude/skills/` holds the `/clip*` pipeline skills; `juvon-shorts/.claude/skills/` holds the Juvon style/publication skills.
