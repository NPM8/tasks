from __future__ import annotations

import argparse
import os
from typing import Optional
import sys
import subprocess
from pathlib import Path

from .config import Filters, Settings
from .logging_utils import setup_logger
from .orchestrator import Orchestrator


def _common_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser("agent-orch")
    p.add_argument("--once", action="store_true", help="Run one iteration and exit")
    p.add_argument("--workers", type=int, default=int(os.getenv("CRUSH_WORKERS", "3")))
    p.add_argument("--session-name", default=os.getenv("CRUSH_SESSION", "crush_orchestrator"))
    p.add_argument("--vault-root", default=os.getenv("CRUSH_VAULT_ROOT", os.getenv("TASKS_HOME", os.path.expanduser("~/tasks"))))
    p.add_argument("--projects-root", default=os.getenv("CRUSH_PROJECTS_ROOT", os.path.expanduser("~/projects")))
    p.add_argument("--poll-seconds", type=int, default=int(os.getenv("CRUSH_POLL_SEC", "10")))
    p.add_argument("--log-level", default=os.getenv("CRUSH_LOG_LEVEL", "INFO"))
    p.add_argument("--namespace")
    p.add_argument("--project")
    return p


def build_settings(args: argparse.Namespace) -> Settings:
    return Settings.from_env(
        vault_root=args.vault_root,
        projects_root=args.projects_root,
        session_name=args.session_name,
        workers=args.workers,
        poll_seconds=args.poll_seconds,
        log_level=args.log_level,
    )


def main() -> None:
    args = _common_parser().parse_args()
    settings = build_settings(args)
    orch = Orchestrator(settings)
    setup_logger("agent_orch", settings.log_level)
    if args.once:
        orch.run_once(namespace=args.namespace, project=args.project)
    else:
        orch.loop(namespace=args.namespace, project=args.project)


def run_once() -> None:
    p = _common_parser()
    ns = p.parse_args()
    ns.once = True
    settings = build_settings(ns)
    orch = Orchestrator(settings)
    orch.run_once(namespace=ns.namespace, project=ns.project)


def print_cd() -> None:
    tasks_home = os.path.expanduser(os.getenv("TASKS_HOME", "~/tasks"))
    fn = "agent_tasks() { cd \"${TASKS_HOME:-$HOME/tasks}\"; }\nalias tasks=agent_tasks\n"
    print(fn, end="")


def tmux_open() -> None:
    settings = Settings.from_env()
    orch = Orchestrator(settings)
    orch.tmux_open()


def init_project() -> None:
    # Wrapper around the repo script at $TASKS_HOME/scripts/init-project.sh
    settings = Settings.from_env()
    script = Path(settings.tasks_home).joinpath("scripts", "init-project.sh")
    if not script.exists():
        print(f"init script not found: {script}", file=sys.stderr)
        sys.exit(1)
    rc = subprocess.call([str(script)] + sys.argv[1:])
    sys.exit(rc)
