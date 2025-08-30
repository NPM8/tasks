from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from .discovery import TaskItem


def _date_or_max(s: Optional[str]) -> str:
    return s or "9999-12-31"


def sort_tasks(tasks: List[TaskItem]) -> List[TaskItem]:
    def key(t: TaskItem):
        m = t.meta
        return (
            int(m.get("priority", 999)),
            _date_or_max(m.get("due")),
            m.get("created", "9999-12-31"),
            t.path,
        )

    return sorted(tasks, key=key)


def pick_next(tasks: List[TaskItem]) -> Optional[TaskItem]:
    if not tasks:
        return None
    return sort_tasks(tasks)[0]

