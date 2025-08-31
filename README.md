Agent-Orch — Markdown-driven Task Orchestrator

Summary
- Markdown tasks with YAML frontmatter drive automated runs in tmux.
- Agents: codex, crush, claude. Strict validation and safe defaults.
- Per-project config, safe prompt templating, and git worktrees per task.
- Clear tmux visibility and per-task logs for reproducibility.

Requirements
- Python 3.9+
- tmux installed and on PATH
- One or more agent CLIs installed and on PATH:
  - codex, crush, or claude (only these are accepted)
- Git with worktree support

Install
- cd ~/tasks
- make install
  - Installs the package in editable mode, adds shell helpers, creates log dirs
- Optional: eval "$(agent-orch-cd)" to get a temporary `tasks` alias for this shell

Nix Flake Install
- Build and run (no install): `nix run . -- --help`
- User-wide install: `nix profile install .` (adds `agent-orch` to your PATH)
- NixOS system package (example): add to your configuration.nix
  - `environment.systemPackages = [ (builtins.getFlake ".").packages.${pkgs.system}.default ];`
  - Then `sudo nixos-rebuild switch`
Notes
- Requires flakes enabled and network access to fetch `nixpkgs`.
- The flake packages the Python app via hatchling with PyYAML; CLI entrypoints are provided by `pyproject.toml`.

CLI Commands
- `agent-orch`: Start the orchestrator loop
  - Flags: `--once`, `--workers N`, `--session-name`, `--vault-root`, `--projects-root`, `--poll-seconds`, `--log-level`, `--namespace`, `--project`
- `agent-orch-once`: Run exactly one scheduling iteration and exit
- `agent-orch-open`: Attach to the tmux session configured by `--session-name`
- `agent-orch-cd`: Print a small shell function+alias to `cd` into `TASKS_HOME`
- `agent-orch-init`: Initialize project metadata for the current repo (see below)

Project Init
- From inside a repo under `~/projects/<namespace>/<project>`, run one of:
  - `agent-orch-init`
  - `~/tasks/scripts/init-project.sh`
- What it does:
  - Creates `project.json` (if missing) in the repo with sensible defaults
  - Creates `AGENT.md` in the repo with agent best-practice guidance
  - Creates `DESCRIPTION.md` in `~/tasks/projects/<ns>/<project>/`

Environment Variables
- `TASKS_HOME`: Default `~/tasks` (also used for `--vault-root` default)
- `CRUSH_VAULT_ROOT`: Overrides vault root (defaults to `TASKS_HOME`)
- `CRUSH_PROJECTS_ROOT`: Default `~/projects`
- `CRUSH_SESSION`: Default `crush_orchestrator`
- `CRUSH_WORKERS`: Default `3`
- `CRUSH_POLL_SEC`: Default `10`
- `CRUSH_LOG_LEVEL`: Default `INFO`
- `CRUSH_BASE_BRANCH`: Optional override for base branch resolution

Folder Layout (key paths)
- Tasks vault: `~/tasks/projects/<namespace>/<project>/tasks/*.md`
- Project config: `~/projects/<namespace>/<project>/project.json`
- Prompts: relative to repo root (e.g., `prompts/*.md`)
- Logs: `~/tasks/logs/tasks/<task_id>.log` (per task) and `~/tasks/logs/orchestrator.log` (tmux tail)

Task Files (Markdown with YAML frontmatter)
- Minimum required fields:
  - `id`: unique task identifier (used for branch/worktree/log names)
  - `namespace`: project namespace (e.g., `acme`)
  - `project`: project name (e.g., `webapp`)
  - `status`: must be `todo` to be considered
  - `assigned_to`: must be `agent` to be considered
  - `agent_cmd`: one of `codex`, `crush`, `claude`
- Optional fields commonly used:
  - `priority` (int; lower first), `due` (YYYY-MM-DD), `created` (YYYY-MM-DD)
  - `depends_on`: list; if objects are provided, only tasks with all deps status=`done` are considered
  - `blockers`: list; any value present excludes the task
  - `prompt_name`: key into `project.json.prompts`
  - `prompt_file`: explicit path relative to repo (overrides `prompt_name`)
  - `prompt_mode`: `stdin` or `arg` (defaults from project/agent integration)
  - `prompt_arg_flag`: flag name if `prompt_mode=arg` (e.g., `--input-file`)
  - `crush_cmd`: extra arguments appended to the agent invocation (historical compatibility)

Task Selection Rules
- Filters: `status=todo`, `assigned_to=agent`, `blockers=[]`, all `depends_on` done
- Sorting: `priority ASC`, `due ASC`, `created ASC`, then path
- Scheduler picks the first not-busy task and starts it on the first free worker

Tmux Layout
- One `orchestrator` window plus N worker windows: `worker1`, `worker2`, ...
- Workers rename to `workerX:<task_id>` during a run and stream logs via `tee`.
- `agent-orch-open` attaches to the session for live visibility.

Logging
- Per-task logs at `logs/tasks/<id>.log` with a banner line:
  - `==> Agent: <agent>  Task: <id>  Mode: <mode>  Prompt: <path>`
- The orchestrator window tails `logs/orchestrator.log`.

