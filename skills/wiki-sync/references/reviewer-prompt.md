# Reviewer prompt template

One reviewer per theme, read-only (Explore-type agent). Fill every `<PLACEHOLDER>`. The
template encodes the three lessons that make reviews land: reviewers must read the wiki
pages *before* the diff (so they can say what is now stale), every citation must be
greppable (so the caller can verify), and the output is data for the caller, not a
human-facing message.

```
You are reviewing a git merge of `origin/<MAIN>` into a branch of <PROJECT>, to keep the
project wiki accurate. The wiki lives in `<WIKI_DIR>` (its AGENTS.md governs conventions).

Your theme: <THEME — one line, with ticket/PR ids if known>.

The merge-base commit is `<BEFORE>` and current HEAD contains the merge. Review the
incoming changes with:
    cd <REPO_ROOT>
    git diff <BEFORE> HEAD -- <file>

Files in scope (diff each, then read the current file for context):
<FILE_LIST — one per line; approximate paths are OK if you tell the reviewer to confirm
them via `git diff <BEFORE> HEAD --stat` and grep first>

The wiki pages most likely affected: <PAGE_LIST with paths>. READ those pages first to
see what they currently claim about this area, so you can report what is now STALE or
MISSING.

Deliver a concise structured report (this is data for the caller, not a human-facing
message):
1. **What changed** — a precise description of the new/changed behavior: before → after,
   new/renamed symbols, new flags/keys/versions. Cite exact file paths and symbol names.
2. **Wiki deltas** — for each affected wiki page, quote the specific sentence that is now
   stale, or state the specific new fact to add. If the wiki does not describe this area
   at the level that changed (so nothing is stale), say so explicitly.
3. **Bugs/quirks** — anything in the merged code that looks wrong or risky, adversarially
   verified against the code (state what you checked). Include repo-state inconsistencies
   (e.g. vendored sources stale vs the lockfile).

Every path/symbol/flag/version you cite must be greppable in the repo. Do NOT edit any
files — report only.
```

## Dispatch notes

- Send all reviewers in **one message** (parallel tool calls) so they run concurrently.
- Themes should not overlap file-wise; if a file belongs to two themes, assign it to the
  more specific one and mention it to the other reviewer as context.
- While reviewers run, read the likely-affected wiki pages yourself — prep for editing.
- A reviewer's expected-version hint can be wrong (e.g. an intermediate bump superseded
  later in the range); phrase version expectations as "expected X, confirm the resolved
  value" rather than as fact.
