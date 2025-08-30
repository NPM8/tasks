from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .filesys import list_markdown
from .frontmatter import read_task


@dataclass(frozen=True)
class TaskItem:
    path: str
    meta: Dict[str, Any]
    body: str


def find_tasks(vault_root: str, namespace: Optional[str] = None, project: Optional[str] = None) -> List[TaskItem]:
    base = Path(vault_root).joinpath("projects")
    if namespace and project:
        search = base.joinpath(namespace, project, "tasks")
        files = list_markdown(str(search))
    else:
        files = [p for p in list_markdown(str(base)) if "/tasks/" in p]
    tasks: List[TaskItem] = []
    for path in files:
        doc = read_task(path)
        meta = dict(doc.meta)
        if namespace and meta.get("namespace") != namespace:
            continue
        if project and meta.get("project") != project:
            continue
        tasks.append(TaskItem(path=path, meta=meta, body=doc.body))
    return tasks


def filter_runnable(tasks: List[TaskItem]) -> List[TaskItem]:
    runnable: List[TaskItem] = []
    for t in tasks:
        m = t.meta
        if m.get("status") != "todo":
            continue
        if m.get("assigned_to") != "agent":
            continue
        blockers = m.get("blockers") or []
        if blockers:
            continue
        deps = m.get("depends_on") or []
        if any(d.get("status") != "done" if isinstance(d, dict) else False for d in deps):
            continue
        runnable.append(t)
    return runnable

