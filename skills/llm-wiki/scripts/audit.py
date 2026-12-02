#!/usr/bin/env python3
"""Mechanical conformance audit for an llm-wiki Obsidian vault.

Usage:
    python3 audit.py <wiki-dir> [--platforms web,mobile]

Checks the machine-verifiable layer of the llm-wiki model:
frontmatter contract, H1s, link style, wikilink resolution, orphans,
index coverage, pair reciprocity/evenness, alias uniqueness, tag axes,
callout validity, log format. Exits 0 when clean, 1 on any FAIL.
Informational sections (mermaid, staleness) never fail.
"""
import argparse
import glob
import os
import re
import sys
from collections import defaultdict

LOG_TYPES = {"bootstrap", "ingest", "query", "lint", "project"}
FORBIDDEN_TAG_AXES = {"type", "area", "platform", "platforms"}
VALID_CALLOUTS = {
    "note", "abstract", "summary", "tldr", "info", "todo", "tip", "hint",
    "important", "success", "check", "done", "question", "help", "faq",
    "warning", "caution", "attention", "failure", "fail", "missing",
    "danger", "error", "bug", "example", "quote", "cite",
}
PAGE_TYPES = {"core", "ui", "hub", "architecture", "pattern", "process", "meta"}

failures = []


def section(title):
    print("=" * 70)
    print(title)
    print("=" * 70)


def report(ok, ok_msg, fail_msg):
    if ok:
        print(f"  PASS — {ok_msg}")
    else:
        print(f"  FAIL — {fail_msg}")
        failures.append(fail_msg)


def parse_frontmatter(txt):
    """Return (frontmatter dict, body). Tolerates missing frontmatter."""
    if not txt.startswith("---\n"):
        return None, txt
    end = txt.find("\n---", 4)
    if end == -1:
        return None, txt
    fm, keys_seen, dup = {}, set(), []
    for line in txt[4:end].splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if k in keys_seen:
                dup.append(k)
            keys_seen.add(k)
            fm[k] = v
    fm["__dup_keys__"] = dup
    return fm, txt[end + 4:]


def strip_code(body):
    """Remove fenced code blocks and inline code so examples don't count as links."""
    out, in_fence = [], False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(re.sub(r"`[^`]*`", "", line))
    return "\n".join(out)


