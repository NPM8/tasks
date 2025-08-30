from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .discovery import TaskItem


@dataclass(frozen=True)
class Action:
    kind: str
    payload: Dict


@dataclass(frozen=True)
class State:
    busy_task_ids: List[str]
    free_workers: List[int]


def plan_iteration(state: State, tasks: List[TaskItem]) -> List[Action]:
    actions: List[Action] = []
    if not state.free_workers:
        return actions
    # find first task not already running
    for t in tasks:
        tid = t.meta.get("id")
        if not tid or tid in state.busy_task_ids:
            continue
        worker = state.free_workers[0]
        actions.append(Action(kind="start_task", payload={"worker": worker, "task_path": t.path}))
        break
    return actions

