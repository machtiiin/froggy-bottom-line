#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build one action-plan workbook per recipient role.

    python3 build_actionplan.py <export-folder> \
        --level 2 --lang de --roles editor,tech,lead \
        --gsc gsc_pages.csv --out ./out --client "Example GmbH"

Every row is one concrete piece of work, ordered by what pays off most, written
so that somebody who has never seen an SEO tool can carry it out.
"""
import argparse, collections, json, os, sys, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import columns as C
from lib.analyze import Crawl, collect, set_language
from lib.findings import CATALOGUE, ROLES, text as ftext, reason_text
from lib.matching import CONF_SAFE, CONF_CHECK, CONF_OPEN, CONF_REMOVE
from lib.relevance import Relevance, load_any
from lib.workbook import Book, load_theme, CREDIT
from detect_exports import classify

# how a finding is laid out on its sheet
LAYOUT = {
    "broken_link_content": "link", "broken_link_remove": "link",
    "broken_link_template": "block", "link_to_redirect": "link",
    "missing_title": "page", "duplicate_title": "page", "title_length": "page",
    "missing_meta_desc": "page", "duplicate_meta_desc": "page",
    "missing_h1": "page", "multiple_h1": "page", "heading_gap": "page",
    "empty_page": "page", "prune_candidate": "decision",
    "link_target_decision": "target",
    "image_missing_alt": "image", "image_external_alt": "image", "image_oversized": "image",
    "server_error": "object", "no_response": "object", "sitemap_404": "object",
    "redirect_chain": "object", "redirect_loop": "object", "redirect_to_404": "object",
    "hreflang_issue": "object",
    "orphan_page": "page", "top_page_underlinked": "page", "navigation_only": "page",
    "deep_page": "page", "link_equity_leak": "decision",
}

HEAD = {
    "link": dict(
        de=["Nr", "Prio", "Relevanz", "Seite, die du bearbeitest", "Klicks/90 Tage", "Linktext auf der Seite",
            "Aktuelles Linkziel", "Neues Linkziel", "Sicherheit", "Freigabe nötig", "Status", "Notiz"],
        en=["No", "Prio", "Relevance", "Page you work on", "Clicks/90 days", "Link text on the page",
            "Current link target", "New link target", "Confidence", "Approval needed", "Status", "Note"],
        w=[5, 6, 10, 58, 13, 34, 56, 56, 12, 13, 12, 24]),
    "page": dict(
        de=["Nr", "Prio", "Relevanz", "Seite, die du bearbeitest", "Klicks/90 Tage", "Aktueller Zustand",
            "Weitere Betroffene", "Vorschlag", "Freigabe nötig", "Status", "Notiz"],
        en=["No", "Prio", "Relevance", "Page you work on", "Clicks/90 days", "Current state",
            "Others affected", "Proposal", "Approval needed", "Status", "Note"],
        w=[5, 6, 10, 58, 13, 52, 50, 55, 13, 12, 24]),
    "image": dict(
        de=["Nr", "Prio", "Relevanz", "Bild", "Beispielseite mit diesem Bild", "Klicks/90 Tage",
            "Auf wie vielen Seiten", "Vorschlag Bildbeschreibung", "Freigabe nötig", "Status", "Notiz"],
        en=["No", "Prio", "Relevance", "Image", "Example page using it", "Clicks/90 days",
            "Used on pages", "Proposed alternative text", "Approval needed", "Status", "Note"],
        w=[5, 6, 10, 66, 56, 13, 14, 40, 13, 12, 24]),
    "object": dict(
        de=["Nr", "Prio", "Betroffene Adresse", "Detail", "Anzahl", "Status", "Notiz"],
        en=["No", "Prio", "Affected address", "Detail", "Count", "Status", "Note"],
        w=[5, 6, 66, 62, 10, 12, 26]),
    "block": dict(
        de=["Nr", "Prio", "Relevanz", "Seite, die du bearbeitest", "Klicks/90 Tage",
            "Tote Links auf dieser Seite", "Betroffene Ziele", "Status", "Notiz"],
        en=["No", "Prio", "Relevance", "Page you work on", "Clicks/90 days",
            "Broken links on this page", "Affected targets", "Status", "Note"],
        w=[5, 6, 10, 58, 13, 16, 62, 12, 24]),
    "target": dict(
        de=["Nr", "Kaputtes Linkziel", "Wie oft verlinkt", "Häufigster Linktext", "Vorschlag",
            "Sicherheit", "Woher der Vorschlag kommt", "Endgültiges Ziel (bitte ausfüllen)", "Status"],
        en=["No", "Broken link target", "Times linked", "Most common link text", "Proposal",
            "Confidence", "Where the proposal comes from", "Final target (please fill in)", "Status"],
        w=[5, 60, 13, 36, 60, 12, 46, 60, 12]),
    "decision": dict(
        de=["Nr", "Relevanz", "Seite", "Klicks/90 Tage", "Impressionen", "Befund",
            "Entscheidung (bitte ausfüllen)", "Status"],
        en=["No", "Relevance", "Page", "Clicks/90 days", "Impressions", "Finding",
            "Decision (please fill in)", "Status"],
        w=[5, 10, 62, 13, 13, 50, 46, 12]),
}

CONF_LABEL = {
    "de": {CONF_SAFE: "sicher", CONF_CHECK: "prüfen", CONF_OPEN: "offen", CONF_REMOVE: "entfernen", "": ""},
    "en": {CONF_SAFE: "safe", CONF_CHECK: "check", CONF_OPEN: "open", CONF_REMOVE: "remove", "": ""},
}
YESNO = {"de": {True: "ja", False: "nein"}, "en": {True: "yes", False: "no"}}
REL_LABEL = {"de": {"A": "A hoch", "B": "B mittel", "C": "C gering", "D": "D keine"},
             "en": {"A": "A high", "B": "B medium", "C": "C low", "D": "D none"}}


def prio_of(f):
    return f"P{min(9, f['severity'] + {'A': 0, 'B': 0, 'C': 1, 'D': 2}[f['relevance']])}"


def build_role_book(role, findings, theme, lang, client, level, meta):
    de = lang == "de"
    bk = Book(theme, lang)
    groups = collections.OrderedDict()
    for f in findings:
        groups.setdefault(f["finding"], []).append(f)

    # ---------------------------------------------------------------- guide
    ws = bk.prose_sheet("Anleitung" if de else "How to work with this")
    L = lambda t="", s="": bk.line(ws, t, s)
    L(f"{'Technische Aufgaben' if de else 'Technical tasks'} {client}".strip(), "h1")
    L(f"{ROLES[role]['de' if de else 'en']} · "
      f"{'Stand' if de else 'As of'} {datetime.date.today().isoformat()}")
    L()
    L("Worum es geht" if de else "What this is", "h2")
    L(ROLES[role]["de_desc" if de else "en_desc"])
    L("Jede Zeile ist eine einzelne Aufgabe. Sie nennt die Seite, auf der du arbeitest, was dort zu ändern "
      "ist und woran du erkennst, dass es erledigt ist. Du brauchst dafür kein SEO-Wissen."
      if de else
      "Every row is one task. It names the page you work on, what to change there and how to tell it is "
      "done. No SEO knowledge required.")
    L()
    L("So arbeitest du" if de else "How to work through it", "h2")
    for t in (["Arbeite die Blätter von links nach rechts ab. Sie sind nach Wirkung sortiert, das erste "
               "bringt am meisten.",
               "Innerhalb eines Blattes steht oben, was auf den meistbesuchten Seiten liegt.",
               "Setz die Spalte Status auf erledigt. Kommst du nicht weiter, setz Rückfrage und schreib in "
               "die Notiz, was unklar ist.",
               "Du musst nicht alles schaffen. Der Nutzen nimmt nach unten hin ab."]
              if de else
              ["Work the sheets left to right. They are ordered by impact, the first one pays off most.",
               "Within a sheet the most visited pages come first.",
               "Set the Status column to done. If you are stuck, set question and write what is unclear "
               "into the note column.",
               "You do not have to finish everything. The payoff decreases towards the bottom."]):
        L("– " + t)
    L()
    L("Die Spalte Freigabe nötig" if de else "The approval column", "h2")
    L(("nein  =  einfach machen, es gibt nichts zu entscheiden." if de
       else "no   =  just do it, there is nothing to decide."))
    L(("ja    =  erst Rücksprache halten. Diese Zeilen enthalten Vorschläge, keine fertigen Anweisungen."
       if de else "yes  =  check back first. These rows are proposals, not finished instructions."))
    if any(f.get("confidence") for f in findings):
        L()
        L("Die Spalte Sicherheit" if de else "The confidence column", "h2")
        L(("sicher = das neue Linkziel steht fest, eintragen und fertig." if de
           else "safe  = the new link target is established, just enter it."))
        L(("prüfen = Vorschlag, der inhaltlich passen sollte. Kurz gegenlesen, ob er zum Linktext passt."
           if de else "check = a proposal that should fit. Verify it matches the link text."))
        L(("offen  = kein Ersatz gefunden. Diese Zeilen erst nach Freigabe des Ziels bearbeiten."
           if de else "open  = no replacement found. Only work these once a target has been decided."))
    L()
    L("Was du auf keinen Fall machst" if de else "What you must not do", "h2")
    for t in (["Keine Seiten löschen, auch wenn eine Seite hier als Fehler auftaucht.",
               "Keine Adressen bestehender Seiten ändern. Eine geänderte Adresse macht mehr kaputt als ein "
               "toter Link.",
               "Keine Weiterleitungen anlegen, das gehört nicht zu diesen Aufgaben.",
               "Nichts umschreiben, was hier nicht ausdrücklich steht."]
              if de else
              ["Do not delete pages, even if one shows up here as an error.",
               "Do not change the addresses of existing pages. A changed address breaks more than a dead "
               "link does.",
               "Do not create redirects, that is not part of these tasks.",
               "Do not rewrite anything that is not explicitly listed here."]):
        L("– " + t, "warn")
    if meta.get("skip_notes"):
        L()
        L("Was auffällt, aber kein Fehler ist" if de else "Looks wrong but is not", "h2")
        for n in meta["skip_notes"]:
            L("– " + n)
    L()
    L("Fragen" if de else "Questions", "h2")
    L("Zeile auf Rückfrage setzen, Frage in die Notiz, und melden. Lieber einmal zu viel gefragt."
      if de else "Set the row to question, write it in the note column and get in touch. Better to ask once "
                 "too often.")
    L()
    L(CREDIT, "credit")

    # ---------------------------------------------------------------- overview
    ov = bk.sheet("00 " + ("Aufgabenliste" if de else "Task list"),
                  (["Reihenfolge", "Aufgabe", "Anzahl", "Warum das wichtig ist", "Freigabe nötig", "Blatt"]
                   if de else
                   ["Order", "Task", "Count", "Why it matters", "Approval needed", "Sheet"]),
                  [11, 50, 9, 66, 14, 32])
    sheet_names = {}
    for i, (fid, rows) in enumerate(groups.items(), 1):
        name = f"{i:02d} " + ftext(fid, "title", lang)[:27]
        sheet_names[fid] = name
        ov.append([prio_of(rows[0]), ftext(fid, "title", lang), len(rows),
                   ftext(fid, "why", lang), YESNO[lang][CATALOGUE[fid]["approval"]], name])
    bk.finish(ov)
    bk.shade_rows(ov, 5, YESNO[lang][True])

    # ---------------------------------------------------------------- one sheet per finding
    for fid, rows in groups.items():
        lay = LAYOUT.get(fid, "object")
        h = HEAD[lay]
        ws = bk.sheet(sheet_names[fid], h["de" if de else "en"], h["w"])
        task = ftext(fid, "task", lang)
        done = ftext(fid, "done", lang)
        approval = YESNO[lang][CATALOGUE[fid]["approval"]]
        for n, f in enumerate(rows, 1):
            rel = REL_LABEL[lang][f["relevance"]]
            if lay == "link":
                ws.append([n, prio_of(f), rel, f["page"], f["clicks"],
                           f["anchor"] or ("(kein Linktext)" if de else "(no link text)"),
                           f["target"],
                           f["proposal"] or ("(Link entfernen)" if f["confidence"] == CONF_REMOVE
                                             else ""),
                           CONF_LABEL[lang][f["confidence"]],
                           YESNO[lang][f["confidence"] in (CONF_CHECK, CONF_OPEN)], "offen" if de else "open", ""])
            elif lay == "page":
                ws.append([n, prio_of(f), rel, f["page"], f["clicks"], f["current"] or f["detail"],
                           f["detail"] if f["current"] else "", f["proposal"], approval,
                           "offen" if de else "open", ""])
            elif lay == "image":
                ws.append([n, prio_of(f), rel, f["target"], f["page"], f["clicks"], f["count"],
                           f["proposal"], approval, "offen" if de else "open", ""])
            elif lay == "block":
                ws.append([n, prio_of(f), rel, f["page"], f["clicks"], f["count"], f["detail"],
                           "offen" if de else "open", ""])
            elif lay == "target":
                ws.append([n, f["page"], f["count"], f["anchor"],
                           f["proposal"] or (("Link entfernen" if de else "remove the link")
                                             if f["confidence"] == CONF_REMOVE else ""),
                           CONF_LABEL[lang][f["confidence"]], reason_text(f["reason"], lang),
                           "", "offen" if de else "open"])
            elif lay == "decision":
                ws.append([n, rel, f["page"], f["clicks"], f["impressions"], f["detail"], "",
                           "offen" if de else "open"])
            else:
                ws.append([n, prio_of(f), f["page"], f["detail"], f["count"],
                           "offen" if de else "open", ""])
        # the instruction belongs above the table, not repeated in every row
        ws.insert_rows(1, 2)
        ws["A1"] = ftext(fid, "title", lang) + " — " + task
        ws["A2"] = ("Fertig wenn: " if de else "Done when: ") + done
        from openpyxl.styles import Font, Alignment
        ws["A1"].font = Font(name=theme["font"], bold=True, size=11, color=theme["text"])
        ws["A2"].font = Font(name=theme["font"], size=10, italic=True, color=theme.get("muted", "949698"))
        for r in (1, 2):
            ws[f"A{r}"].alignment = Alignment(wrap_text=True, vertical="top")
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(h["w"]))
        ws.row_dimensions[1].height = 30
        ws.freeze_panes = "A4"
        # finish() styles from row 2; header is now row 3
        ws.auto_filter.ref = f"A3:{chr(64 + len(h['w']))}{max(3, ws.max_row)}"
        for row in ws.iter_rows(min_row=4):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                c.font = Font(name=theme["font"], size=10, color=theme["text"])
                c.border = bk.border
        if lay in ("link", "target"):
            conf_col = 9 if lay == "link" else 6
            for r in range(4, ws.max_row + 1):
                v = ws.cell(r, conf_col).value
                col = {CONF_LABEL[lang][CONF_SAFE]: theme["text"],
                       CONF_LABEL[lang][CONF_REMOVE]: theme["text"],
                       CONF_LABEL[lang][CONF_CHECK]: theme["signal"],
                       CONF_LABEL[lang][CONF_OPEN]: theme["alert"]}.get(v)
                if col:
                    ws.cell(r, conf_col).font = Font(name=theme["font"], size=10, bold=True, color=col)
        ws.cell(ws.max_row + 2, 1, CREDIT).font = Font(name=theme["font"], size=7, italic=True,
                                                       color=theme.get("muted", "949698"))
    return bk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="folder holding the Screaming Frog exports")
    # Deliberately no defaults. These are the user's decisions, and a default
    # would let the skill quietly invent an answer it was instructed to ask for.
    ap.add_argument("--level", type=int, required=True, choices=(1, 2, 3),
                    help="REQUIRED. Ask the user which level they want before calling this.")
    ap.add_argument("--lang", required=True, choices=("de", "en"),
                    help="REQUIRED. Output language; follows the recipient, not the consultant.")
    ap.add_argument("--roles", required=True,
                    help="REQUIRED. Comma separated: editor,tech,agency,lead. Ask the user first.")
    ap.add_argument("--gsc", help="Search Console export (csv or json)")
    ap.add_argument("--sistrix", help="optional SISTRIX url export (csv)")
    ap.add_argument("--out", default="./out")
    ap.add_argument("--client", required=True,
                    help="REQUIRED. Client or domain. Names the file and the cover sheet, "
                         "so it has to be established before building, not guessed.")
    ap.add_argument("--theme", default=None)
    ap.add_argument("--domain", default=None)
    a = ap.parse_args()

    theme = load_theme(a.theme or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                               "..", "config", "theme.json"))
    files = classify(a.folder)
    gsc = load_any(a.gsc) if a.gsc else {}
    sistrix = load_any(a.sistrix) if a.sistrix else {}

    crawl_index = {}
    for p in files.get("internal_html", []):
        for r in C.read(p):
            crawl_index[r.get("address", "")] = r
    set_language(a.lang)
    rel = Relevance(gsc=gsc, sistrix=sistrix, crawl_index=crawl_index)
    crawl = Crawl(files, rel, domain=a.domain)
    findings = collect(crawl, a.level)

    skip_notes = []
    if crawl.pages:
        long_titles = sum(1 for r in crawl.pages
                          if r.get("address") in crawl.live and len(r.get("title") or "") > 60)
        if long_titles > len(crawl.live) * 0.3:
            skip_notes.append(
                f"{long_titles} Seiten haben einen Titel über 60 Zeichen. Das ist hier der Normalfall und "
                "meist ein fester Markenzusatz. Nicht kürzen." if a.lang == "de" else
                f"{long_titles} pages carry a title over 60 characters. That is the norm here, usually a "
                "fixed brand suffix. Do not shorten it.")
    if not rel.has_performance:
        skip_notes.append(
            "Für diese Domain lagen keine Leistungsdaten vor. Die Reihenfolge beruht auf interner "
            "Verlinkung und Klicktiefe." if a.lang == "de" else
            "No performance data was available for this domain. Ordering is based on internal links and "
            "click depth.")

    os.makedirs(a.out, exist_ok=True)
    wanted = [r.strip() for r in a.roles.split(",") if r.strip() in ROLES]
    if not wanted:
        ap.error(f"--roles must name at least one of: {', '.join(ROLES)}")
    written = []
    for role in wanted:
        rows = [f for f in findings if f["role"] == role]
        if not rows:
            continue
        bk = build_role_book(role, rows, theme, a.lang, a.client, a.level,
                             {"skip_notes": skip_notes})
        slug = (a.client or "site").lower().replace(" ", "-")
        slug = "".join(ch for ch in slug if ch.isalnum() or ch in "-_") or "site"
        path = os.path.join(a.out, f"{slug}_{role}_level{a.level}.xlsx")
        bk.save(path)
        written.append((role, path, len(rows)))

    # Findings belonging to roles nobody asked for must not disappear quietly.
    # The consultant has to be able to say what is not covered by the handover.
    by_role = {r: sum(1 for f in findings if f["role"] == r) for r in ROLES}
    undelivered = {r: n for r, n in by_role.items() if n and r not in wanted}
    dropped = [f for f in findings if f["role"] not in wanted]
    severe_unseen = sorted(
        ({"finding": f["finding"], "role": f["role"], "page": f["page"],
          "count": f["count"], "severity": f["severity"]}
         for f in dropped if f["severity"] <= 2),
        key=lambda x: x["severity"])[:10]

    print(json.dumps({
        "level": a.level,
        "findings": len(findings),
        "by_role": by_role,
        "roles_requested": wanted,
        "not_delivered": undelivered,
        "not_delivered_severe": severe_unseen,
        "notes": crawl.notes,
        "files": [{"role": r, "path": p, "rows": n} for r, p, n in written],
    }, indent=2, ensure_ascii=False))

    if undelivered:
        detail = ", ".join(f"{r}: {n}" for r, n in undelivered.items())
        print(f"\nNOTE: {sum(undelivered.values())} finding(s) belong to roles that were not "
              f"requested ({detail}). Report these to the user and say what they are — "
              f"do not let them vanish with the handover.", file=sys.stderr)


if __name__ == "__main__":
    main()
