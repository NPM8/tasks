from agent_orch.frontmatter import read_task, write_task
from pathlib import Path


def test_frontmatter_roundtrip(tmp_path: Path):
    p = tmp_path / "t.md"
    meta = {"id": "x", "title": "Hello"}
    body = "# Hello\nBody"
    write_task(str(p), meta, body)
    doc = read_task(str(p))
    assert doc.meta["id"] == "x"
    assert "Hello" in doc.meta["title"]
    assert "Body" in doc.body

