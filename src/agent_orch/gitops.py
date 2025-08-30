from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass(frozen=True)
class GitPlan:
    repo_path: str
    worktree_path: str
    branch: str
    steps: List[str]


def plan(repo_path: str, base_branch: str, task_id: str) -> GitPlan:
    repo = Path(repo_path).expanduser().resolve()
    worktree = repo.joinpath(".worktrees", task_id)
    branch = f"task/{task_id}"
    steps = [
        "git fetch --all",
        f"git show-ref --verify --quiet refs/heads/{branch} || git branch {branch} origin/{base_branch} || git branch {branch} {base_branch}",
        f"test -d '{worktree}' || git worktree add '{worktree}' '{branch}'",
    ]
    return GitPlan(repo_path=str(repo), worktree_path=str(worktree), branch=branch, steps=steps)

