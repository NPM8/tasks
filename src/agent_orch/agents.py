from __future__ import annotations

from typing import List, Optional

from .config import ALLOWED_AGENTS


def validate_agent(agent_cmd: str) -> Optional[str]:
    if agent_cmd not in ALLOWED_AGENTS:
        return f"invalid agent_cmd '{agent_cmd}', allowed: {sorted(ALLOWED_AGENTS)}"
    return None


def build_command(
    agent_cmd: str,
    crush_cmd: Optional[str],
    prompt_mode: str,
    prompt_file: str,
    arg_flag: Optional[str],
) -> List[str]:
    err = validate_agent(agent_cmd)
    if err:
        raise ValueError(err)

    mode = (prompt_mode or "stdin").lower()
    if mode not in {"stdin", "arg"}:
        mode = "stdin"

    cmd: List[str] = [agent_cmd]

    if mode == "arg":
        if not arg_flag:
            raise ValueError("prompt_mode=arg requires an arg_flag")
        cmd += [arg_flag, prompt_file]

    # crush_cmd is extra args, mainly for back-compat
    if crush_cmd:
        cmd += crush_cmd.split()

    return cmd

