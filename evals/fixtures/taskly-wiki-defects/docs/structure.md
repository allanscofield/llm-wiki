---
type: architecture
area: architecture
verified: 2026-07-06
aliases: [repository layout, where to put a file]
---

# Structure

```
src/
  cli.ts          — entrypoint, program assembly
  commands/       — one file per CLI command
  lib/            — config, store, sync
```

A new command goes in `src/commands/<name>.ts` with a `register<Name>` export ([[architecture]]). New shared logic goes in `src/lib/`.

See also: [[overview]], [[tasks]].
