# AGENTS.md

Local pipeline that turns long-form videos into 9:16 Shorts. Claude decides *what* to cut by writing JSON plans (`clip_plan.json`, `edit/clip_XXX.edit.json`); Python validates and executes them with FFmpeg/Whisper — plans never reach FFmpeg unvalidated. Deep dive: `CLAUDE.md`. Before writing any plan, read the matching skill in `.claude/skills/` (`/clip*`): they hold the authoritative JSON vocabulary.

## Environment

- Windows + PowerShell, Python 3.12 venv at `.venv`; the CLI is `.venv\Scripts\clipper.exe`. Nothing is global: always invoke via `.venv\Scripts\python.exe -m ...`.
- Externals are not pip packages: FFmpeg, Deno, the Whisper HF cache, the YuNet face model and the HyperFrames CLI (local motion renders) are absolute paths in `config/hardware.yaml` (mostly on `D:\tools`). Missing entries fail at runtime with an error naming the config key.
- Call `clipper.env.configure_environment(...)` before importing `faster_whisper` or any heavy model: it adds FFmpeg/Deno/CUDA DLLs to `PATH` and sets `HF_HOME`. Without it GPU transcription fails (`cublas64_12.dll` not found).
- No linter, formatter, pre-commit or CI workflow for the Python code; tests are the only automated verification.

## Commands

- Install: `py -3.12 -m venv .venv`, then `pip install -r requirements.lock.txt` and `pip install -e ".[dev]"` (answers live in `README.md` § Installation).
- Tests: `.venv\Scripts\python.exe -m pytest` (default `addopts` excludes `slow`); GPU/Whisper tests: `pytest -m slow` (only `tests/test_transcribe.py`); single test: `pytest tests/test_plan.py::test_name`.
- Smoke checks: `.venv\Scripts\python.exe scripts\phase0_check.py fixtures|versions|transcribe|render`.
- The pipeline CLI is one command per stage (`new`, `transcribe`, `signals`, `plan`, `extract`, `assets`, `edit`, `motion`, `preview`, `render`, `qc`, `campaign`, `agents`); exact sequences and flags are in `README.md`.

## Config

- `config.load_settings` merges `hardware.yaml` + `pipeline.yaml` + `styles.yaml` + `campaigns.yaml` into one frozen pydantic `Settings` (`extra="forbid"`): adding a YAML key without a matching model field fails at load. `editorial.yaml`, `beats.yaml`, `motions.yaml`, `sfx_kenney.yaml` are loaded separately. Config dir can be overridden with the `CLIPPER_CONFIG_DIR` env var.

## Code wiring

- `cli.py` owns stage commands and calls `register(app)` from `cli_edit.py`, `cli_motion.py`, `cli_campaign.py`, `cli_agents.py`. Every command is `cli_common.environment()` + `with user_errors():`; a new domain exception class must be added to `USER_ERRORS` in `cli_common.py` or users get raw tracebacks.
- `schemas/*.json` are generated from pydantic models, not hand-edited: agent contracts from `agent_contracts.py` (`clipper agents schema`), the edit vocabulary from `edit_schema.py` (`clipper edit schema`). A test (`tests/test_agent_contracts.py`) fails if committed schemas drift from the models.
- Project state is files only: `projects/<date>_<title>/` (git-ignored), one sub-folder per stage plus `project.json` and a regenerated `REPORT.md`. No database; each stage reads what the previous one wrote.
- Idempotency is hash-keyed: `*.meta.json` content keys, `plan_hash`, and preview approvals bound to the exact render-plan hash. Any new input that affects an output must enter the relevant key, or re-runs return stale results.

## Hard rules

- Edit plans anchor on word IDs (`w_000011`, `w_000013:end`, `@start`), never raw timestamps. Cut on measured silences, never exactly on a Whisper word end (word timings are ~100 ms off).
- Two human checkpoints, and Python enforces them: `plan approve` before extraction, `edit approve` (on previews) before the final render. Never approve on the user's behalf; never use `agents adopt --force` to overwrite approved clips without being asked.
- Final renders refuse placeholder watermarks: the campaign watermark PNG is never recreated, `--placeholder` is preview-only.
- Never modify source videos or `clips_raw/` by hand; Claude never drives FFmpeg directly.
- Ollama agents run local-only (4 GB VRAM → `max_concurrent: 1`); `llm.py` refuses remote URLs unless `allow_remote: true`. Agent tests use `tests/agent_fakes.py::FakeClient`, never Ollama.
- User-facing strings (CLI output, README, docs, skills, config comments) are French; identifiers stay English.

## Side project

- `remotion-shorts/` is a separate Node/Remotion app (own `CLAUDE.md`; lint+typecheck in one command: `npm run lint`). It is outside the Python pipeline; motion B-roll assets it depends on are produced locally via the HyperFrames CLI and registered in `assets/broll/library.yaml`.
