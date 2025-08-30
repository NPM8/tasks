from agent_orch.discovery import TaskItem
from agent_orch.selection import pick_next, sort_tasks


def task(meta):
    return TaskItem(path=f"/p/{meta['id']}.md", meta=meta, body="")


def test_selection_filters_and_sort():
    t1 = task({"id": "a", "status": "todo", "assigned_to": "agent", "priority": 2, "created": "2025-01-01"})
    t2 = task({"id": "b", "status": "todo", "assigned_to": "agent", "priority": 1, "created": "2025-01-02"})
    t3 = task({"id": "c", "status": "doing", "assigned_to": "agent", "priority": 1, "created": "2025-01-01"})
    ordered = sort_tasks([t1, t2])
    assert ordered[0].meta["id"] == "b"
    assert pick_next([t1, t2]).meta["id"] == "b"