Git Integration
- Repository path resolution order:
  1) `task.repo_path` (if provided)
  2) `project.json.repo_path` (if used in your workflow)
  3) `~/projects/<namespace>/<project>`
- Base branch: `project.json.default_branch` > `CRUSH_BASE_BRANCH` > `main`
- For each task:
  - Create branch `task/<id>` from base if missing
  - Add a worktree at `<repo>/.worktrees/<id>`
  - If agent is `crush` and `<worktree>/CRUSH.md` is missing, run `crush init`

Per-Project `project.json`
- Example: `projects/acme/webapp/project.json`
  - `repo_path`: path to the repo (`~/projects/acme/webapp`)
  - `default_branch`: e.g., `main`
  - `extra_commands`: exported to env as `EXTRA_CMD_<NAME>`
  - `prompts`: mapping of names to prompt file paths
  - `prompt_integration`: `{ mode: stdin|arg, arg_flag: string|null }`
  - `agents`: per-agent overrides of `mode` and `arg_flag` (keys must be in {codex, crush, claude})

Prompt Templating
- Safe `{{ }}` templating with a small feature set:
  - Dot lookup of context fields: `{{ task_data.title }}`
  - Filters: `default('text')`, `upper`
- Rendering context includes:
  - `task_data`: task frontmatter + derived fields (`body`, `repo_path`, `worktree_path`, `branch`)
  - `env`: map of exported env vars (e.g., from `extra_commands`)
- Render output is written to `<worktree>/.prompts/<id>.md` and passed to the agent via stdin or as an arg.
- Global prompts: you can set `prompt_name` without editing project.json; the orchestrator will search
  `~/tasks/prompts/<name>.md`, `~/tasks/prompts/common/<name>.md`, and `~/tasks/prompts/<agent_cmd>/<name>.md`.
  A ready-to-use builder prompt exists at `~/tasks/prompts/common/builder.md`.
  If neither `prompt_file` nor `prompt_name` is specified, the orchestrator defaults to `builder` automatically.

Agents and Commands
- Allowed agents: `codex`, `crush`, `claude`
- Delivery modes:
  - `stdin`: `cat prompt.md | <agent> [args]`
  - `arg`: `<agent> <arg_flag> prompt.md [args]` (requires `arg_flag`)
- `crush_cmd` (from frontmatter) is appended to the command if present.

Shell Helpers
- `make install` appends helpers to your `~/.bashrc`/`~/.zshrc` if present:
  - `agent_tasks()` function and `tasks` alias to `cd` into `TASKS_HOME`
- You can also run: `eval "$(agent-orch-cd)"` to load them in the current shell.

Obsidian Views
- `views/tables.md`: Dataview table of non-done tasks across the vault
- `views/kanban-all.md`: Simple DataviewJS Kanban-like overview by status
- `Snippets/dv-kanban.css`: Minimal dark styling for Kanban blocks

Sample Project
- Location: `projects/acme/webapp`
- Files:
  - `project.json`: project settings (repo path, prompts, integration)
  - `prompts/`: example prompt templates: `deploy.md`, `refactor.md`, `smoke-tests.md`
  - `tasks/`: example tasks `2025-08-26-sample.md` (claude, refactor), `2025-08-26-bump-deps.md` (crush, deploy)

Typical Workflow
1) Write a new task in `projects/<ns>/<project>/tasks/*.md` with required frontmatter
2) Ensure the project repo exists under `~/projects/<ns>/<project>` and has a valid `project.json`
3) `make install && agent-orch` (or `agent-orch-once` for a single iteration)
4) `agent-orch-open` to watch workers run. Logs go to `logs/tasks/<id>.log`.

Development
- Code organization:
  - Pure modules: `src/agent_orch/*` (no side effects)
  - Side effects only in `src/agent_orch/orchestrator.py`
- Packaging: `pyproject.toml` (PEP 621, hatchling) with console scripts
- Makefile helpers: `make run`, `make once`, `make open`, `make format`, `make lint`
- Tests: run with `pytest` (selection, agents, frontmatter, prompts)

Troubleshooting
- tmux not found: install tmux and ensure it’s on PATH
- Agent command not found: ensure `codex`, `crush`, or `claude` CLI is installed
- Task not picked up:
  - Check frontmatter: `status=todo`, `assigned_to=agent`, `agent_cmd` in {codex, crush, claude}
  - Ensure no blockers and all depends_on satisfied
  - Verify namespace/project filters if passed via CLI
- Prompt resolution failed:
  - Provide `prompt_file` or a valid `prompt_name` that exists in `project.json.prompts`
  - For `prompt_mode=arg`, ensure `prompt_arg_flag` is set or provided by project/agent integration
- Git worktree step failed:
  - Verify repo path and base branch exist and you have permissions

Limitations / Roadmap
- Orchestrator logger should also write to `logs/orchestrator.log` (currently stdout)
- Robust error isolation: missing prompt or build errors should log and skip without stopping others
- Treat `prompt_mode=auto` explicitly instead of falling back implicitly
- Avoid duplicate starts by tracking busy tasks (e.g., via tmux panes or pidfiles)
- Reset worker window names after completion
- Optional periodic/final commits and status transitions back to the task file
- Better depends_on support when dependencies are only IDs

License
- Proprietary; for internal use.
