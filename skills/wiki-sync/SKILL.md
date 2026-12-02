---
name: wiki-sync
description: >
  Sync a project's llm-wiki with what just landed on the main branch (develop/main/master):
  fetch and merge/pull the main branch, review the incoming diff with parallel reviewers,
  update the wiki pages through the wiki's own AGENTS.md ingest operation, and report bugs
  or risky patterns found in the merged code with commit/PR provenance. Use whenever the
  user asks to "sync the wiki", "merge develop and update the wiki", "atualiza a wiki com a
  develop", "puxa a main e atualiza os docs", "update the wiki after the merge", or wants to
  know what changed on the main branch and whether it introduced problems — even if they
  don't name the wiki explicitly, as long as the repo has one (a docs dir with AGENTS.md +
  index.md + log.md in the llm-wiki pattern). For bootstrapping, auditing, or migrating a
  wiki, use the llm-wiki skill instead; this skill is specifically the merge-driven ingest.
---

# wiki-sync — merge the main branch and ingest it into the wiki

The wiki is the project's canonical memory (llm-wiki pattern), and every merge from the
main branch risks making its pages stale. This skill treats "merge + document" as one
operation: review the incoming diff like a code reviewer whose deliverable is
documentation — factual deltas go into the wiki, defects go to the user with provenance
(which commit / PR introduced them). The code is the source of truth; the wiki never
overrides it — when they diverge, the wiki is wrong and gets fixed.

## Step 0 — locate the wiki and read its schema

- Find the wiki: the directory whose `AGENTS.md` has `type: meta` and `area: wiki` in its
  frontmatter (`grep -rl '^area: wiki' --include=AGENTS.md .`). No such wiki → this skill
  does not apply; offer the llm-wiki skill (bootstrap/migration) instead.
- Read that `AGENTS.md` fully. It governs everything downstream — the frontmatter
  contract, alias budget and uniqueness, log entry format, index rules. This skill never
  overrides the wiki's own schema; it executes the wiki's **ingest** operation.
- Read the last few log entries (`grep "^## \[" log.md | tail -5`) and open any previous
  merge-sync entries in full: they calibrate the expected depth, structure, and tone of
  the entry you will append.

## Step 1 — identify and fetch the main branch

Resolution order: an explicit user/argument branch > the branch named in previous
merge-sync log entries > gitflow convention (a `develop` branch exists → `develop`) >
`origin/HEAD`. If still ambiguous, ask.

Then `git fetch origin <main>`. Always diff and merge against **`origin/<main>`**, never
the local branch of the same name — local `develop` is routinely dozens of commits stale,
and syncing against it silently documents an old state.

## Step 2 — bring the changes in

- Uncommitted changes in the working tree? Stop and ask (stash or commit) before merging.
- Currently **on** `<main>` → `git pull --ff-only origin <main>`.
- On any other branch → `git merge origin/<main> --no-edit`. Merge, not rebase: wiki log
  entries cite merge hashes, and rebasing would rewrite the history they point to.
- Record `BEFORE = git merge-base <pre-merge HEAD> origin/<main>`. Every diff, review, and
  provenance lookup from here on uses the range `BEFORE..origin/<main>`.
