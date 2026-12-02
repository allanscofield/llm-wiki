---
type: meta
area: wiki
verified: 2026-07-08
aliases: [wiki log, changelog, timeline]
tags: [kind/append-only-log]
---

# Wiki log

> Append-only: new entries at the end, never edit old ones. Format: `## [YYYY-MM-DD] type | title` (types: bootstrap, ingest, query, lint). Last 5: `grep "^## \[" log.md | tail -5`.

## [2026-07-05] bootstrap | Wiki creation

- Wiki created in `docs/` following the llm-wiki pattern; see [[AGENTS]].
- Created: [[overview]], [[setup]], [[architecture]], [[structure]], [[index]], [[log]], [[AGENTS]], `wiki.base`.

## [2026-07-07] ingest | Tasks subsystem survey

- New pair: [[tasks]] (engine) + [[tasks-cli]] (command surface); index updated.

## [2026-07-09] note | Random observation

- Someone filed this entry with a type the schema never declared.

## 2026-07-10 ingest missing brackets on this header

- This header does not match the grep-parseable format.

## [2026-07-12] ingest | Sync subsystem survey

- New page: [[sync]]; index updated; config gates documented.
