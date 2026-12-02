# The llm-wiki pattern and the concrete model

## The pattern (essence of the original llm-wiki.md)

Instead of RAG (rediscovering knowledge on every question), the LLM **incrementally builds and maintains a persistent wiki** — structured, interlinked markdown between the reader and the raw sources. When ingesting a new source, the LLM integrates the information into existing pages: it updates entity pages, revises syntheses, flags where new data contradicts old claims. Knowledge is **compiled once and kept current**.

- **The wiki is a compounding, cumulative artifact**: cross-references already exist, contradictions have already been flagged, the synthesis already reflects everything that was read.
- **The human never (or rarely) writes the wiki** — they curate sources, direct the analysis, and ask good questions. The LLM does all the grunt work: summarizing, cross-referencing, filing, maintaining.
- Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase.

### Three layers

1. **Raw sources** — immutable, the source of truth. In a software project: **the code and the configs** (`package.json`, `pyproject.toml`, `Makefile`, lockfiles, build manifests...). The wiki never overrides the code: if they diverge, the wiki is wrong — fix it and record it in the log.
2. **The wiki** — a directory of LLM-generated markdown. The agent writes and maintains; humans read and review.
3. **The schema** — an `AGENTS.md` **inside the wiki** stating how it is structured, what the conventions are, and which workflows to follow. It is what turns the LLM into a disciplined maintainer. It co-evolves with the team.

### Operations

- **Ingest** — new information arrived (a new feature, an architecture decision, a dependency, a fix for something stale, or the user asked to "remember" something): update frontmatter → update the page(s) → update the index if a page was created/renamed → record in the log. A typical ingest touches several pages — that is expected.
- **Query** — questions about the project: route by frontmatter (property greps), read the pages, dig into the code. **Good answers become pages.**
- **Lint** — periodic maintenance: mechanical frontmatter integrity, contradictions between pages or between a page and the code, stale claims (versions, counts, modules that moved), orphans, broken links, concepts without their own page, gaps worth a new page. Record the result in the log **even when there is nothing to fix**.

### index.md and log.md

- **index.md** — content-oriented: a catalog of every page with a wikilink + one-line summary, organized by domain category. Updated when pages are born or change scope. Scales well to ~hundreds of pages without needing RAG.
- **log.md** — chronological, append-only, grep-parseable prefix: `## [YYYY-MM-DD] type | title`. Types: `bootstrap`, `ingest`, `query`, `lint`, `project` (a directive about how the wiki itself works). It gives the timeline of the wiki's evolution and tells the agent what was done recently.

## The concrete model — decisions that carry to any project

The vault is **pure Obsidian**: the `.md` files are versioned in git, but nobody reads them rendered on the forge's web UI — so the wiki uses native Obsidian features freely.

### Frontmatter contract

Every page opens with YAML. Required keys: `type`, `area`, `verified` (+ `platforms` in a multi-platform project).

```yaml
---
type: core             # core | ui | hub | architecture | pattern | process | meta
area: billing          # ONE kebab-case domain slug (a core/ui pair shares the same area)
platforms: [mobile]    # flow-style; only in multi-platform projects; vocabulary defined in AGENTS.md
pair: "[[billing-ui]]" # ONLY on core/ui pairs — reciprocal wikilink on both ends; total always EVEN
verified: 2026-07-13   # YYYY-MM-DD — last time the page was checked against the code
aliases: [Cobrança, BillingInteractor, IS_BILLING_ENABLED]
tags: [kind/vendored-dep]
---
```

