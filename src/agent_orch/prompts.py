from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Optional


TOKEN_RE = re.compile(r"\{\{\s*([^}]+?)\s*\}\}")


def _lookup(context: Dict[str, Any], path: str) -> Any:
    cur: Any = context
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def _apply_filters(value: Any, filters: str) -> Any:
    v = value
    for f in filters.split("|"):
        f = f.strip()
        if not f:
            continue
        if f.startswith("default(") and f.endswith(")"):
            # default('text') or default("text")
            arg = f[len("default("):-1].strip()
            if (arg.startswith("'") and arg.endswith("'")) or (arg.startswith('"') and arg.endswith('"')):
                arg = arg[1:-1]
            if v in (None, ""):
                v = arg
        elif f == "upper":
            if isinstance(v, str):
                v = v.upper()
        else:
            # unknown filter: no-op
            v = v
    return v


def render(template_path: str, context: Dict[str, Any]) -> str:
    text = Path(template_path).read_text(encoding="utf-8")

    def repl(m: re.Match[str]) -> str:
        expr = m.group(1)
        # split by pipe for filters
        if "|" in expr:
            base, *filters = expr.split("|")
            base = base.strip()
            value = _lookup(context, base)
            value = _apply_filters(value, "|".join(filters))
        else:
            value = _lookup(context, expr.strip())
        if value is None:
            return m.group(0)
        return str(value)

    return TOKEN_RE.sub(repl, text)

