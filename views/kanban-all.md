```dataviewjs
// Select all notes under the "projects" folder
const pages = dv.pages('"projects"').where(p => String(p.file.folder).includes("/tasks/") );
const lanes = ["backlog","todo","doing","review","done"]; 
const byStatus = Object.fromEntries(lanes.map(l => [l, []]));
for (const p of pages) {
  const st = (p.status || "backlog").toString();
  (byStatus[st] || byStatus["backlog"]).push(p);
}

dv.table(["Status", "Tasks"], lanes.map(l => [l, dv.markdownTable(["Task", "agent_cmd"], (byStatus[l]||[]).map(p => [p.file.link, p.agent_cmd || "-"] ))]));
```
