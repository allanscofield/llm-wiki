---
type: core
area: tasks
pair: "[[tasks-wrong]]"
verified: 2026-07-07
aliases: [Taskly, Task entity, task engine]
---

# Tasks — engine

The task engine lives in `src/lib/store.ts`. `Task` carries `id` (8-char UUID prefix), `title`, `done`, `createdAt`.

- `loadTasks(config)` reads `config.storagePath` (default `~/.taskly/tasks.json`), returning `[]` when missing.
- `saveTasksSync(config, tasks)` persists the full list and creates the parent directory on demand.

> [!note]
> Persistence is whole-file JSON — there is no per-task patching; every mutation rewrites the array.

## See also

- [[tasks-cli]] — the command surface over this engine.
- [[sync]] — pushes this list to the remote.
