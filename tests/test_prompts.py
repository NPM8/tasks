from pathlib import Path
from agent_orch.prompts import render


def test_prompt_filters_default_and_upper(tmp_path: Path):
    tpl = tmp_path / "t.md"
    tpl.write_text("Hello {{ task_data.title | default('x') | upper }}", encoding="utf-8")
    ctx = {"task_data": {"title": None}}
    out = render(str(tpl), ctx)
    assert "HELLO X".lower() == out.lower()

