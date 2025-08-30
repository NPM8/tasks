import pytest
from agent_orch.agents import build_command


def test_build_command_stdin():
    cmd = build_command("codex", None, "stdin", "/p.md", None)
    assert cmd[0] == "codex"


def test_build_command_arg_mode():
    cmd = build_command("claude", None, "arg", "/p.md", "--input-file")
    assert cmd[:3] == ["claude", "--input-file", "/p.md"]


def test_build_command_arg_mode_requires_flag():
    with pytest.raises(Exception):
        build_command("claude", None, "arg", "/p.md", None)

