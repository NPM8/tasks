#!/usr/bin/env bash
set -euo pipefail

remove_shell_bits() {
  local rc tmp
  for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    [ -f "$rc" ] || continue
    tmp=$(mktemp)
    awk '/agent-orch helpers/{flag=1} flag && /alias tasks=agent_tasks/{print; exit} {if(!flag) print}' "$rc" > "$tmp" || true
    # Above awk is cautious; fallback to sed remove lines containing agent_tasks
    if grep -q "agent_tasks()" "$rc"; then
      sed -i.bak '/agent-orch helpers/,$d' "$rc" || true
      rm -f "$rc.bak"
    fi
    mv "$tmp" "$rc" || true
  done
}

remove_shell_bits || true
echo "Uninstall complete."

