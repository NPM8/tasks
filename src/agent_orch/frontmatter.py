from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Tuple

import yaml


@dataclass(frozen=True)
class TaskDoc:
    meta: Dict[str, Any]
    body: str


def split_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    try:
        # find closing ---
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, text
    fm_text = "\n".join(lines[1:end])
    body = "\n".join(lines[end + 1 :])
    meta = yaml.safe_load(fm_text) or {}
    return meta, body


def read_task(path: str) -> TaskDoc:
    text = Path(path).read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)
    # title from first H1 or filename fallback
    title = None
    for line in body.splitlines():
        if line.strip().startswith("# "):
            title = line.strip().lstrip("# ").strip()
            break
    if not title:
        title = Path(path).stem
    meta = dict(meta)
    meta.setdefault("title", title)
    return TaskDoc(meta=meta, body=body)


def write_task(path: str, meta: Dict[str, Any], body: str) -> None:
    fm = yaml.safe_dump(meta, sort_keys=False).strip()
    # Avoid backslashes inside f-string expression by computing body text first
    body_text = body if body.endswith("\n") else body + "\n"
    content = f"---\n{fm}\n---\n{body_text}"
    Path(path).write_text(content, encoding="utf-8")
