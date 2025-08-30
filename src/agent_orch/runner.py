from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RunScript:
    path: str
    content: str


def build_run_script(
    script_path: str,
    worktree_path: str,
    logs_path: str,
    task_id: str,
    agent_cmd: str,
    mode: str,
    prompt_file: str,
    cmd_list: list[str],
    env_vars: Dict[str, str],
) -> RunScript:
    log_file = f"{logs_path}/{task_id}.log"
    banner = f"==> Agent: {agent_cmd}  Task: {task_id}  Mode: <{mode}>  Prompt: <{prompt_file}>"
    exports = "\n".join([f"export {k}={v!r}" for k, v in env_vars.items()])
    cmd_joined = " ".join(cmd_list)
    if mode == "stdin":
        run_line = f"cat {prompt_file} | {cmd_joined} 2>&1 | tee -a {log_file}"
    else:
        run_line = f"{cmd_joined} 2>&1 | tee -a {log_file}"
    content = f"""#!/usr/bin/env bash
set -euo pipefail
cd {worktree_path}
mkdir -p $(dirname {log_file})
{exports}
echo {banner!r} | tee -a {log_file}
{run_line}
"""
    return RunScript(path=script_path, content=content)