def flow_list(value):
    """Parse a flow-style YAML list: [a, b c, "d"] -> ['a', 'b c', 'd']."""
    v = value.strip().lstrip("[").rstrip("]")
    return [t.strip().strip('"').strip("'") for t in v.split(",") if t.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wiki_dir")
    ap.add_argument("--platforms", default=None,
                    help="comma-separated platform vocabulary to enforce (e.g. web,mobile)")
    args = ap.parse_args()

    docs = os.path.abspath(args.wiki_dir)
    platform_vocab = set(args.platforms.split(",")) if args.platforms else None

    files = sorted(glob.glob(os.path.join(docs, "*.md")))
    if not files:
        print(f"No .md files found in {docs}")
        sys.exit(1)

    pages = {}
    for path in files:
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as fh:
            txt = fh.read()
        fm, body = parse_frontmatter(txt)
        pages[name] = {"path": path, "txt": txt, "fm": fm, "body": body,
                       "clean": strip_code(body)}
    names = set(pages)
    base_files = {os.path.basename(p) for p in glob.glob(os.path.join(docs, "*.base"))}

    section(f"1. PAGES — {len(pages)} .md files in {docs}")
    print("  " + ", ".join(sorted(pages)))

    # 2. Frontmatter contract -------------------------------------------------
    section("2. FRONTMATTER — required keys, formats")
    problems = []
    for name, p in pages.items():
        if p["fm"] is None:
            problems.append(f"{name}: no frontmatter block")
            continue
        if p["fm"]["__dup_keys__"]:
            problems.append(f"{name}: duplicate keys {p['fm']['__dup_keys__']}")
        for key in ("type", "area", "verified"):
            if key not in p["fm"]:
                problems.append(f"{name}: missing '{key}'")
        t = p["fm"].get("type", "")
        if t and t.split("#")[0].strip() not in PAGE_TYPES:
            problems.append(f"{name}: unknown type '{t}'")
        v = p["fm"].get("verified", "")
        if v and not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
            problems.append(f"{name}: malformed verified '{v}'")
        if platform_vocab and "platforms" in p["fm"]:
            toks = set(flow_list(p["fm"]["platforms"]))
            bad = toks - platform_vocab
            if bad:
                problems.append(f"{name}: platforms {sorted(bad)} outside vocabulary")
    for msg in problems:
        print(f"    {msg}")
    report(not problems, "all pages honor the frontmatter contract",
           f"{len(problems)} frontmatter problem(s)")

    # 3. Single H1 ------------------------------------------------------------
    section("3. H1 — exactly one per page")
    bad = []
    for name, p in pages.items():
        in_fence, h1 = False, 0
        for line in p["body"].splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence and re.match(r"^# \S", line):
                h1 += 1
        if h1 != 1:
            bad.append(f"{name} has {h1} H1s")
    for msg in bad:
        print(f"    {msg}")
    report(not bad, "every page has exactly one H1", f"{len(bad)} page(s) violate single-H1")

    # 4. Residual markdown inter-page links ------------------------------------
    section("4. LINK STYLE — no markdown .md links between pages (outside code)")
    bad = []
    for name, p in pages.items():
        for m in re.finditer(r"\[[^\]]+\]\(([^)]+\.md)\)", p["clean"]):
            bad.append(f"{name}: [..]({m.group(1)})")
    for msg in bad:
        print(f"    {msg}")
    report(not bad, "no residual markdown page links", f"{len(bad)} markdown link(s) should be wikilinks")

    # 5. Wikilink resolution + inbound map -------------------------------------
    section("5. WIKILINKS — every target resolves")
    broken, inbound = [], defaultdict(set)
    for name, p in pages.items():
        for m in re.finditer(r"!?\[\[([^\]]+)\]\]", p["clean"]):
            target = m.group(1).split("|")[0].split("#")[0].strip()
            if not target:
                continue  # same-page heading link
            if target in base_files or target.endswith(".base"):
                if target not in base_files:
                    broken.append(f"{name}: [[{m.group(1)}]] (missing .base file)")
                continue
            if target in names:
                if target != name:
                    inbound[target].add(name)
            else:
                broken.append(f"{name}: [[{m.group(1)}]]")
    for msg in broken:
        print(f"    {msg}")
    report(not broken, "all wikilink targets resolve", f"{len(broken)} broken wikilink(s)")

    # 6. Orphans ---------------------------------------------------------------
    section("6. ORPHANS — every page has an inbound link")
    orphans = [n for n in sorted(names) if n != "index" and not inbound.get(n)]
    for n in orphans:
        print(f"    {n}")
    report(not orphans, "no orphan pages", f"{len(orphans)} orphan page(s)")

    # 7. Index coverage ----------------------------------------------------------
    section("7. INDEX — every page catalogued")
    if "index" in pages:
        idx_targets = {m.group(1).split("|")[0].split("#")[0].strip()
                       for m in re.finditer(r"!?\[\[([^\]]+)\]\]", pages["index"]["clean"])}
        missing = [n for n in sorted(names) if n != "index" and n not in idx_targets]
        for n in missing:
            print(f"    not in index: {n}")
        report(not missing, "index catalogs every page", f"{len(missing)} page(s) missing from index")
    else:
        report(False, "", "index.md not found")

    # 8. Pair reciprocity + evenness ----------------------------------------------
    section("8. PAIRS — reciprocal, even count")
    pair_of = {}
    for name, p in pages.items():
        if p["fm"] and "pair" in p["fm"]:
            m = re.search(r"\[\[([^\]]+)\]\]", p["fm"]["pair"])
            if m:
                pair_of[name] = m.group(1).split("|")[0].strip()
    bad = []
    for name, target in pair_of.items():
        if target not in names:
            bad.append(f"{name} -> [[{target}]] (target missing)")
        elif pair_of.get(target) != name:
            bad.append(f"{name} -> [[{target}]] not reciprocal (target's pair: {pair_of.get(target)})")
    if len(pair_of) % 2 != 0:
        bad.append(f"pair count {len(pair_of)} is odd — reciprocal pairs must be even")
    print(f"  {len(pair_of)} paired page(s) = {len(pair_of)//2} pair(s)")
    for msg in bad:
        print(f"    {msg}")
    report(not bad, "all pairs reciprocal, count even", f"{len(bad)} pair problem(s)")

    # 9. Alias uniqueness ------------------------------------------------------------
    section("9. ALIASES — unique wiki-wide, <=8 per page")
    owners = defaultdict(list)
    too_many = []
    for name, p in pages.items():
        if p["fm"] and "aliases" in p["fm"]:
            aliases = flow_list(p["fm"]["aliases"])
            if len(aliases) > 8:
                too_many.append(f"{name}: {len(aliases)} aliases (>8)")
            for a in aliases:
                owners[a.lower()].append(name)
    dups = {a: v for a, v in owners.items() if len(v) > 1}
    for a, v in dups.items():
        print(f"    duplicate '{a}': {v}")
    for msg in too_many:
        print(f"    {msg}")
    report(not dups and not too_many, "aliases unique and within budget",
           f"{len(dups)} duplicate alias(es), {len(too_many)} page(s) over budget")

    # 10. Tag axes -------------------------------------------------------------------
    section("10. TAGS — no property-axis leakage")
    leaked = []
    for name, p in pages.items():
        if p["fm"] and "tags" in p["fm"]:
            for tag in flow_list(p["fm"]["tags"]):
                axis = tag.split("/")[0]
                if axis in FORBIDDEN_TAG_AXES:
                    leaked.append(f"{name}: tag '{tag}'")
    for msg in leaked:
        print(f"    {msg}")
    report(not leaked, "no type/area/platform tags", f"{len(leaked)} leaked property-axis tag(s)")

    # 11. Callouts --------------------------------------------------------------------
    section("11. CALLOUTS — valid Obsidian types")
    counts, invalid = defaultdict(int), []
    for name, p in pages.items():
        in_fence = False
        for line in p["body"].splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^>\s*\[!([A-Za-z]+)\]", line)
            if m:
                ct = m.group(1).lower()
                counts[ct] += 1
                if ct not in VALID_CALLOUTS:
                    invalid.append(f"{name}: [!{ct}]")
    total = sum(counts.values())
    print(f"  {total} callout(s): {dict(sorted(counts.items(), key=lambda x: -x[1]))}")
    for msg in invalid:
        print(f"    {msg}")
    report(not invalid, "all callout types valid", f"{len(invalid)} invalid callout type(s)")

    # 12. Mermaid (informational) -----------------------------------------------------
    section("12. MERMAID — informational")
    mer = [(n, len(re.findall(r"```mermaid", p["txt"]))) for n, p in pages.items()
           if "```mermaid" in p["txt"]]
    print(f"  pages with mermaid: {mer or 'none'}")

    # 13. Log format --------------------------------------------------------------------
    section("13. LOG — grep-parseable, known types")
    if "log" in pages:
        logtxt = pages["log"]["txt"]
        headers = re.findall(r"^## (.+)$", logtxt, re.M)
        malformed = [h for h in headers
                     if not re.match(r"^\[\d{4}-\d{2}-\d{2}\] \w+ \| ", h)]
        entry_types = re.findall(r"^## \[\d{4}-\d{2}-\d{2}\] (\w+) \| ", logtxt, re.M)
        unknown = sorted({t for t in entry_types if t not in LOG_TYPES})
        by_type = defaultdict(int)
        for t in entry_types:
            by_type[t] += 1
        print(f"  {len(entry_types)} entries: {dict(by_type)}")
        for h in malformed:
            print(f"    malformed header: ## {h}")
        for t in unknown:
            print(f"    unknown type: {t}")
        report(not malformed and not unknown, "log entries well-formed",
               f"{len(malformed)} malformed header(s), {len(unknown)} unknown type(s)")
    else:
        report(False, "", "log.md not found")

    # 14. Staleness (informational) --------------------------------------------------------
    section("14. STALENESS — verified date distribution (informational)")
    dist = defaultdict(list)
    for name, p in pages.items():
        if p["fm"]:
            dist[p["fm"].get("verified", "?")].append(name)
    for date in sorted(dist):
        print(f"  {date}: {len(dist[date])} page(s)")

    # Summary ------------------------------------------------------------------------------
    print()
    section(f"RESULT — {'CLEAN' if not failures else f'{len(failures)} FAILURE(S)'}")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