- Conflicts: resolve wiki-file conflicts yourself if the wiki is this branch's own
  artifact (main doesn't touch it); for source conflicts, never resolve silently — stop,
  show them, and ask.

## Step 3 — scope and theme the diff

- Inventory `git diff --stat BEFORE origin/<main>`, excluding the wiki dir, generated
  files, and pure asset churn. Lockfile changes are not noise — extract dependency
  version bumps from them (they are wiki facts). But before flagging a
  manifest-vs-lockfile inconsistency as a defect, check the repo's dependency workflow
  (the wiki's setup/packages pages, previous log entries, or ask): teams where everyone —
  including CI — reinstalls dependencies before building treat the manifest pins as the
  authority, and committed lock/vendored drift right after a bump is expected there, not
  a finding. Only flag it when the lock is the build input.
- Group the changes into 2–5 **themes** using ticket prefixes in commit subjects, PR
  merge commits (`git log --merges --first-parent --oneline BEFORE..origin/<main>`), and
  directory clustering.
- Scale the review to the diff: one small theme (≲10 non-doc files) → review it inline
  yourself; anything larger → one parallel read-only reviewer per theme.

## Step 4 — review each theme

Dispatch read-only explorer agents (or review inline for small diffs) using the template
in `references/reviewer-prompt.md`. Each reviewer needs: the `BEFORE` hash, its file
list, and the wiki pages likely affected — locate those via the wiki's own routing
(`grep -l '^area: <slug>' *.md`, `grep -il 'aliases:.*<symbol>' *.md`).

Each reviewer returns three sections: (1) precise behavior changes with greppable
paths/symbols, (2) wiki deltas quoting the exact stale sentence, (3) bugs/quirks it
adversarially checked. While reviewers run, read the likely-affected wiki pages yourself
— when reports land you edit immediately instead of re-reading.

## Step 5 — verify before you write

Reviewer reports are leads, not facts. Any defect that will be written into the wiki or
attributed to a PR must be re-verified by **you** against the source — open the exact
lines, confirm the claim. In the final report, label each finding's confidence:
**verified** (you saw the lines) vs **reported** (reviewer's adversarial check you did
not independently reproduce). Never present a reported finding as verified.

## Step 6 — ingest into the wiki

Follow the wiki AGENTS.md ingest operation. In the llm-wiki pattern that means:

- **Frontmatter first**: bump `verified` to today on every page you re-check; add new
  load-bearing symbols/flags to `aliases` (respecting wiki-wide uniqueness and the
  per-page budget); adjust tags only for real cross-cutting facets.
- Edit the affected pages. Confirmed gotchas go in typed callouts (`> [!warning]`)
  adjacent to the claim they qualify — a reader of that page must meet the caveat.
- A new feature with no home page → new page + index entry (+ reciprocal `pair` links if
  it's a core/ui pair).
- Append **one** log entry (append-only; grep-parseable `## [YYYY-MM-DD] ingest | ...`
  header) recording: merge hash, commit count, themes, pages touched with the key facts,
  findings, and what was explicitly verified as *not* needing a wiki change. If the merge
  touched nothing the wiki documents, still append a short entry saying the diff was
  reviewed and no deltas were needed — the absence of change is itself a checked fact.

## Step 7 — audit mechanically

If the llm-wiki skill is installed (`../llm-wiki/scripts/audit.py` relative to this
skill, or wherever the user keeps it), run it: `python3 <path>/audit.py <wiki-dir>
[--platforms ...]`. Otherwise run the wiki's own lint checklist by hand. Fix failures you
introduced — alias duplication and budget overruns are the usual ones after adding
symbols — and re-run until CLEAN. Do not report success with a failing audit.

## Step 8 — provenance: who introduced each problem

Every finding gets attributed to its origin so the user can act on it (comment on the
PR, ping the author). Techniques in `references/provenance.md`; in short: find the
introducing commit with `git log BEFORE..origin/<main> -- <file>` (refine with
`-S'<symbol>'`), map it to a PR via the merge commits, extract ticket ids from branch
names in the merge subjects. Report both when available: ``commit `abc123` (PR #123,
PROJ-1234)``.

## Step 9 — report and commit

- Report to the user: merge status (hash, commit count, conflicts), pages touched (one
  line each), and a findings table: problem — where (`file:line`) — confidence
  (verified/reported) — introduced by (commit/PR/ticket). Separate **defects** from
  **behavior changes to confirm with product** (an intentional change and a regression
  can look identical in a diff — flag, don't accuse).
- Show the wiki diff summary and **ask before committing**. On confirmation, commit the
  wiki sync as its own docs commit following the repo's existing convention — inspect
  `git log --format='%B' -- <wiki-dir>` for the message format, language, and whether
  bodies/signatures are used, and match it. Never push unless explicitly asked.

## Boundaries

- **Docs only.** Never edit product source to "fix" a finding — findings go in the
  report; offer to spin off follow-up tasks instead.
- Never rebase, never force-push, never resolve source conflicts silently.
- Findings are reported once, in the report and the log entry — do not editorialize
  inside unrelated wiki pages.
