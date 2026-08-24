---
name: froggy-bottom-line
description: Turns a Screaming Frog crawl into role-specific, prioritised action plans that people without SEO knowledge can actually execute. Use this whenever someone wants to hand crawl findings to a client, an editor, a working student, an internal IT contact or an external agency — including phrases like "prepare the Screaming Frog export for the client", "turn this crawl into a to-do list", "SF-Export für den Kunden aufbereiten", "Fehlerliste zum Abarbeiten", "wer soll welche Crawl-Fehler beheben", "action plan from crawl", "broken links with the pages they sit on", "prioritise crawl errors by relevance", or when a folder of Screaming Frog exports appears together with the wish for a deliverable. Also use it to work out which exports are needed for a given depth of analysis.
license: MIT
---

# Froggy Bottom Line

A crawl report tells you what is broken. It does not tell anyone what to do about it.

The standard Screaming Frog export lists a dead URL but not the pages that link to it,
so the person fixing it has nowhere to start. It ranks nothing, so a broken link on the
most valuable page of the site sits below an alt text on a page nobody visits. And it
speaks in status codes to people who do not read status codes.

This skill closes that gap: it produces one workbook per recipient, every row a single
piece of work, ordered by what actually pays off, written in plain language.

## What it is not

Not an audit and not a report. It produces **work**, not findings. Anything that needs
a strategic decision is separated out into a decision list for whoever is allowed to
make that call, and never handed to the person implementing.

---

## Workflow

Work through these four steps in order. Do not skip step 1 or 2 — the whole output
depends on them.

### Step 1 — Ask who receives this

Never assume. Ask which recipients the consultant needs, and offer the four roles.
Multiple answers are normal; one file is produced per role selected.

| Role | Gets | Typical person |
|---|---|---|
| `editor` | everything changeable in the CMS: links in content, titles, descriptions, headings, alt texts | editor, working student, content manager |
| `tech` | server, status codes, sitemap, redirect rules, hreflang | internal IT, hosting contact |
| `agency` | templates, shared building blocks, system-level issues | external agency, developers |
| `lead` | decisions to be made before implementation starts | client's SEO lead, or the consultant |

Ask in the language the user is writing in. Recommend `editor` plus `lead` as the
minimum: without `lead` nobody resolves the open link targets, and the editor stalls.

### Step 2 — Ask for the level

Levels build on each other: 2 contains 1, 3 contains 1 and 2. Offer them with these
short descriptions.

**Level 1 — hard errors.** Broken links (4xx, 5xx, no response) including every page
they sit on, pages without content, missing titles, missing headings, redirect chains
and loops, hreflang if the site is multilingual. Plus a relevance verdict on every
affected page: anything with no optimisation history, no performance data and no index
presence is flagged rather than fixed, with a noindex recommendation where a near
duplicate exists.

**Level 2 — metadata, headings, images.** Everything from level 1 plus titles, meta
descriptions, heading structure and image alternative texts, clustered by topic.
Optionally with ready-made copy (see step 5).

**Level 3 — internal linking and architecture.** Everything above plus: does internal
linking actually reach the pages that earn money, do links come from body text or only
from navigation, orphan pages, click depth, and where link equity leaks away.

### Step 3 — Establish the data basis

Performance data decides the ordering, so get it before building.

1. **Search Console is the primary source.** Pull it through the MCP if one is
   connected (`list_sites`, then page-level rows for the last 90 days) and save it as
   CSV or JSON. If there is no MCP, ask for a GSC export with pages, clicks and
   impressions.
2. **SISTRIX is optional** and only a second opinion. Use it through the MCP if
   available, mainly for pages with no GSC data at all.
3. **If neither exists**, say so plainly. The scripts fall back to internal links and
   click depth, which is a proxy and nothing more, and the workbook states this.

Never invent relevance. A wrong priority sends the work to the wrong pages.

### Step 4 — Get the crawl data

**First check whether a Screaming Frog MCP is connected.** Search the available tools
for `screaming frog`, `crawl` or `sf_`. If one is there, offer the short route:

> You have Screaming Frog connected. I can pull the exports myself, or start a fresh
> crawl — no manual exporting needed. Is there a recent crawl I should use, or shall I
> crawl now?

Then follow `references/mcp-mode.md`: verify the licence, have the user close the
Screaming Frog GUI (it locks the crawl database), pull the exports for the chosen level
into one folder, and continue below as normal. Do not invent tool names — read the
schemas of the tools that are actually connected. Prefer an existing crawl over a new
one; re-crawling a large site costs hours and moves the numbers under a client who may
already be looking at them.

