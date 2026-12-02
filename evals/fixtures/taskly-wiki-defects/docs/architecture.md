---
type: architecture
area: architecture
verified: 2026-07-06
aliases: [patterns, commander, zod]
---

# Architecture

- **Command registration:** each command exports a `register<Name>(program, config)` from `src/commands/`, wired in `src/cli.ts` ([[tasks-cli]]).
- **Config:** `loadConfig()` in `src/lib/config.ts` parses `~/.taskly/config.json` against `ConfigSchema` (zod), with defaults applied.
- **Storage boundary:** all persistence goes through `src/lib/store.ts` — see [[tasks]].

See also: [[structure]].