- **`type`** — `core` (a feature's data/engine), `ui` (its surfaces), `hub` (a domain landing page), `architecture` (cross-cutting technical), `pattern` (how-to-write-code guide), `process` (team workflow), `meta` (wiki self-description).
- **`verified`** — the trust signal, out of the prose. Bump it to today whenever an ingest re-checks the page against code.
- **`aliases`** — ≤8, **unique wiki-wide**. Three classes: (1) the local-language product term — it belongs to the **core** half of the pair; (2) load-bearing code symbols; (3) code misspellings **verbatim** (e.g. `anonimous`) so a grep for the real identifier lands on the page.
- **`tags`** — cross-cutting facets only, from a closed axis set: `gate/*`, `kind/*`, `tool/*`, `lang/*`, `audience/*`, `status/*`. **Never** `type/*`, `area/*`, `platform/*`.

### Links

- Wikilinks **only between wiki pages**: `[[packages]]`, `[[packages|custom text]]`, `[[player#Heading]]`.
- References to code/external files: an inline-code path from the repo root (e.g. `` `src/modules/billing/` ``). The vault is the wiki directory; `../` does not resolve.
- Zero markdown `[x](y.md)` links between pages (except examples in inline code inside the schema itself).

### Organization

- **Flat directory, deliberately.** Categorization in `index.md` and the `area` property. Wikilinks resolve by name regardless of folder, so the constraint is organizational, not technical — and even so, flat + `area`/`tags` + the Bases catalog organizes enough.
- File names: kebab-case, short, no category prefix (`packages.md`, not `architecture-packages.md`).
- One page = one topic = one `# Title` H1. Past ~150 lines, consider splitting into interlinked pages.

### Live layer (Bases) and hubs

- **`wiki.base`** — views generated from frontmatter (they never drift, zero maintenance): *Catalog by area*, a platform filter view when the project is multi-platform (pages whose `platforms` omit a variant), *Core/UI pairs*, *Staleness* (oldest `verified` first, with an `age_days` formula), *WIP* (`status/wip`), *In this domain* (`area == this.area` — re-scopes to whichever page embeds it).
- **`index.md`** embeds `![[wiki.base]]` under a *Live views* section; the curated catalog with summaries stays canonical below it (the base carries no one-line summaries).
- **Domain hubs** — every domain with ≥3 pages designates its lead page as the hub, with an `## In this domain` section embedding `![[wiki.base#In this domain]]`. Self-updating: a new page with the right `area` shows up without editing the hub.
- Editing `wiki.base` blind is risky (a YAML error breaks the whole file). With the Obsidian CLI available, validate with `obsidian base:query path=wiki.base view="<name>"` before committing.

### Callouts and mermaid

- **Typed callouts, sparingly** (~1–2 per page — do not blanket-convert): (1) **foldable** `> [!bug]-` / `[!warning]-` / `[!note]-` wrapping "observed gaps"/"points of attention" appendix sections — collapses noise and unifies competing section names into greppable callouts; (2) **inline** for the single most load-bearing gotcha on the page — a confirmed bug (`[!bug]`), a hard prohibition (`[!danger]`), a load-bearing rule (`[!important]`), an "X is not Y" disambiguation (`[!note]`).
- **Mermaid replaces ASCII diagrams** — and when redrawing, **verify the edges against the real config** (a real observed case: a hand-drawn ASCII dependency diagram had drifted until it contradicted the page's own prose; the replacement mermaid was verified against each module's build manifest and became a correctness fix, not just a reformat).

### Decisions already made (do not relitigate without new evidence)

- **Transclusion for dedup: rejected.** An adversarial per-cluster review showed the "duplicates" are context-specific framings with page-specific values — a single transcluded block would corrupt the consumers. Dedup = pointer wikilinks.
- **Language:** the model's default is English, with local product terms as aliases. The language is a bootstrap choice recorded in AGENTS.md — but the rule "local term becomes an alias on the core page" always holds.
- **Canonical memory (optional):** a project may declare the wiki its canonical memory — the agent-harness memory system then points here instead of accumulating parallel facts. Offer this at bootstrap; if accepted, AGENTS.md gains the corresponding section and "remember something" = an ingest into the wiki.
- **`.obsidian/` in `.gitignore`** — personal editor config, not versioned.
