---
type: meta
area: wiki
verified: 2026-07-08
aliases: [wiki schema, docs conventions]
tags: [kind/schema, audience/agents]
---

# AGENTS.md — Wiki schema

> How this directory works and how to maintain it. Read before creating or editing any page in `docs/`.

## What this is

`docs/` is a **living wiki** maintained by LLM agents. Three layers: the code is the source of truth (if they diverge, the wiki is wrong); the wiki is the markdown in this directory; the schema is this file. The wiki currently holds 6 pages.

## Page conventions

- Frontmatter on every page: required keys `type`, `area`, `verified`.
- Wikilinks only between wiki pages; code references as inline-code paths from the repo root.
- Every new page goes into [[index]] with a one-line summary; no orphan pages.
- One topic per page, single H1, kebab-case filenames.
- Flat directory — categorization lives in [[index]] and the `area` property.

## Frontmatter contract

- **`type`** — core | ui | hub | architecture | pattern | process | meta.
- **`area`** — single kebab-case domain slug; a core/ui pair shares one area.
- **`pair`** — only on core/ui pairs, a wikilink to the counterpart, reciprocal on both ends.
- **`verified`** — YYYY-MM-DD, last check against code.
- **`aliases`** — unique wiki-wide, max 8.
- **`tags`** — cross-cutting axes only (`gate/*`, `kind/*`, `tool/*`, `lang/*`, `audience/*`, `status/*`); never `type/*`, `area/*`, `platform/*`.

## Operations

- **Ingest:** frontmatter first (bump `verified`), update pages, update [[index]] if pages were created, record in [[log]].
- **Query:** route by frontmatter grep; good answers become pages.
- **Lint:** frontmatter integrity, contradictions, stale claims, orphans, gaps. Record in the log even when clean.

## Log

> [!warning] Append-only
> [[log]] takes new entries at the end only — never edit old ones.

Format: `## [YYYY-MM-DD] type | short title`. Types: `bootstrap`, `ingest`, `query`, `lint`.
