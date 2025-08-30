from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

from .config import ALLOWED_AGENTS


@dataclass(frozen=True)
class ProjectConfig:
    data: Dict[str, Any]

    def validate(self) -> Optional[str]:
        agents = self.data.get("agents", {})
        for k in agents.keys():
            if k not in ALLOWED_AGENTS:
                return f"invalid agent '{k}' in project.json (allowed: {sorted(ALLOWED_AGENTS)})"
        return None


def load_project_config(repo_path: str) -> ProjectConfig:
    pj = Path(repo_path).expanduser().resolve().joinpath("project.json")
    data: Dict[str, Any] = {}
    if pj.exists():
        data = json.loads(pj.read_text(encoding="utf-8"))
    return ProjectConfig(data=data)

