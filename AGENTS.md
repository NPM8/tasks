# Repository Guidelines

## Project Structure & Module Organization
- Source: `src/agent_orch/` — pure modules (no side effects). Key modules: `config.py`, `discovery.py`, `selection.py`, `prompts.py`, `agents.py`, `gitops.py`, `tmux.py`, `runner.py`, `project_cfg.py`.
- Orchestration: `src/agent_orch/orchestrator.py` — the only side‑effectful code (tmux, subprocess, git).
- CLI entrypoints: `src/agent_orch/cli.py` (console scripts in `pyproject.toml`).
- Tests: `tests/` (unit tests for selection, prompts, agents, frontmatter).
- Assets: `views/`, `Snippets/` for Obsidian; sample content in `projects/`.

## Build, Test, and Development Commands
- Install: `make install` (editable install, shell helpers, logs dir).
- Run loop: `make run` or `agent-orch`.
- Single iteration: `make once` or `agent-orch-once`.
- Open tmux: `make open` or `agent-orch-open`.
- Tests: `pytest -q`.
- Lint/format: `make lint` (ruff check), `make format` (ruff fix).
- Handy: `eval "$(agent-orch-cd)"` to add a `tasks` alias in the current shell.

## Coding Style & Naming Conventions
- Python 3.9+, 4‑space indentation, PEP 8 naming: modules/functions `snake_case`, classes `CapWords`.
- Purity: keep business logic pure in `src/agent_orch/*`; put I/O, subprocess, tmux, and git only in `orchestrator.py`.
- Keep functions small and composable; avoid unnecessary complexity and unrelated changes.

## Testing Guidelines
- Framework: `pytest`. Place tests under `tests/`, name files `test_*.py`.
- Prefer fast, isolated unit tests (use `tmp_path` for filesystem cases).
- Add tests alongside changes to selection rules, templating, command building, or frontmatter behavior.
- Run `pytest -q` and `make lint` before submitting.

## Commit & Pull Request Guidelines
- Commits: concise, scoped; prefer Conventional Commits (e.g., `feat:`, `fix:`, `docs:`, `refactor:`).
- PRs: include a clear description, rationale, screenshots/log snippets when relevant.
- Requirements: passing tests, clean lint, updated docs (e.g., README, AGENTS.md) when behavior changes.
- Focused diffs only; avoid drive‑by refactors outside the PR’s scope.

## Security & Configuration Tips
- Do not hard‑code secrets; rely on env vars (`TASKS_HOME`, `CRUSH_*`).
- Ensure `tmux`, `git`, and chosen agent CLIs (`codex`, `crush`, `claude`) are installed and on PATH.
- Verify repo paths and base branches before running; avoid destructive git commands.
