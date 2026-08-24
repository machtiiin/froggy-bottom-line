# Which exports are needed

Menu paths are given in English and German. The detector recognises files by their
column signature, so the file names do not matter and neither does the UI language —
these paths are only there so the client knows what to click.

## Before crawling: two settings that decide the quality

**Link Positions** — Configuration → Spider → Extraction → *Link Positions*
(Konfiguration → Spider → Extraktion → *Link-Positionen*).

This is the single most important setting. It records whether a link sits in the
navigation, the footer, a sidebar or the body text. Without it a broken footer link
that appears on 800 pages becomes 800 separate tasks instead of one, and the analysis
cannot tell a template problem from an editorial one. If a crawl arrives without this
column, a re-crawl is usually worth the time.

**Export encoding** — CSV in UTF-8. Anything else mangles accented characters.

---

## Level 1 — hard errors

| Export | English menu path | German menu path |
|---|---|---|
| Internal pages | Tab **Internal** → filter **HTML** → *Export* | Reiter **Interne** → Filter **HTML** → *Export* |
| Broken link occurrences | **Bulk Export → Response Codes → Client Error (4xx) Inlinks**, plus *Server Error (5xx) Inlinks* and *No Response Inlinks* | **Massenexport → Antwortcodes → Client-Fehler (4xx) Inlinks**, dazu *Server-Fehler (5xx) Inlinks* und *Keine Antwort Inlinks* |
| Redirect chains *(optional)* | **Reports → Redirects → Redirect Chains** | **Berichte → Weiterleitungen → Weiterleitungsketten** |
| Hreflang *(multilingual sites only)* | **Reports → Hreflang →** all reports | **Berichte → Hreflang →** alle Berichte |

Newer versions offer a combined export covering 4xx, 5xx and no-response inlinks in one
file. That works too, the analysis splits it by status code.

### Why the inlinks exports and not the tab exports

The tab export lists the broken address. The **inlinks** export lists the broken address
*plus every page that links to it, the visible link text, and the position in the page*.
Only the second one can be worked on. This is the single most common mistake when
handing crawl data to a client.

---

## Level 2 — metadata, headings, images

Everything from level 1, plus:

| Export | English menu path | German menu path |
|---|---|---|
| Links pointing at redirects | **Bulk Export → Response Codes → Redirection (3xx) Inlinks** | **Massenexport → Antwortcodes → Weiterleitung (3xx) Inlinks** |
| Images without alt text | **Bulk Export → Images → Images Missing Alt Text Inlinks** | **Massenexport → Bilder → Bild-Inlinks mit fehlendem Alt-Attribut und Alternativtext** |
| Image sizes *(optional)* | Tab **Images** → *Export* | Reiter **Bilder** → *Export* |

Titles, meta descriptions and headings are **not** separate exports. They are all in the
internal HTML export from level 1, and duplicates are computed from it. Asking a client
for twelve filtered tab exports when one file contains everything is a good way to lose
their patience.

---

## Level 3 — internal linking and architecture

Everything above, plus:

| Export | English menu path | German menu path |
|---|---|---|
| All internal links | **Bulk Export → Links → All Inlinks** | **Massenexport → Links → Alle Inlinks** |
| Orphan pages *(optional)* | **Reports → Orphan Pages** | **Berichte → Orphan Pages** |

*All Inlinks* is large — on a 50,000 URL crawl it runs into millions of rows and hundreds
of megabytes. Warn the client before they click it, and consider limiting the crawl to
the relevant sections instead.

*Orphan Pages* only contains anything if Search Console or Analytics was connected in
Screaming Frog before the crawl (Configuration → API Access). Without that connection
the report is empty, which is not the same as having no orphan pages.

---

## Performance data

Not a Screaming Frog export, but required for the ordering.

- **Search Console**: a page-level export for the last 90 days with clicks and
  impressions. Through the MCP, or manually from the Search Console UI
  (Performance → Pages → Export). CSV or JSON both work.
- **SISTRIX** *(optional)*: a URL-level export, used as a second opinion for pages with
  no Search Console data.

Without either, ordering falls back to internal links and click depth. That is a proxy,
and every workbook produced that way says so on its first sheet.
