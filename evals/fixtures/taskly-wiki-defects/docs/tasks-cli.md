---
type: ui
area: tasks
pair: "[[tasks]]"
verified: 2026-07-07
aliases: [add command, list command, done command]
---

# Tasks — command surface

Three commands over the [[tasks]] engine, registered in `src/cli.ts`:

- `add <title>` (`src/commands/add.ts`) — generates the 8-char id, appends, persists.
- `list [--all]` (`src/commands/list.ts`) — open tasks by default; `--all` includes done.
- `done <id>` (`src/commands/done.ts`) — marks done; unknown id sets `process.exitCode = 1`.

See also: [[architecture]] for the registration pattern.
