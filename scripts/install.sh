#!/usr/bin/env bash
set -euo pipefail

add_shell_bits() {
  local rc
  for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    [ -f "$rc" ] || continue
    if ! grep -q "agent_tasks()" "$rc" 2>/dev/null; then
      {
        echo ""
        echo "# agent-orch helpers"
        echo "agent_tasks() { cd \"\${TASKS_HOME:-$HOME/tasks}\"; }"
        echo "alias tasks=agent_tasks"
      } >> "$rc"
      echo "Installed shell helpers into $rc"
    fi
  done
}

add_shell_bits || true

echo "Install complete. Use 'tasks' to cd into \"$HOME/tasks\" or eval \"$(agent-orch-cd)\"."

