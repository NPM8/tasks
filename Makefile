.PHONY: install uninstall run once open init format lint

TASKS_HOME ?= $(HOME)/tasks

install:
	python3 -m pip install -e .
	bash scripts/install.sh
	mkdir -p "$(TASKS_HOME)/logs/tasks"

uninstall:
	python3 -m pip uninstall -y agent-orch || true
	bash scripts/uninstall.sh

run:
	agent-orch

once:
	agent-orch-once

open:
	agent-orch-open

init:
	./scripts/init-project.sh

format:
	ruff check --fix || true

lint:
	ruff check || true
