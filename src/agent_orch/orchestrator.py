from __future__ import annotations

import os
import shlex
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .agents import build_command, validate_agent
from .config import Settings
from .discovery import TaskItem, filter_runnable, find_tasks
from .filesys import ensure_dir, write_text
from .frontmatter import read_task, write_task
from .gitops import plan as git_plan
from .logging_utils import kv, setup_logger
from .project_cfg import load_project_config
from .prompts import render
from .runner import build_run_script
from .scheduler import State, plan_iteration
from .tmux import attach as tmux_attach
from .tmux import ensure_session as tmux_ensure_session
from .tmux import ensure_windows as tmux_ensure_windows
from .tmux import rename_worker as tmux_rename_worker
from .tmux import reset_worker as tmux_reset_worker
from .tmux import send_to_worker as tmux_send_to_worker


@dataclass
class Orchestrator:
    settings: Settings
    logger_name: str = "agent_orch"

    def _run_shell(self, cmd: str, cwd: Optional[str] = None) -> int:
        self.logger.debug(kv("run", cmd=cmd, cwd=cwd or "."))
        return subprocess.call(cmd, shell=True, cwd=cwd)

    @property
    def logger(self):
        return setup_logger(self.logger_name, self.settings.log_level)

    def ensure_tmux(self) -> None:
        for cmd in tmux_ensure_session(self.settings.session_name):
            self._run_shell(cmd)
        for cmd in tmux_ensure_windows(self.settings.session_name, self.settings.workers):
            self._run_shell(cmd)
        # orchestration window tail of orchestrator.log
        orch_log = str(Path(self.settings.tasks_home).joinpath("logs", "orchestrator.log"))
        self._run_shell(
            f"tmux send-keys -t {self.settings.session_name}:orchestrator 'tail -F {orch_log}' C-m"
        )

    def discover(self, namespace: Optional[str] = None, project: Optional[str] = None) -> List[TaskItem]:
        return find_tasks(self.settings.vault_root, namespace=namespace, project=project)

    def _resolve_repo_path(self, task_meta: Dict) -> str:
        repo_override = task_meta.get("repo_path")
        if repo_override:
            return str(Path(os.path.expanduser(repo_override)).resolve())
        ns = task_meta.get("namespace")
        prj = task_meta.get("project")
        return str(Path(self.settings.projects_root).joinpath(ns, prj).resolve())

    def _resolve_base_branch(self, project_data: Dict) -> str:
        return (
            project_data.get("default_branch")
            or self.settings.base_branch_env_override
            or "main"
        )

    def _resolve_prompt(self, repo: str, task_meta: Dict, task_body: str, worktree_path: str, env_map: Dict[str, str]) -> Dict[str, str]:
        project = load_project_config(repo)
        # validate agents
        err = project.validate()
        if err:
            raise ValueError(err)
        prompts = project.data.get("prompts", {})
        # resolve file with fallbacks to global prompts under tasks_home
        prompt_file = task_meta.get("prompt_file")
        name = task_meta.get("prompt_name")
        # default prompt name when none provided
        if not prompt_file and not name:
            name = "builder"

        candidates = []
        # If explicit file provided, support absolute, ~, or repo-relative
        if prompt_file:
            pf = prompt_file
            if pf.startswith("~"):
                pf = str(Path(pf).expanduser())
            p = Path(pf)
            if p.is_absolute():
                candidates.append(p)
            else:
                candidates.append(Path(repo).joinpath(p))
        # If named prompt, try project mapping and then global defaults
        if name and not prompt_file:
            rel = prompts.get(name)
            if rel:
                candidates.append(Path(repo).joinpath(rel))
            # global prompts: tasks_home/prompts/<name>.md, prompts/common/<name>.md, prompts/<agent>/<name>.md
            th = Path(self.settings.tasks_home)
            agent_cmd = (task_meta.get("agent_cmd") or "").strip()
            candidates.extend(
                [
                    th.joinpath("prompts", f"{name}.md"),
                    th.joinpath("prompts", "common", f"{name}.md"),
                    th.joinpath("prompts", agent_cmd, f"{name}.md") if agent_cmd else None,
                ]
            )

        # Pick first existing candidate
        prompt_path_obj: Optional[Path] = None
        for c in [c for c in candidates if c is not None]:
            if c.expanduser().exists():
                prompt_path_obj = c.expanduser().resolve()
                break
        if not prompt_path_obj:
            raise FileNotFoundError("prompt file cannot be resolved")
        prompt_abs = str(prompt_path_obj)

        # render with context
        task_data = dict(task_meta)
        task_data.update(
            {
                "body": task_body,
                "repo_path": str(Path(repo).resolve()),
                "worktree_path": worktree_path,
                "branch": f"task/{task_meta.get('id')}",
            }
        )
        context = {"task_data": task_data, "env": env_map}
        rendered = render(prompt_abs, context)
        out_path = str(Path(worktree_path).joinpath(".prompts", f"{task_meta.get('id')}.md").resolve())
        write_text(out_path, rendered)
        return {"prompt_path": out_path}

    def _env_from_project(self, project_data: Dict) -> Dict[str, str]:
        env_map: Dict[str, str] = {}
        extras = project_data.get("extra_commands", {}) or {}
        for k, v in extras.items():
            env_map[f"EXTRA_CMD_{k.upper()}"] = v
        return env_map

    def _start_task_on_worker(self, worker_idx: int, task_path: str) -> None:
        doc = read_task(task_path)
        meta = dict(doc.meta)
        tid = meta.get("id")
        agent_cmd = (meta.get("agent_cmd") or "").strip()
        val_err = validate_agent(agent_cmd)
        if val_err:
            self.logger.error(kv("skip task: invalid agent", task_id=tid, error=val_err))
            return
        repo = self._resolve_repo_path(meta)
        project_cfg = load_project_config(repo)
        proj_err = project_cfg.validate()
        if proj_err:
            self.logger.error(kv("skip task: invalid project.json", task_id=tid, error=proj_err))
            return

        base_branch = self._resolve_base_branch(project_cfg.data)
        gp = git_plan(repo, base_branch, tid)

        # git preparatory steps
        for step in gp.steps:
            rc = self._run_shell(step, cwd=gp.repo_path)
            if rc != 0:
                self.logger.error(kv("git step failed", step=step, rc=rc))
                return

        # crush init if needed
        if agent_cmd == "crush":
            crush_md = Path(gp.worktree_path).joinpath("CRUSH.md")
            if not crush_md.exists():
                self._run_shell("crush init || true", cwd=gp.worktree_path)

        # resolve prompt delivery mode + args
        integration = project_cfg.data.get("prompt_integration", {})
        agents_cfg = project_cfg.data.get("agents", {})
        agent_cfg = agents_cfg.get(agent_cmd, {})
        prompt_mode = (meta.get("prompt_mode") or agent_cfg.get("mode") or integration.get("mode") or "stdin").lower()
        arg_flag = meta.get("prompt_arg_flag") or agent_cfg.get("arg_flag") or integration.get("arg_flag")

        # prompt render
        env_map = self._env_from_project(project_cfg.data)
        env_map["AGENT_CMD"] = agent_cmd
        rendered = self._resolve_prompt(repo, meta, doc.body, gp.worktree_path, env_map)
        prompt_path = rendered["prompt_path"]

        # logs path
        logs_dir = ensure_dir(str(Path(self.settings.tasks_home).joinpath("logs", "tasks")))

        # build command
        try:
            cmd_list = build_command(agent_cmd, meta.get("crush_cmd"), prompt_mode, prompt_path, arg_flag)
        except Exception as e:
            self.logger.error(kv("skip task: cannot build command", task_id=tid, error=str(e)))
            return

        # build run script
        script_path = str(Path(gp.worktree_path).joinpath(f"run_{tid}.sh"))
        rs = build_run_script(
            script_path=script_path,
            worktree_path=gp.worktree_path,
            logs_path=logs_dir,
            task_id=tid,
            agent_cmd=agent_cmd,
            mode=prompt_mode,
            prompt_file=prompt_path,
            cmd_list=cmd_list,
            env_vars=env_map,
        )
        write_text(rs.path, rs.content)
        self._run_shell(f"chmod +x {shlex.quote(rs.path)}")

        # tmux: rename and run
        self._run_shell(tmux_rename_worker(self.settings.session_name, worker_idx, tid))
        self._run_shell(tmux_send_to_worker(self.settings.session_name, worker_idx, f"bash {rs.path}"))

    def run_once(self, namespace: Optional[str] = None, project: Optional[str] = None) -> None:
        ensure_dir(str(Path(self.settings.tasks_home).joinpath("logs", "tasks")))
        self.ensure_tmux()
        tasks = filter_runnable(self.discover(namespace=namespace, project=project))
        busy: List[str] = []  # In a full impl, inspect tmux panes to detect running tasks
        free = [i for i in range(1, self.settings.workers + 1)]
        state = State(busy_task_ids=busy, free_workers=free)
        actions = plan_iteration(state, tasks)
        for a in actions:
            if a.kind == "start_task":
                self._start_task_on_worker(a.payload["worker"], a.payload["task_path"])

    def loop(self, namespace: Optional[str] = None, project: Optional[str] = None) -> None:
        self.logger.info(kv("orchestrator start", session=self.settings.session_name, workers=self.settings.workers))
        try:
            while True:
                self.run_once(namespace=namespace, project=project)
                time.sleep(self.settings.poll_seconds)
        except KeyboardInterrupt:
            self.logger.info("orchestrator stopped")

    def tmux_open(self) -> int:
        return self._run_shell(tmux_attach(self.settings.session_name))
