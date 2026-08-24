#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Look at a folder of Screaming Frog exports and report what is there and what is missing.

Files are identified by their column signature, not their file name, so it makes
no difference whether the crawl ran in German, English or any other UI language,
and renamed files are still recognised.

    python3 detect_exports.py <folder> [--level 1|2|3] [--lang de|en] [--json]
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import columns as C

# what each level needs; (key, required, label_de, label_en, menu_de, menu_en)
REQUIREMENTS = [
    (1, "internal_html", True,
     "Interne Seiten (HTML)", "Internal pages (HTML)",
     "Reiter »Interne« → Filter »HTML« → Button »Export«",
     "Tab 'Internal' → filter 'HTML' → 'Export' button"),
    (1, "inlinks_error", True,
     "Fundstellen toter Links (4xx/5xx/keine Antwort)", "Broken link occurrences (4xx/5xx/no response)",
     "Massenexport → Antwortcodes → »Client-Fehler (4xx) Inlinks«, ebenso »Server-Fehler (5xx) Inlinks« "
     "und »Keine Antwort Inlinks«. Alternativ der Sammelexport »Alle Fehler (4xx, 5xx und keine Antwort) Inlinks«.",
     "Bulk Export → Response Codes → 'Client Error (4xx) Inlinks', plus 'Server Error (5xx) Inlinks' and "
     "'No Response Inlinks'. The combined 'All Errors' inlinks export works too."),
    (1, "redirect_chains", False,
     "Weiterleitungsketten", "Redirect chains",
     "Berichte → Weiterleitungen → »Weiterleitungsketten«",
     "Reports → Redirects → 'Redirect Chains'"),
    (1, "hreflang", False,
     "Sprachauszeichnung (nur bei mehrsprachigen Seiten)", "Hreflang (multilingual sites only)",
     "Berichte → Hreflang → alle Berichte",
     "Reports → Hreflang → all reports"),
    (2, "inlinks_3xx", True,
     "Interne Links, die auf Weiterleitungen zeigen", "Internal links pointing at redirects",
     "Massenexport → Antwortcodes → »Weiterleitung (3xx) Inlinks«",
     "Bulk Export → Response Codes → 'Redirection (3xx) Inlinks'"),
    (2, "image_inlinks", True,
     "Bilder ohne Alternativtext samt einbindender Seite", "Images missing alt text with embedding page",
     "Massenexport → Bilder → »Bild-Inlinks mit fehlendem Alt-Attribut und Alternativtext«",
     "Bulk Export → Images → 'Images Missing Alt Text Inlinks'"),
    (3, "all_inlinks", True,
     "Alle internen Links", "All internal links",
     "Massenexport → Links → »Alle Inlinks« (große Datei, bei sehr großen Crawls einplanen)",
     "Bulk Export → Links → 'All Inlinks' (large file on big crawls)"),
    (3, "orphan_pages", False,
     "Seiten ohne interne Verlinkung", "Orphan pages",
     "Berichte → »Orphan Pages« (setzt eine verbundene Search-Console- oder Analytics-Quelle voraus)",
     "Reports → 'Orphan Pages' (requires a connected Search Console or Analytics source)"),
]

CONFIG_HINTS = {
    "de": ["Vor dem Crawl unter Konfiguration → Spider → Extraktion die »Link-Positionen« aktivieren. "
           "Ohne diese Spalte lassen sich Navigations- und Fußzeilenlinks nicht von Inhaltslinks trennen, "
           "und ein einziger kaputter Link im Fußbereich erscheint als hunderte Einzelaufgaben.",
           "Export als CSV in UTF-8, sonst zerlegt es die Umlaute."],
    "en": ["Before crawling, enable 'Link Positions' under Configuration → Spider → Extraction. Without that "
           "column navigation and footer links cannot be told apart from content links, and one broken footer "
           "link shows up as hundreds of separate tasks.",
           "Export as CSV in UTF-8."],
}


def classify(folder):
    """returns {key: [paths]} using signatures plus the inlinks subtype split"""
    found = C.scan_folder(folder)
    out = {}
    for t, paths in found.items():
        if t == "inlinks":
            for p in paths:
                sub = C.subtype_of_inlinks(p)
                if sub in ("inlinks_error", "inlinks_3xx", "all_inlinks"):
                    out.setdefault(sub, []).append(p)
                elif sub == "inlinks_mixed":
                    # a combined export: use it for both purposes, the analysis filters by code
                    out.setdefault("inlinks_error", []).append(p)
                    out.setdefault("inlinks_3xx", []).append(p)
                else:
                    out.setdefault("inlinks_other", []).append(p)
        else:
            out.setdefault(t, []).extend(paths)
    return out


def report(folder, level, lang="en"):
    found = classify(folder)
    de = lang == "de"
    lines = []
    head = f"Exporte in {folder}" if de else f"Exports found in {folder}"
    lines.append(head)
    lines.append("=" * len(head))
    if not found:
        lines.append("Keine erkennbaren Screaming-Frog-Exporte gefunden." if de
                     else "No recognisable Screaming Frog exports found.")
    for key, paths in sorted(found.items()):
        lines.append(f"  [ok] {key}: " + ", ".join(os.path.basename(p) for p in paths))

    missing_required, missing_optional = [], []
    for lvl, key, required, lde, len_, mde, men in REQUIREMENTS:
        if lvl > level:
            continue
        if key in found:
            continue
        entry = (key, lde if de else len_, mde if de else men)
        (missing_required if required else missing_optional).append(entry)

    lines.append("")
    if missing_required:
        lines.append("FEHLT – ohne diese Exporte kann die Stufe nicht gebaut werden:" if de
                     else "MISSING – the level cannot be built without these:")
        for key, label, menu in missing_required:
            lines.append(f"  - {label}\n      {menu}")
    else:
        lines.append(f"Alle Pflichtexporte für Stufe {level} liegen vor." if de
                     else f"All required exports for level {level} are present.")
    if missing_optional:
        lines.append("")
        lines.append("Optional, verbessert das Ergebnis:" if de else "Optional, improves the result:")
        for key, label, menu in missing_optional:
            lines.append(f"  - {label}\n      {menu}")

    lines.append("")
    lines.append("Hinweise:" if de else "Notes:")
    for h in CONFIG_HINTS["de" if de else "en"]:
        lines.append("  - " + h)

    # warn when link positions are absent from the inlinks exports
    for key in ("inlinks_error", "inlinks_3xx", "all_inlinks"):
        for p in found.get(key, []):
            _, cols, _ = C.sniff(p)
            if "link_position" not in cols:
                lines.append("  ! " + (
                    f"{os.path.basename(p)} enthält keine Spalte »Linkposition«. Template-Links lassen sich "
                    "damit nicht zusammenfassen. Nachcrawl mit aktivierten Link-Positionen empfohlen."
                    if de else
                    f"{os.path.basename(p)} has no 'Link Position' column. Template links cannot be grouped. "
                    "A re-crawl with link positions enabled is recommended."))
            break
    return "\n".join(lines), found, missing_required


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--level", type=int, default=1, choices=(1, 2, 3))
    ap.add_argument("--lang", default="en", choices=("de", "en"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    text, found, missing = report(a.folder, a.level, a.lang)
    if a.json:
        print(json.dumps({"found": {k: v for k, v in found.items()},
                          "missing_required": [m[0] for m in missing]}, indent=2))
    else:
        print(text)
    return 0 if not missing else 2


if __name__ == "__main__":
    sys.exit(main())
