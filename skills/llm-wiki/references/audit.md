# Audit — check pattern conformance and fix

The mode for wikis that already exist in this model (or claim to follow it). Two layers — mechanical and semantic — and a fix protocol that respects append-only.

## Layer 1 — mechanical (always, cheap)

```bash
python3 scripts/audit.py <wiki-dir> [--platforms web,mobile]
```

The script covers: frontmatter (required keys, `verified` format, `platforms` vocabulary), single H1, residual markdown inter-page links, broken wikilinks, orphans, index coverage, `pair` reciprocity + evenness, alias uniqueness, forbidden axis leakage into `tags`, callout validity, mermaid presence, log format and types, `verified` distribution (staleness signal).

Beyond the script, hand-check what is convention rather than structure:

- Does the wiki's `AGENTS.md` declare the same log types the log actually uses? (A common real drift: a log type in active use that the schema never declared, next to a declared type with zero entries.)
- Do hardcoded counts in the schema prose match reality? (A common real drift: a hardcoded pair count off by one — note an odd number is impossible for fully-reciprocal pairs.)
- Log entries with pre-commit status ("not committed yet") that have since been committed? Fix with a **new entry** recording the SHAs — never by editing the old ones.
- When did the last full lint run vs. how much the wiki has grown since?
- Does the repo-root agent file (`CLAUDE.md`/`AGENTS.md`) carry the **entry gate** (mandatory wiki read + `Wiki:` acknowledgement line, see `references/templates.md` §6), and does its task → pages table name only pages that still exist? A wiki that agents are never made to read decays into write-only documentation.

## Layer 2 — semantic (scales with wiki size)

What no script catches: contradictions and code fidelity. Split the pages into **domain clusters** (5–10 pages per cluster, topically adjacent) and, for each cluster:

1. **Contradictions** — between two pages or within one: counts, versions, symbol/module names, behavior, platform availability. For each, judge whether the wiki **already flags it** (the pattern requires flagged contradictions, not silent ones).
2. **Code fidelity** — for the cluster's 5–10 most load-bearing claims (a class, a path, a dependency version, a flag, an "X is not Y" disambiguation): grep/read the repo. Report only what you could actually check, with honest confidence.
3. **Cross-ref gaps** — concepts mentioned without their own page, obvious missing links.

With subagents/Workflow available, run the clusters in parallel and add per-pattern-element auditors (three-layers, ingest, query, lint, index, log, Obsidian tooling); without them, do the clusters sequentially inline. Small wiki (<15 pages): a single pass is enough.

### Finding calibration (avoids false alarms)

Dismiss, recording why:

- **Volatile-count drift** (off-by-one in "155 refs", a patch version on one variant) — the accepted cost of embedding snapshots; not a finding.
- **Different framings of the same fact** on pages with different purposes, when one already points at the other — that is correct design, not a contradiction.
- **Deliberate snapshot pages** (e.g. a page documenting an unmerged migration branch) — internally divergent dates are part of the design.

Promote to a finding: an unflagged factual contradiction, a symbol/path that no longer exists, a wrong version of a main dependency, a schema rule violated by the wiki itself, a pattern element defined but never exercised.

## Fixing

1. **Frontmatter first** (bump `verified` on corrected pages), then the prose.
2. **Append-only log:** mistakes in old entries are corrected by a new entry; never rewrite history. The single documentable exception: a mass syntax migration (e.g. markdown→wikilinks), recorded as such.
3. Fixing a hardcoded count? Consider replacing it with a live command (`ls *.md | wc -l`) or attaching the invariant that keeps it honest (e.g. "the pair total is always even; the wiki.base view is the live source").
4. Schema vocabulary drifted from usage (a new log type, a new tag axis)? Prefer **documenting the real usage** in the schema over reclassifying history — and record the decision.
5. Re-run `audit.py` after the fixes.
6. **Record the audit in the log** — `## [date] lint | Full wiki lint (N pages)` — with what was found, fixed, dismissed and why, **even when there is nothing to fix**. Recorded dismissals save the next audit from re-investigating.
7. Commit per the project's convention.

## Verdict

Close with a calibrated verdict for the user: **conforms / conforms-with-nits / partial / diverges**, one line per pattern element (three-layers, ingest, query, lint, index, log, tooling), confirmed findings with severity and the fix applied, and what was dismissed. Do not inflate severity: a wiki with hygiene nits is "conforms with nits", not "partial".
