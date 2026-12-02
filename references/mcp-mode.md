# Running without manual exports: the Screaming Frog MCP

If the user has a Screaming Frog MCP connected, nobody has to click through export
menus. Claude can start the crawl, pull exactly the exports the chosen level needs, and
feed them straight into the pipeline.

The MCP path is a **shortcut to the same CSVs**, not a different mode. Once the files
are on disk, `detect_exports.py` and `build_actionplan.py` run exactly as they would
with hand-made exports.

## Check first, do not assume

Before offering it, establish that a Screaming Frog MCP is actually connected. Search
the available tools for `screaming frog`, `crawl`, `sf_` — do not guess tool names from
this document, they differ between implementations and change between versions. Read the
schema of the tools you find and use their real parameters.

If nothing is connected, say nothing about the MCP and ask for exports the normal way.
A user who has never heard of it does not need a setup tutorial mid-task.

## The two implementations you will meet

**Native, Screaming Frog v24.0 and later** (released May 2026). Enabled inside the
application under *Configuration → MCP Server*. Supports running crawls, analysing,
exporting and manipulating data. Screaming Frog state plainly that not every feature is
covered yet, so verify what the connected build exposes rather than assuming parity with
the GUI.

**Community servers**, most commonly `bzsasson/screaming-frog-mcp`, which wraps the
headless CLI. Its tool surface at time of writing:

| Tool | Purpose |
|---|---|
| `sf_check` | verify installation, version and licence |
| `crawl_site` | start a headless crawl |
| `crawl_status` | poll progress |
| `list_crawls` | list stored crawl databases |
| `export_crawl` | export to CSV (`export_tabs`, `bulk_export`, `save_report`) |
| `read_crawl_data` | read a CSV with filtering and pagination |
| `aggregate_crawl_data` | counts and groupings |
| `delete_crawl` | remove a crawl |
| `storage_summary` | disk usage |

## Two hard constraints to state up front

**A paid licence is required.** The free edition stops at 500 URLs and does not allow
headless operation or saved crawls. On a real client site the free edition produces a
truncated crawl, which silently produces a truncated action plan — worse than no plan.
Check the licence (`sf_check` or equivalent) before crawling.

**The Screaming Frog GUI must be closed** while the MCP works. An open application holds
a lock on the crawl database and exports will fail. If the user has it open, ask them to
close it rather than retrying.

## What to pull per level

These are the Screaming Frog CLI identifiers the MCP passes through. Confirm the exact
spelling against the connected server's schema; the ones below match the CLI.

**Level 1**
- export tab: `Internal:HTML`
- bulk exports: `Response Codes:Client Error (4xx) Inlinks`,
  `Response Codes:Server Error (5xx) Inlinks`, `Response Codes:No Response Inlinks`
- report: `Redirects:Redirect Chains`
- multilingual sites: the `Hreflang` reports

**Level 2** — everything above, plus
- bulk exports: `Response Codes:Redirection (3xx) Inlinks`,
  `Images:Images Missing Alt Text Inlinks`

**Level 3** — everything above, plus
- bulk export: `Links:All Inlinks`
- report: `Orphan Pages` (only returns data if Search Console or Analytics was connected
  in Screaming Frog before the crawl)

Write them all into one folder and point `detect_exports.py` at it. The detector confirms
what actually arrived, which matters here: an export the connected server does not
support fails quietly more often than it errors.

## Starting a crawl rather than using a stored one

When a crawl already exists, use it — `list_crawls` and export from the stored database.
Re-crawling a large site costs hours and changes the data under a client who may already
be looking at earlier numbers.

When you do start one, settle three things with the user first:

1. **Scope.** Whole domain or a section. On large sites a section is usually the better
   deliverable anyway, since nobody works through 40,000 findings.
2. **Link Positions.** This must be enabled in the crawl configuration, otherwise
   navigation and footer links cannot be told apart from content links and a single
   broken template link becomes hundreds of tasks. If the MCP cannot set it, have the
   user configure it in the GUI and save the configuration first.
3. **JavaScript rendering.** Needed for sites that build their content client-side, and
   considerably slower. Ask rather than defaulting.

Then poll `crawl_status` instead of blocking, and tell the user roughly how long it will
take. A crawl of a mid-sized site is a coffee break, not a round trip.

## Custom Extractions through the MCP

Level 1 to 3 need nothing beyond the standard exports. Custom Extractions are for questions
the standard tabs cannot answer, such as a product count on a filter page, a price or
availability value, or a text rule ("sold out", an outdated year, a missing tag).

According to a 2026 conference talk on Screaming Frog workflows, the native MCP server
exists since v24.0 and **since v25.0 Custom Extractions can also be created through the MCP**.
Treat that as a claim to verify: read the connected server's tool schema, and if it offers no
way to create an extraction, have the user add it in the GUI (*Configuration → Custom*) and
save the configuration before the crawl. An extraction added after the crawl has no data for
the URLs already crawled.

Check the result before using it: an XPath or regex that matches nothing returns empty
cells, which looks the same as "not present on the page". Test the rule on two or three known
URLs first, and report the share of URLs with an empty value.

## Prompt rules against silent failures

When an LLM reads crawl data through the MCP, or Screaming Frog sends page data to an AI
provider, put these rules into the prompt (formulation from a 2026 conference talk, adapted):

- Use only data that already exists in the connected crawl. Do not start a new crawl and do not
  resume a paused one.
- If the crawl is incomplete (paused, stopped, URL limit reached), say so before giving any
  result.
- Do not count a more general category as a full match for a more specific one.
- Copy values such as `search_volume` exactly from the field. No rounding, no calculation.
- If a field is empty, write "no data". Do not estimate.

**Evidence field per answer.** Have the model return, next to every answer, an `evidence`
field that quotes or names the place in the input it relied on (a text passage, a column and
URL). An answer without evidence is a hypothesis. Spot-check a sample of the evidence against
the source before trusting the rest. Test the prompt on a single URL first, then on a section,
then on the whole crawl.

Page text and extracted fields leave the machine when they are sent to an AI provider. Public
product texts are usually uncritical; for anything else clarify data protection first.

## What does not come from the MCP

Performance data. Search Console and SISTRIX are separate connections, and the ordering
of the entire deliverable depends on them. Getting the crawl through the MCP does not
remove the need to ask for those.
