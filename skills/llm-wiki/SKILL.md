---
name: llm-wiki
description: >-
  Bootstrap, audit, and align a living documentation wiki in the llm-wiki
  pattern, viewed in Obsidian — AGENTS.md schema, index.md, append-only log.md,
  frontmatter contract, Bases (wiki.base), wikilinks, typed callouts, mermaid,
  and domain hubs. ALWAYS use this when the user wants to create/generate complete
  project documentation ("cria a wiki", "documenta esse projeto/repo", "docs no
  Obsidian", "knowledge base do código", "document this codebase"),
  check/audit/fix existing docs against the pattern ("audita a wiki", "lint da
  wiki", "confere se segue o llm-wiki", "is the wiki following the pattern?"),
  or migrate loose markdown into this model — even when they don't say
  "llm-wiki" explicitly. NOT for merge-driven content updates: "atualiza a wiki
  com a develop/main", "sync the wiki after the merge", or documenting what just
  landed on the main branch is the wiki-sync skill, not this one — this skill
  creates and structurally verifies the wiki; wiki-sync feeds it. Triggers:
  llm-wiki, wiki, vault, Obsidian, AGENTS.md, living documentation, canonical
  memory, project memory.
---

# llm-wiki — living documentation wiki in Obsidian

Creates and maintains an **incremental, LLM-maintained wiki** between the reader and the code: the agent writes and cross-references; the human curates sources and asks questions. The model instantiates the llm-wiki pattern with a full native Obsidian layer, distilled from a production implementation (a large mobile app codebase) that grew to ~90 pages and 400+ log entries in five months while staying consistent.

The model has three layers: **code = source of truth** (the wiki never overrides the code — if they diverge, the wiki is wrong), **the wiki** (markdown the agent writes), and **the schema** (`AGENTS.md` inside the wiki itself, which governs everything from then on).

## Step 0 — detect the mode

Look at the project's state and pick:

| Situation | Mode | Read |
|---|---|---|
| No docs directory, or README only | **Bootstrap** — create the wiki from scratch | `references/pattern.md` → `references/templates.md` → `references/bootstrap.md` |
| A wiki in this pattern exists (schema `AGENTS.md` + `index.md` + `log.md`) | **Audit** — check conformance and fix | `references/audit.md` |
| Loose markdown docs exist (no schema/index/log) | **Migration** — absorb what exists and complete the model | `references/pattern.md` → `references/templates.md` → `references/bootstrap.md` (Migration section) |

How to detect: look for `docs/` (or similar) containing an `AGENTS.md` whose frontmatter has `type: meta` and `area: wiki`. If found, it's an audit. When unsure between migration and audit, ask the user.

> Once the wiki exists, **its own** `AGENTS.md` governs day-to-day operations (ingest, query, lint). This skill does not replace that schema — it creates it (bootstrap/migration) and verifies it from the outside (audit). In a project with a finished wiki, return to this skill only for conformance audits.

## Model invariants (what never changes across projects)

These rules are what keep the wiki healthy over months — each one exists because of a real observed problem:

1. **Append-only log.** Old entries are never edited — a fact that went stale in an old entry is corrected by a **new entry** that records it. Editing history destroys trust in the timeline.
2. **Grep-parseable log format:** `## [YYYY-MM-DD] type | short title`, types `bootstrap | ingest | query | lint | project`. This keeps the log queryable with `grep "^## \[" log.md | tail -5`.
3. **Frontmatter contract on every page** (`type`, `area`, `verified` required; `platforms` when the project is multi-platform; `pair`, `aliases`, `tags` per the contract). It is the routing layer: agents find pages by grepping properties, not by reading the whole index.
4. **Core/ui pairs reciprocal and even in count.** `pair` is reciprocal by definition — an odd total means a dangling link. The audit script checks this.
5. **Aliases unique wiki-wide**, ≤8 per page: the local-language product term (on the *core* half of the pair), load-bearing code symbols, and code misspellings **verbatim** (so a grep for the real identifier lands on the right page).
6. **Tags carry cross-cutting facets only** (`gate/*`, `kind/*`, `tool/*`, `lang/*`, `audience/*`, `status/*`). Never `type/*`, `area/*`, `platform/*` — those derive from the properties; duplicating them as tags is exactly the drift the contract prevents.
7. **Wikilinks only inside the vault**; a reference to code or an external file goes as an inline-code path from the repo root. The Obsidian vault is the wiki directory — `../` links don't resolve.
8. **Flat directory.** Categorization lives in `index.md` and in the `area` property, not in subfolders. One page, one topic, a single H1, ~150-line soft cap.
9. **No orphans:** every page has ≥1 inbound link (the index counts) and every new page enters `index.md` with a one-line summary.
10. **Volatile counts are either accepted cost or a live command.** Prefer `ls *.md | wc -l` over hardcoded numbers in the schema; where a numeric snapshot is useful on a page, accept that it drifts and let lint correct it.
11. **Transclusion (`![[page#^id]]`) for deduplication was evaluated and rejected** in practice: apparent "duplicates" across pages are context-specific framings with different values — a single transcluded block would inject wrong facts. Duplication is handled with pointer wikilinks. Do not relitigate without new evidence.
12. **Good answers become pages** (the query operation): an analysis/comparison that took effort is filed as a page with frontmatter and an index entry, not lost in chat.
13. **Contradictions get flagged, not hidden:** if two pages diverge, or the wiki diverges from the code, that becomes a fix + a log record — never silent coexistence.

## The page quality bar

What separates this wiki from "README summaries": every domain page is a **survey verified against the code** — every file path, symbol, dependency version, and behavior claim is greppable in the repo. During bootstrap and migration, generate pages through **subsystem surveys** (agents reading the real code), one at a time, and **never dump dozens of shallow pages at once** — a coverage gap filled by a deep survey next week beats ten shallow pages today, and the model's discipline is exactly that: don't ship shallow pages.

## Mechanical verification script

`scripts/audit.py` runs the full mechanical layer (frontmatter, H1s, orphans, index coverage, wikilinks, pairs, aliases, tags, callouts, mermaid, log format):

```bash
python3 scripts/audit.py <wiki-dir> [--platforms web,mobile]
```

Exits 0 (clean) or 1 (failures), printing PASS/FAIL per section. Use it:
- at the end of **bootstrap/migration**, as a gate before committing;
- at the start of every **audit**, before the semantic layer;
- after any fix, to confirm nothing broke.

## References

- `references/pattern.md` — the condensed llm-wiki pattern + every convention of the model (read first in bootstrap/migration).
- `references/templates.md` — ready templates: AGENTS.md, index.md, log.md, wiki.base, example page frontmatter, and the entry gate for the repo-root `CLAUDE.md`/`AGENTS.md`.
- `references/bootstrap.md` — step-by-step creation from scratch and migration of existing docs.
- `references/audit.md` — audit methodology: mechanical (script) + semantic (contradictions and code fidelity) + fixes that respect append-only.
