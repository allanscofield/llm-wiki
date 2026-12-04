# llm-wiki

Living project memory for coding agents. This Claude Code plugin packages the **llm-wiki** pattern: a markdown wiki, viewed in Obsidian, that the agent itself writes, cross-links, and keeps current alongside the code.

## Install

In Claude Code:

```
/plugin marketplace add allanscofield/llm-wiki
/plugin install llm-wiki@llm-wiki
```

Or from the terminal:

```bash
claude plugin marketplace add allanscofield/llm-wiki
claude plugin install llm-wiki@llm-wiki
```

To update later: `/plugin marketplace update llm-wiki`.

## What's in the plugin

| Skill | When to use it | Example requests |
|---|---|---|
| `llm-wiki` | Create the wiki from scratch, migrate loose docs into the pattern, or audit whether an existing wiki follows it | "create the wiki for this project", "document this repo in Obsidian", "audit the wiki" |
| `wiki-sync` | After a merge on the main branch: review the diff, update the affected pages, and report problems with their origin (commit/PR) | "sync the wiki after the merge", "update the wiki with develop" |

Both skills also trigger on the same requests in Portuguese.

`skills/llm-wiki/scripts/audit.py` runs the mechanical checks on a wiki (frontmatter, links, orphans, pairs, aliases, tags, log format). It only needs Python 3:

```bash
python3 skills/llm-wiki/scripts/audit.py docs/
```

## The pattern in 30 seconds

- **Three layers:** the code is the source of truth; the wiki is what the agent writes; the `AGENTS.md` inside the wiki is the schema that governs it all.
- **Three operations:** *ingest* (new information lands in the pages), *query* (questions routed through the frontmatter; good answers become pages), and *lint* (periodic upkeep).
- **`index.md`** is the catalog; **`log.md`** is the append-only history (`## [YYYY-MM-DD] type | title`).
- **A frontmatter contract** on every page (`type`, `area`, `verified`, `aliases`, `tags`...): the agent finds pages with grep, no vector database.
- **Obsidian** as the reader: wikilinks, Bases (`wiki.base`) with views that never go stale, and one hub per domain.
- **An entry gate** in the repo-root `CLAUDE.md` / `AGENTS.md`: the agent reads the pages the task needs before editing code. Without it, the wiki tends to become documentation nobody reads.

## Getting started in a project

1. Install the plugin.
2. At the repository root, ask: *"create the wiki for this project using the llm-wiki pattern"*. The skill asks one round of questions (where the wiki lives, its language, whether it becomes the canonical memory, which platforms) and creates the skeleton plus the four structural pages.
3. Open the wiki folder as a vault in Obsidian.
4. Add domains one at a time (*"survey the payments module"*), never dozens of shallow pages at once.
5. After each merge on the main branch, run `wiki-sync`.

## See the agents use it

**[Agents Monitor](https://github.com/allanscofield/agents-monitor)** is a companion plugin: a live panel next to the chat that shows the main session, its subagents, and the advisor, and lights up each wiki page as an agent reads or edits it. It is the quickest way to check that your agents really read the wiki before they write code.

## Evals

`evals/` holds three sample projects (bootstrap, an audit with planted defects, and a migration of loose docs) and the cases in `evals/llm-wiki.evals.json`. Before running them, turn each fixture into a git repository (`git init && git add -A && git commit -m fixture`), because the migration case uses the history.

## Origin

The pattern starts from the idea of an LLM-maintained wiki in place of RAG: knowledge is compiled once and kept current, instead of being rediscovered on every question. This model was distilled from a production wiki for a large mobile app, which grew past 80 pages and 400 log entries in five months, written by more than 20 people.

## License

[MIT](LICENSE)