If no MCP is connected, ask for exports the normal way and say nothing about it.

Run the detector on whatever folder you end up with, it is faster than asking:

```bash
python3 scripts/detect_exports.py <folder> --level 2 --lang de
```

It identifies every file by its **column signature, not its file name**, so the
Screaming Frog UI language does not matter and renamed files are still recognised. It
prints what is present, what is missing, and the exact menu path for each missing
export in German and English.

If the user has no exports yet, or asks what is needed, give them the list from
`references/exports.md` for the chosen level. Two things to flag every time:

- **Link Positions must be enabled** (Configuration → Spider → Extraction). Without
  that column, navigation and footer links cannot be told apart from content links,
  and a single broken footer link turns into hundreds of separate tasks.
- Export as **CSV in UTF-8**.

The user may also simply drop a folder holding *all* their exports. That works fine:
the detector picks out what it needs and names what is missing.

### Step 5 — Build

```bash
python3 scripts/build_actionplan.py <folder> \
  --level 2 --lang de --roles editor,lead \
  --gsc gsc_pages.csv --out ./out --client "Client name"
```

Output language follows the client, not the consultant: `--lang de` for a German
recipient, `--lang en` for an English one. Report back what was produced per role, and
name anything the analysis flagged in `notes` — a shared broken block is worth
mentioning explicitly, it is usually the largest single lever.

---

## Optional: ready-made copy for level 2

Only offer this when level 2 or 3 was chosen, and only when asked. Writing titles and
descriptions is a separate piece of work and it consumes real budget.

Ask for the scope and say plainly what it costs:

> Shall I draft the actual titles and descriptions? Top 50, top 100, or all of them?
> Each one needs a SERP analysis, so this is significantly more token spend than the
> rest — the top 50 usually cover most of the traffic.

For every page in scope, run the **SXO skill**
(<https://github.com/tools-enerix/claude-sxo-skill>) rather than writing from
intuition: it derives the user story from the live SERP and matches it against the
target page. Use performance data through the MCP wherever it is available, so the
draft is aimed at the query the page actually ranks for.

Everything produced this way lands in the workbook flagged `approval needed = yes`. It
is a draft for editorial sign-off, never an instruction.

---

## Rules that hold in every run

- **Never guess a link target.** A proposal is `safe` only when the visible link text
  supports it. Everything else is `check` or `open` and goes to the decision list. A
  wrong confident proposal is worse than an empty cell.
- **Decide once, implement many times.** One broken address sitting in forty links is
  one decision for the lead, then forty mechanical edits. Never make the implementer
  decide.
- **Drop pages with no visibility.** They belong on the decision list as noindex
  candidates, not in anybody's task list.
- **Look for the shared block.** Before listing hundreds of rows, check whether they
  trace back to one template. The scripts do this automatically and report it.
- **Say what not to touch.** Every workbook carries a list of things that look like
  errors but are not, so nobody burns a week on brand suffixes in titles.
- **Separate approval from execution.** Two clearly marked classes, never mixed.

## Files

| Path | Purpose |
|---|---|
| `scripts/detect_exports.py` | classify a folder, report missing exports with menu paths |
| `scripts/build_actionplan.py` | build one workbook per role |
| `scripts/lib/columns.py` | language-agnostic export detection and column mapping |
| `scripts/lib/relevance.py` | relevance classes from GSC/SISTRIX, noindex candidates |
| `scripts/lib/matching.py` | replacement-URL resolution, shared-block detection |
| `scripts/lib/findings.py` | the finding catalogue with all plain-language wording |
| `scripts/lib/analyze.py` | exports to findings |
| `scripts/lib/workbook.py` | themed Excel output |
| `references/exports.md` | which export for which level, German and English menu paths |
| `references/roles.md` | who gets which finding and why |
| `references/prioritisation.md` | how relevance and priority are derived |
| `references/mcp-mode.md` | pulling the crawl through a Screaming Frog MCP instead of manual exports |
| `config/theme.json` | output colours, Screaming Frog palette by default |
| `examples/make_fixtures.py` | generate sample crawls in both UI languages |

## Theming

The workbooks ship in the Screaming Frog palette. To brand them for your own agency,
copy `config/theme.morefire.json` as a starting point and pass `--theme yourfile.json`.

## Requirements

Python 3.9+ and `openpyxl`. Nothing else.

---

Built by [Martin Weber](https://www.linkedin.com/in/martinweber-search/) ·
[github.com/machtiiin](https://github.com/machtiiin)

If this saved you an afternoon of spreadsheet work:
[buy me a coffee](https://buymeacoffee.com/machtiiin).
