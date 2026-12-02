# Model templates

Replace the `{PLACEHOLDERS}`. The template language is English (the model's default); if bootstrap picks another language, translate the prose but **keep key names, types, and formats intact** (they are machine contract).

## Contents

1. [AGENTS.md (the schema)](#1-agentsmd--the-schema)
2. [index.md](#2-indexmd)
3. [log.md](#3-logmd)
4. [wiki.base](#4-wikibase)
5. [Example content page](#5-example-content-page)
6. [Entry gate for the root CLAUDE.md / AGENTS.md](#6-entry-gate-for-the-root-claudemd--agentsmd)

---

## 1. AGENTS.md — the schema

```markdown
---
type: meta
area: wiki
platforms: [{PLATFORMS}]        # omit the key in a single-platform project
verified: {TODAY}
aliases: [wiki schema, canonical memory, docs conventions]
tags: [kind/schema, audience/agents]
---

# AGENTS.md — Wiki schema

> How this directory works and how to maintain it. Read before creating or editing any page in `{WIKI_DIR}/`.

## What this is

`{WIKI_DIR}/` is a **living wiki** maintained by LLM agents: a structured, interlinked knowledge layer that sits between the reader and the code. It is **incremental and cumulative**: each new piece of information is integrated into the existing pages, and good answers become new pages. The human curates sources and asks questions; the agent does the work of writing, cross-referencing, and keeping everything consistent.

{IF_CANONICAL_MEMORY:
This wiki is also the project's **canonical memory**. There is no parallel memory: whenever there is something to "remember," record it here via the **ingest** operation (below):
- **project / architecture / feature knowledge** → the right topic page (create a new one if none exists);
- **how the user/team wants me to work** (preferences, corrections, collaboration conventions) → [[collaboration]];
- **external references** (URLs, dashboards, tickets) → as inline code/link on the related topic page.
}

Three layers:

1. **Source of truth** — the repository code (and the configs: {PROJECT_CONFIGS}). The wiki never overrides the code: if they diverge, the wiki is wrong — fix it and record it in the log.
2. **The wiki** — the markdown pages in this directory. The agent writes and maintains; humans read and review.
3. **The schema** — this file. Conventions and workflows, co-evolved with the team.

## Page conventions

- **Frontmatter:** every page opens with the YAML block defined in **Frontmatter contract** below. It is the machine-readable routing layer — an agent finds pages by grepping properties instead of reading the index top to bottom, so keep it accurate on every edit.
- **Language:** {LANGUAGE}. All wiki pages are written in {LANGUAGE}; keep it that way going forward.
- **File name:** kebab-case, short, with no category prefix (`packages.md`, not `architecture-packages.md`).
- **Scope:** one page covers **one** topic, with a single `# Title` H1. If it grows past ~150 lines, consider splitting it into interlinked pages.
- **Links:** wikilinks **only between wiki pages** — `[[packages]]`, `[[packages|display text]]`, or `[[player#Some Heading]]` to target a heading. **Never link outside `{WIKI_DIR}/`**: the Obsidian vault is this directory. A reference to code or any external file goes as a path in inline code from the repository root.
- **Every new page goes into [[index]]**, under the right category, with a one-line summary.
- **No orphan pages:** every page needs at least one inbound link (the index counts).

> The vault is a **pure Obsidian vault** — the `.md` files are versioned in git but read in Obsidian, so the wiki uses native Obsidian features freely: wikilinks with heading anchors, a Bases-generated index ([[index]] + `wiki.base`), typed callouts, mermaid, and the frontmatter contract below. Block **transclusion** (`![[page#^id]]`) for deduplication was evaluated and **rejected**: apparent duplicates are context-specific framings with page-specific values, and a single transcluded block would corrupt them — handle duplication with pointer wikilinks instead.

## Frontmatter contract

Every page opens with this YAML block. Required keys: `type`, `area`, `verified`{IF_MULTIPLATFORM:, `platforms`}.

```yaml
---
type: core            # core | ui | hub | architecture | pattern | process | meta
area: billing         # single kebab-case domain slug (see vocabulary below)
platforms: [{PLATFORMS}]  # flow-style list, subset of [{PLATFORMS_VOCAB}]
pair: "[[billing-ui]]"    # ONLY on core/ui pairs — a wikilink to the counterpart
verified: {TODAY}     # YYYY-MM-DD, last time the page was checked against code
aliases: [{LOCAL_TERM}, BillingInteractor, IS_BILLING_ENABLED]
tags: [kind/vendored-dep]
---
```

- **`type`** — `core` (a feature's data/engine), `ui` (its surfaces), `hub` (a domain landing page), `architecture` (cross-cutting technical), `pattern` (how-to-write-code guide), `process` (team workflow), `meta` (wiki self-description).
- **`area`** — one domain slug. **A core/ui pair shares one area.** The live vocabulary is `grep -h '^area:' *.md | sort -u`; add a slug only for a genuinely new domain.
- **`pair`** — only on core/ui pages: a **wikilink** to the sibling, reciprocal on both ends. Omit elsewhere. The count must stay **even** — a `pair` is reciprocal by definition, so an odd total means a dangling or non-reciprocal link; the *Core/UI pairs* view in `wiki.base` is the live source.
- **`verified`** — the trust signal, moved out of prose headings. Update it to today's date whenever an ingest re-checks the page against code.
- **`aliases`** — ≤8, **unique wiki-wide**. Three classes: (1) the local-language product term — it belongs to the **core** half of a pair; (2) load-bearing code symbols; (3) code misspellings **verbatim** so a grep for the real identifier lands here.
- **`tags`** — cross-cutting facets only, from a closed axis set: `gate/*`, `kind/*`, `tool/*`, `lang/*`, `audience/*`, `status/*`. **Never** write `type/*`, `area/*`, or `platform/*` tags — those are derived from the properties above; duplicating them as tags is the drift the axes exist to avoid.

## Operations

### Ingest — new information arrives{IF_CANONICAL_MEMORY: (includes "save a memory")}

When something relevant changes or is learned (a new feature, a new module, an architecture decision, a dependency, a fix for something stale):

0. **Frontmatter first.** Before touching prose, open the page's YAML: bump `verified` to today, add any new load-bearing symbols or code misspellings to `aliases` (keeping them wiki-wide unique), and adjust `tags` if a new cross-cutting facet applies. A new page gets the full block per the **Frontmatter contract**.
1. Update the affected page(s) — do not create a duplicate page for a topic that already has a home.
2. If you created/renamed a page, update [[index]] and the cross-links (and, for a core/ui pair, set reciprocal `pair` links).
3. Record it in [[log]].

A typical ingest touches more than one page — that is expected.

### Query — questions about the project

Route by frontmatter first — it is faster and more precise than reading [[index]] linearly:

- by domain: `grep -l '^area: <slug>' *.md`
- by product term, symbol, or code typo: `grep -il 'aliases:.*<term>' *.md`
- a cross-cutting facet: `grep -l 'tags:.*gate/kids' *.md`

Then dig into the pages and into the code. **Good answers become pages:** an analysis, comparison, or map that took effort should be filed as a page (frontmatter + index entry), not lost in chat.

### Lint — periodic maintenance

When asked for a "wiki lint," check for:

- **Frontmatter integrity (mechanical):** every page has the required keys; `pair` links reciprocal and even in count; `aliases` unique across the vault; no `type/*`, `area/*`, or `platform/*` values leaked into `tags`; `verified` dates suspiciously old for a page whose code area changed recently.
- contradictions between pages, or between a page and the code;
- stale claims (dependency versions, modules that moved, counts);
- orphan pages, broken links, concepts mentioned without their own page;
- gaps worth a new page.

Record the result in the log, even when there is nothing to fix.

## Log

> [!warning] Append-only
> [[log]] takes **new entries at the end only — never edit or reformat old ones.** A stale claim in an old entry is corrected by a new entry that records the fact, not by rewriting history.

Entry format (grep-parseable):

```
## [YYYY-MM-DD] type | short title
```

Types: `bootstrap`, `ingest`, `query`, `lint`, `project` (a project-level directive or decision about how the wiki itself works). Last 5 entries: `grep "^## \[" log.md | tail -5`.

## Current organization

Flat (count: `ls *.md | wc -l`), and **deliberately staying flat** — categorization lives in [[index]] and in the `area` property, not in subfolders. `[[page]]` wikilinks resolve by name regardless of folder, so the constraint is organizational, not technical: flat + `area`/`tags` + the Bases catalog organizes the vault well enough that folders stay unnecessary. Revisit only if a single domain grows large enough to warrant its own vault.

## Live views and hubs

Both surfaces are **generated from frontmatter**, so they never drift and cost nothing to maintain (requires Obsidian ≥ 1.9 for Bases):

- **`wiki.base`** — the query layer the hand-written catalog can't provide. Views: *Catalog by area*, *Core/UI pairs*, *Staleness* (oldest `verified` first), *WIP* (`status/wip` tag), and *In this domain* (filters to `area == this.area`, so it re-scopes to whichever page embeds it). [[index]] embeds the whole base under **Live views**; the curated categorized catalog stays canonical because the base carries no one-line summaries.
- **Domain hubs** — each domain with ≥3 pages designates its lead page as the hub, which carries a `## In this domain` section embedding `![[wiki.base#In this domain]]`. It self-updates: a new page with the right `area` appears automatically, no hub edit needed.

> Editing `wiki.base` blind is risky (a YAML error breaks the whole file, and only a rendered Obsidian view — or `obsidian base:query path=wiki.base view="<name>"` via the Obsidian CLI — shows it). Validate any base change against the live vault before committing.
```

---

## 2. index.md

```markdown
---
type: meta
area: wiki
platforms: [{PLATFORMS}]
verified: {TODAY}
aliases: [wiki index, catalog, map of content, MOC, home page]
tags: [kind/moc]
---

# Wiki index — {PROJECT}

> Catalog of every page, with a one-line summary. Every new page goes here. How the wiki works: [[AGENTS]] (schema) · history: [[log]].

The curated catalog below stays the canonical, human-ordered map. The boards under **Live views** are generated from each page's frontmatter by `wiki.base` — use them for the cross-cutting questions the catalog can't answer: what's stale, which core/ui pairs exist, what's WIP.

## Live views

![[wiki.base]]

## Overview

- [[overview]] — product, targets, and high-level map.
- [[setup]] — from clone to a running app.

## Architecture and structure

- [[architecture]] — the code patterns.
- [[structure]] — repository layout, **where to put a new file**.

{REMAINING_DOMAIN_CATEGORIES}

## Meta

- [[AGENTS]] — wiki schema{IF_CANONICAL_MEMORY: and **project canonical memory**}: conventions and workflows (ingest, query, lint).
- [[log]] — the wiki's append-only timeline.
```

---

## 3. log.md

```markdown
---
type: meta
area: wiki
platforms: [{PLATFORMS}]
verified: {TODAY}
aliases: [wiki log, changelog, timeline, survey history]
tags: [kind/append-only-log]
---

# Wiki log

> Append-only: new entries at the end, never edit old ones. Format: `## [YYYY-MM-DD] type | title` (types: bootstrap, ingest, query, lint, project). Last 5: `grep "^## \[" log.md | tail -5`.

## [{TODAY}] bootstrap | Wiki creation

- Wiki created in `{WIKI_DIR}/` following the llm-wiki pattern (an incremental wiki maintained by agents; see [[AGENTS]]).
- Created: [[overview]], [[setup]], [[architecture]], [[structure]], [[index]], [[log]], and [[AGENTS]] (schema), plus `wiki.base`.
- {SOURCES_ABSORBED_AND_PENDING_ITEMS}
```

---

## 4. wiki.base

Adapt the platform view to the project (or remove it in single-platform). The rest is universal.

```yaml
filters:
  and:
    - file.ext == "md"
formulas:
  age_days: if(verified, (today() - date(verified)).days, "")
properties:
  file.basename:
    displayName: Page
  type:
    displayName: Type
  area:
    displayName: Area
  verified:
    displayName: Verified
  pair:
    displayName: Pair
  formula.age_days:
    displayName: Age (days)
views:
  - type: table
    name: Catalog by area
    groupBy:
      property: area
      direction: ASC
    order:
      - file.basename
      - type
      - verified
  - type: table
    name: Core/UI pairs
    filters:
      and:
        - pair
    groupBy:
      property: area
      direction: ASC
    order:
      - file.basename
      - type
      - pair
  - type: table
    name: Staleness
    order:
      - file.basename
      - area
      - verified
      - formula.age_days
    sort:
      - property: verified
        direction: ASC
  - type: table
    name: WIP
    filters:
      and:
        - file.hasTag("status/wip")
    order:
      - file.basename
      - area
      - type
  - type: table
    name: In this domain
    filters:
      and:
        - area == this.area
        - file.basename != this.file.basename
    order:
      - file.basename
      - type
```

---

## 5. Example content page

The typical anatomy of a subsystem-survey page (the *core* half of a pair):

```markdown
---
type: core
area: billing
platforms: [{PLATFORMS}]
pair: "[[billing-ui]]"
verified: {TODAY}
aliases: [{LOCAL_PRODUCT_TERM}, BillingInteractor, kBillingFlag]
tags: [gate/paid]
---

# Billing — data core

One-paragraph synthesis: what this subsystem is, where it lives (`src/Modules/Billing/`), and its one-sentence relationship to neighbors ([[billing-ui]], [[authorization]]).

## Architecture

The orchestration flow, key types with real symbol names in inline code, and a mermaid diagram **verified against the actual imports/config** if the topology is non-trivial.

## Behavior sections (one H2 per concern)

Each claim greppable in the repo: file paths, method names, flag keys, dependency versions taken from the lockfile.

> [!important]
> The single most load-bearing rule of the page as an inline callout — at most 1-2 callouts per page.

> [!bug]- Observed gaps
> Foldable appendix callout collecting confirmed bugs / gaps / attention points found during the survey.

## See also

- [[billing-ui]] — the surfaces.
- [[authorization]] — entitlement checks this feature depends on.
```

---

## 6. Entry gate for the root CLAUDE.md / AGENTS.md

Goes in the repo-root agent file (not inside the wiki). It turns the wiki's **Query** operation into a precondition for writing code and makes compliance visible in every session. Adapt the file extensions in the gate and the task table to the project; keep the table to pages that exist.

```markdown
## Before you write code — mandatory wiki read

The project wiki lives in `{WIKI_DIR}/` (schema: `{WIKI_DIR}/AGENTS.md`, catalog: `{WIKI_DIR}/index.md`).
Any request that creates or edits code follows this order. Step 1 is not optional and is not "on demand".

1. **Read the wiki pages this task requires** (table below), in full — they are ~150 lines each.
   Not in the table? Route by frontmatter: `grep -l '^area: <slug>' {WIKI_DIR}/*.md`, or search `aliases:` for the symbol.
2. **Then** write code.

**Gate:** do not create or edit a source file ({SOURCE_EXTENSIONS}) before step 1 is done for the task at hand.

**Acknowledge:** your first substantive reply must open with the line `Wiki: <page>, <page>`
naming every page you read. If you read none, write `Wiki: none` and state why — never omit the line.

| Task | Read before coding |
|---|---|
| New module / screen / endpoint | `structure.md`, `architecture.md` |
| Build, setup, dependencies | `setup.md` |
| {DOMAIN_TASK} | `{domain-page}.md` |

**After the change:** if it altered something the wiki documents, run the wiki's **ingest** operation
(`{WIKI_DIR}/AGENTS.md`) in the same change — a stale wiki page is a bug.
```

