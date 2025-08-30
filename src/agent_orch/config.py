from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


ALLOWED_AGENTS = {"codex", "crush", "claude"}


def expand(p: str) -> str:
    return str(Path(os.path.expandvars(os.path.expanduser(p))).resolve())


@dataclass(frozen=True)
class Settings:
    tasks_home: str
    vault_root: str
    projects_root: str
    session_name: str
    workers: int
    poll_seconds: int
    log_level: str
    base_branch_env_override: Optional[str]

    @staticmethod
    def from_env(
        vault_root: Optional[str] = None,
        projects_root: Optional[str] = None,
        session_name: Optional[str] = None,
        workers: Optional[int] = None,
        poll_seconds: Optional[int] = None,
        log_level: Optional[str] = None,
    ) -> "Settings":
        tasks_home = expand(os.getenv("TASKS_HOME", "~/tasks"))
        return Settings(
            tasks_home=tasks_home,
            vault_root=expand(vault_root or os.getenv("CRUSH_VAULT_ROOT", tasks_home)),
            projects_root=expand(projects_root or os.getenv("CRUSH_PROJECTS_ROOT", "~/projects")),
            session_name=session_name or os.getenv("CRUSH_SESSION", "crush_orchestrator"),
            workers=int(workers or int(os.getenv("CRUSH_WORKERS", "3"))),
            poll_seconds=int(poll_seconds or int(os.getenv("CRUSH_POLL_SEC", "10"))),
            log_level=(log_level or os.getenv("CRUSH_LOG_LEVEL", "INFO")).upper(),
            base_branch_env_override=os.getenv("CRUSH_BASE_BRANCH"),
        )


@dataclass(frozen=True)
class Filters:
    namespace: Optional[str] = None
    project: Optional[str] = None

