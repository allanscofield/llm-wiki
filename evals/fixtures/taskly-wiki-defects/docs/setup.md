---
type: process
area: overview
verified: 2026-07-05
aliases: [getting started, install]
---

# Setup

1. `npm install`
2. `npm run build` (tsc → `dist/`)
3. `node dist/cli.js add "hello"`

Config lives at `~/.taskly/config.json`, validated by `ConfigSchema` in `src/lib/config.ts` ([[architecture]]). Tests: `npm test` (vitest).

See also: [[overview]].
