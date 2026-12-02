---
type: core
area: sync
verified: 2026-07-12
aliases: [remote sync, pushToRemote]
tags: [area/sync]
---

# Sync

`taskly sync` pushes the full task list to the remote: `pushToRemote()` in `src/lib/sync.ts` PUTs `/v1/tasks/bulk` on `config.remoteUrl`.

Gates: `syncEnabled` must be `true` **and** `remoteUrl` set — otherwise it returns `0` without a network call ([[tasks-cli]]).

> [!warning]
> Merge is last-write-wins; concurrent edits on two machines lose silently.

See also: [[tasks]].
