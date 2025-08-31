```dataview
TABLE WITHOUT ID file.link AS Task, namespace, project, status, priority, due, agent_cmd
FROM "projects"
WHERE contains(file.folder, "tasks") AND status != "done"
SORT priority ASC, due ASC, file.name ASC
```

