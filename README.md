# Froggy Bottom Line

**Turn a Screaming Frog crawl into work someone can actually do.**

A Claude Code skill that converts crawl exports into role-specific, prioritised action
plans for people who do not use SEO tools and should not have to.

---

## The problem

You hand a client the Screaming Frog export. It contains:

- a list of broken URLs, but **not the pages that link to them**, so nobody knows where
  to go and fix anything
- no priority, so a dead link on the highest-traffic page of the site sits underneath a
  missing alt text on a page nobody visits
- status codes, canonicals and indexability, to a person who has never heard of any of them

Two weeks later nothing has been done, and it was not laziness.

## What this produces

One Excel workbook **per recipient**, each row a single piece of work:

- **the page you open**, not just the thing that is broken
- the visible link text, so it can be found on the page
- clicks over the last 90 days, so the order means something
- a plain-language instruction and a *done when* criterion
- a proposed replacement URL with an honest confidence flag
- a clear split between "just do this" and "this needs sign-off first"

Plus the things a good consultant does by hand and usually has no time for: dead links
traced back to the one shared template that causes them, pages without search visibility
pulled out of the task list and onto a decision list, and a *do not touch this* section
so nobody spends a week shortening titles that were meant to be long.

## Roles

| Role | Receives |
|---|---|
| `editor` | everything changeable in the CMS |
| `tech` | server, status codes, sitemap, redirects, hreflang |
| `agency` | templates, shared blocks, system-level work |
| `lead` | the decisions that have to happen before the rest can start |

## Levels

Each level contains the ones below it.

1. **Hard errors** — 4xx/5xx, empty pages, missing titles and headings, redirect chains,
   hreflang, plus a relevance verdict with noindex recommendations
2. **Metadata, headings, images** — titles, descriptions, heading structure, alt texts;
   optionally with ready-drafted copy via the
   [SXO skill](https://github.com/tools-enerix/claude-sxo-skill)
3. **Internal linking and architecture** — does linking reach the pages that earn, body
   text vs navigation, orphans, click depth, where link equity leaks

## Install

```bash
git clone https://github.com/machtiiin/froggy-bottom-line.git
cd froggy-bottom-line && ./install.sh
```

Then in Claude Code: *"prepare this Screaming Frog export for the client"*.

Requires Python 3.9+ and `openpyxl`.

## Use it directly

```bash
# what have I got, and what is missing for level 2?
python3 scripts/detect_exports.py ./exports --level 2 --lang en

# build the workbooks
python3 scripts/build_actionplan.py ./exports \
  --level 2 --lang en --roles editor,lead \
  --gsc gsc_pages.csv --out ./out --client "Client name"
```

Try it without a crawl of your own:

```bash
python3 examples/make_fixtures.py
python3 scripts/build_actionplan.py examples/fixtures/crawl_en --level 3 --lang en \
  --gsc examples/fixtures/crawl_en/gsc_pages.csv --out ./out --client "Example Lab"
```

## Language

Exports are identified by their **column signature, not their file name**, so it makes
no difference whether Screaming Frog runs in German, English or another language, and
renamed files still work. Output is generated in German or English via `--lang`; adding
a language means adding its strings to `scripts/lib/findings.py`.

## Theming

Workbooks ship in the Screaming Frog palette. A second palette,
`config/theme.froggy-bottom-line.json`, uses a red accent for deliverables that should
not look like a tool export. To brand them as your own, copy either file, adjust the
colours and pass `--theme yourfile.json`.

## Two things worth knowing before you run it

**Enable Link Positions** in Screaming Frog before crawling (Configuration → Spider →
Extraction). Without that column a broken footer link appearing on 800 pages becomes 800
tasks instead of one.

**Bring performance data.** Search Console page data drives the entire ordering. Without
it the tool falls back to click depth and internal links, which is a proxy, and every
workbook produced that way says so on its first sheet.

## Licence

MIT.

---

Built by [Martin Weber](https://www.linkedin.com/in/martinweber-search/) ·
[github.com/machtiiin](https://github.com/machtiiin)

If this saved you an afternoon of spreadsheet work:
[buy me a coffee](https://buymeacoffee.com/machtiiin).
