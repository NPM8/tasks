from __future__ import annotations

from typing import List


def ensure_session(session: str) -> List[str]:
    return [
        f"tmux has-session -t {session} || tmux new-session -d -s {session} -n orchestrator",
        f"tmux set-option -t {session} remain-on-exit on",
    ]


def ensure_windows(session: str, workers: int) -> List[str]:
    cmds: List[str] = []
    # orchestrator window exists from ensure_session
    for i in range(1, workers + 1):
        cmds.append(f"tmux list-windows -t {session} | grep -q 'worker{i}' || tmux new-window -t {session} -n worker{i}")
    return cmds


def attach(session: str) -> str:
    return f"tmux attach -t {session}"


def rename_worker(session: str, worker_idx: int, title: str) -> str:
    return f"tmux rename-window -t {session}:worker{worker_idx} 'worker{worker_idx}:{title}'"


def reset_worker(session: str, worker_idx: int) -> str:
    return f"tmux rename-window -t {session}:worker{worker_idx} 'worker{worker_idx}'"


def send_to_worker(session: str, worker_idx: int, command: str) -> str:
    return f"tmux send-keys -t {session}:worker{worker_idx} {command!r} C-m"

