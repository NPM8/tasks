#!/usr/bin/env bash
set -euo pipefail

# Initialize a project when run inside ~/projects/<namespace>/<project>
# - Creates minimal project.json in the repo (if absent)
# - Creates AGENT.md in the repo (if absent)
# - Creates DESCRIPTION.md under ~/tasks/projects/<ns>/<project>/ (vault)

PROJECTS_ROOT=${CRUSH_PROJECTS_ROOT:-${PROJECTS_ROOT:-"$HOME/projects"}}
TASKS_HOME=${TASKS_HOME:-"$HOME/tasks"}

usage() {
  cat <<EOF
Usage: $(basename "$0") [--namespace <ns>] [--project <name>]

Run this script from inside a repo under \"$PROJECTS_ROOT/<ns>/<project>\".
If the path is not standard, provide --namespace and --project.
Environment: TASKS_HOME (default: $HOME/tasks), PROJECTS_ROOT/CRUSH_PROJECTS_ROOT (default: $HOME/projects)
EOF
}

NS=""
PRJ=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --namespace)
      NS=${2:-}; shift 2;;
    --namespace=*)
      NS=${1#*=}; shift 1;;
    --project)
      PRJ=${2:-}; shift 2;;
    --project=*)
      PRJ=${1#*=}; shift 1;;
    -h|--help)
      usage; exit 0;;
    *)
      echo "Unknown argument: $1" >&2; usage; exit 1;;
  esac
done

# Resolve absolute paths without relying on readlink -f
pwd_abs() { (cd "$1" 2>/dev/null && pwd -P) || return 1; }

ROOT_ABS=$(pwd_abs "$PROJECTS_ROOT")
CWD_ABS=$(pwd_abs ".")

if [[ -z "$NS" || -z "$PRJ" ]]; then
  if [[ "$CWD_ABS" == "$ROOT_ABS"* ]]; then
    REL=${CWD_ABS#"$ROOT_ABS"/}
    # Expect REL to be ns/project[/...]; we take last two path segments
    IFS='/' read -r -a PARTS <<< "$REL"
    if (( ${#PARTS[@]} >= 2 )); then
      NS=${PARTS[${#PARTS[@]}-2]}
      PRJ=${PARTS[${#PARTS[@]}-1]}
    fi
  fi
fi

if [[ -z "$NS" || -z "$PRJ" ]]; then
  echo "Could not infer namespace/project. Provide --namespace and --project." >&2
  usage
  exit 1
fi

echo "Initializing project: namespace=$NS project=$PRJ"

# Create minimal project.json if missing
PJ_PATH="$CWD_ABS/project.json"
if [[ ! -f "$PJ_PATH" ]]; then
  cat > "$PJ_PATH" <<JSON
{
  "repo_path": "$CWD_ABS",
  "default_branch": "main",
  "extra_commands": {},
  "prompts": {},
  "prompt_integration": { "mode": "stdin", "arg_flag": "--prompt" },
  "agents": {
    "codex":  { "mode": "stdin", "arg_flag": null },
    "crush":  { "mode": "stdin", "arg_flag": "--prompt" },
    "claude": { "mode": "arg",   "arg_flag": "--input-file" }
  }
}
JSON
  echo "Created $PJ_PATH"
else
  echo "Found existing $PJ_PATH (skipping)"
fi

# Create AGENT.md in repo with basic guidance
AGENT_MD="$CWD_ABS/AGENT.md"
if [[ ! -f "$AGENT_MD" ]]; then
  cat > "$AGENT_MD" <<'MD'
# Agent Guide

- Make small, focused commits after each meaningful change. Prefix messages with the task ID when available (e.g., "TASK-123: fix selection order").
- Follow best practices: clear naming, small functions, tests when appropriate, and minimal diffs.
- Run `make lint` and `make test` (or project equivalents) before finishing a task.
- Keep changes scoped to the task; update documentation when behavior changes.
MD
  echo "Created $AGENT_MD"
else
  echo "Found existing $AGENT_MD (skipping)"
fi

# Create DESCRIPTION.md under the tasks vault
VAULT_DIR="$TASKS_HOME/projects/$NS/$PRJ"
DESC_MD="$VAULT_DIR/DESCRIPTION.md"
mkdir -p "$VAULT_DIR"
if [[ ! -f "$DESC_MD" ]]; then
  DATE_ISO=$(date +%F)
  cat > "$DESC_MD" <<MD
# $NS / $PRJ — Project Description

- Namespace: $NS
- Project: $PRJ
- Repo Path: $CWD_ABS
- Initialized: $DATE_ISO

Purpose
- Provide a brief description of the project, its goals, and primary components.

Notes
- Tasks live in \\`$TASKS_HOME/projects/$NS/$PRJ/tasks\\`.
- Global prompts are available under \\`$TASKS_HOME/prompts\\` (default: \\`builder\\`).
MD
  echo "Created $DESC_MD"
else
  echo "Found existing $DESC_MD (skipping)"
fi

echo "Initialization complete."

