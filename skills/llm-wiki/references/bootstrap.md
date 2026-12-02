# Bootstrap — create the wiki from scratch (and Migration of existing docs)

Prerequisite: `references/pattern.md` already read. Templates in `references/templates.md`.

## Phase 0 — decisions with the user (a single round)

Ask everything at once, with defaults ready:

1. **Where the wiki lives.** Default: `docs/` at the repo root (or next to the main source tree if the repo has a dominant app subdirectory, e.g. `app/docs/` in a monorepo). The chosen directory **is the Obsidian vault**.
2. **Page language.** Default: English, with local product terms as aliases. The chosen language is recorded in AGENTS.md.
3. **Wiki as canonical memory?** If yes, AGENTS.md gains the canonical-memory section and "remember something" becomes an ingest into the wiki.
4. **Platforms/variants.** Multi-platform (ios/tvos, web/mobile, cli/server...)? This defines the `platforms` vocabulary and the filter view in `wiki.base`. Single-platform: omit the key and the view.

Do not ask what can be detected: stack, dependency manager, relevant configs — discover them in the code.

## Phase 1 — skeleton

1. Create the directory and the four mother files from the templates: `AGENTS.md`, `index.md`, `log.md` (with the `bootstrap` entry), `wiki.base`.
2. Add `.obsidian/` to the root `.gitignore`.
3. Point the repo's existing documentation at the wiki (the README gains a link).
4. **Install the entry gate** in the root agent file (`CLAUDE.md` and/or `AGENTS.md` at the repo root — create a lean one if none exists), using the *Entry gate* template in `references/templates.md`. A bare pointer ("docs live in `docs/`") is not enough: in practice agents treat a pointer as optional and start coding without opening a single page. The gate makes the wiki read a precondition for editing code and makes it observable — the agent's first substantive reply opens with a `Wiki: <page>, <page>` line (or `Wiki: none` plus the reason). Keep the task → pages table short and point it at pages that exist; extend it as domain surveys land (Phase 3).

## Phase 2 — structural pages (the first batch, same day)

These four pages give the minimum map and are born from a real survey of the repository (parallel agents reading code and configs — not from assumption):

- **`overview.md`** — what the product/project is, targets/artifacts, platforms, codenames.
- **`setup.md`** — from clone to running: dependencies, project generation, commands.
- **`structure.md`** — repository layout and **where to put a new file** (ideally with a mermaid decision flowchart).
- **`architecture.md`** — the dominant code patterns, DI, concurrency, layers.

Each with full frontmatter, an `index.md` entry, and one `ingest` log entry closing the batch.

## Phase 3 — domain surveys (incremental, at the user's pace)

**Never dump dozens of shallow pages.** The model's rule: each domain enters through a **subsystem survey at the quality bar** — agents reading the real code, greppable claims, gaps recorded in a foldable callout.

Per survey:

1. Pick the domain (start with the ones that show up most in conversations/PRs; the user directs).
2. Fan out reading over the domain's code (modules, entities, flags, analytics, gates).
3. Write the page(s): a feature domain typically becomes a **core/ui pair** (reciprocal `pair`, same `area`); cross-cutting domains become a single `architecture`/`process` page.
4. Update `index.md` (right category + one-line summary) and the neighboring pages the survey touched (cross-links, corrections).
5. Record in the log: `## [date] ingest | <Domain> subsystem survey`.
6. When a domain reaches **≥3 pages**, promote the lead page to a hub (`## In this domain` + `![[wiki.base#In this domain]]`).

Adversarial verification pays off on the large surveys: a second, skeptical pass checking the claims against the code before calling the survey done (record these passes as `lint` entries).

## Phase 4 — quality gate

1. Run `python3 scripts/audit.py <wiki-dir>` — it must exit clean.
2. If the Obsidian CLI is available, validate the views: `obsidian base:query path=wiki.base view="Catalog by area"`.
3. Commit following the target project's convention (check its recent `docs:`-style commits or its contributing guide before writing the message).

---

# Migration — the project already has loose markdown docs

The "already has something similar, but not the model" case: a large README, an unstructured `docs/`, wikis in other formats.

1. **Inventory what exists.** List the files, what each covers, and how current it is (per-file git log helps date them).
2. **Decide page by page:** absorb (the content becomes/enriches a page in the model), split (a mega-file becomes several single-topic pages), or discard (obsolete — record in the log what was discarded and why).
3. **Verify before absorbing.** Old docs lie: check the claims against the code during migration and fix them on the way in (a real migration surfaced a dependency table with wrong versions and mislabeled roles). Unverified content must not enter looking verified — if it must enter, set `verified` to the old git date, not today's.
4. Build the skeleton (Phase 1) and bring the absorbed content already under the contract: frontmatter, wikilinks, one page per topic, index, log (`ingest | migrated <source>`).
5. Absorbed originals are removed/redirected (`git mv` when it is a clean rename) — do not leave two live sources of the same truth; if something must stay in the old place, it becomes a pointer to the wiki.
6. Finish with the same Phase 4 gate.
