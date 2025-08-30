Smoke Tests for {{ task_data.namespace }}/{{ task_data.project }} — {{ task_data.id }}

Run: {{ env.EXTRA_CMD_TEST | default('make test') }}

Checklist:
- Health endpoints
- Basic flows

