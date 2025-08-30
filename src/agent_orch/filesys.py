from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List


def ensure_dir(path: str) -> str:
    Path(path).mkdir(parents=True, exist_ok=True)
    return path


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_text(path: str, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def list_markdown(dir_path: str) -> List[str]:
    base = Path(dir_path)
    if not base.exists():
        return []
    return [str(p) for p in base.glob("**/*.md")]

