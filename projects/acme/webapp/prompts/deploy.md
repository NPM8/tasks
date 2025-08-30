Deploy **{{ task_data.id }}** for `{{ task_data.namespace }}/{{ task_data.project }}`  
Title: {{ task_data.title | default('No title') }}

Steps:
- Build & release
- Run smoke tests: {{ env.EXTRA_CMD_TEST | default('make test') }}
Notes: {{ task_data.body | default('No extra notes') }}

