# Provenance — attributing a finding to its commit / PR / ticket

Every finding in the report needs an origin: the user acts on findings by commenting on
the PR or pinging the author, so "there's a bug in file X" without provenance is half a
finding. All lookups happen inside the merge window `BEFORE..origin/<MAIN>`.

## The recipes

**PRs that landed in the window** (merge-commit repos):

```bash
git log --merges --first-parent --oneline BEFORE..origin/MAIN
# subjects look like: "Merge pull request #123 from org/feature/PROJ-1234-slug"
```

**Squash-merge repos** have no merge commits — the PR number is usually in the subject
itself (`feat: something (#123)`):

```bash
git log --oneline BEFORE..origin/MAIN | grep -E '\(#[0-9]+\)'
```

**Commits that touched a file:**

```bash
git log --oneline BEFORE..origin/MAIN -- <path>
```

**The commit that introduced a specific symbol or line** (when several commits touched
the file):

```bash
git log -S'<symbol>' --oneline BEFORE..origin/MAIN -- <path>   # added/removed the string
git log -G'<regex>'  --oneline BEFORE..origin/MAIN -- <path>   # any diff line matching
git blame -L <start>,<end> origin/MAIN -- <path>                # who owns the lines now
```

**Map a commit to the PR that brought it in** (merge-commit repos): the first merge on
the ancestry path from the commit to main:

```bash
git log --merges --ancestry-path <sha>..origin/MAIN --oneline | tail -1
```

**Sanity-check the mapping** before reporting it — a wrong PR attribution is worse than
none:

```bash
git merge-base --is-ancestor <sha> <merge-sha> && echo ok
```

**Ticket id**: parse the branch name in the merge subject
(`from org/feature/PROJ-1234-express-checkout` → `PROJ-1234`); squash repos often carry it
in the subject prefix instead.

## Reporting format

Always report the most specific chain available, most specific first:

> `CheckoutViewModel.swift:280` — flag never gates the CTA — **verified** — introduced
> by commit `1a2b3c4d5e` (PR #123, PROJ-1234)

If the commit → PR mapping is ambiguous (rebased history, cherry-picks), report the
commit alone and say the PR could not be attributed — do not guess.
