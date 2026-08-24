# -*- coding: utf-8 -*-
"""Language-agnostic access to Screaming Frog exports.

Screaming Frog writes localised column headers. Instead of asking the user which
UI language they run, every export is identified by its *column signature* and
every field is read through a canonical key. Adding a language means adding its
header strings to ALIASES.
"""
import csv, os, re

# canonical key -> header spellings per language
ALIASES = {
    # --- shared / internal ---
    "address":        ["Address", "Adresse", "Adres", "Adresse"],
    "content_type":   ["Content Type", "Inhaltstyp", "Type de contenu"],
    "status_code":    ["Status Code", "Status-Code", "Statuscode", "Code de statut"],
    "status":         ["Status", "Statut", "Estado"],
    "indexability":   ["Indexability", "Indexierbarkeit", "Indexabilité"],
    "indexability_status": ["Indexability Status", "Indexierbarkeitsstatus",
                            "Statut d'indexabilité"],
    "title":          ["Title 1", "Titel 1", "Titre 1", "Título 1"],
    "title_len":      ["Title 1 Length", "Länge von Titel 1", "Longueur du titre 1"],
    "title2":         ["Title 2", "Titel 2", "Titre 2"],
    "meta_desc":      ["Meta Description 1", "Meta-Beschreibung 1", "Méta description 1"],
    "meta_desc_len":  ["Meta Description 1 Length", "Länge von Meta Description 1",
                       "Länge der Meta Description 1", "Longueur de la méta description 1"],
    "h1":             ["H1-1"],
    "h1_2":           ["H1-2"],
    "h2":             ["H2-1"],
    "meta_robots":    ["Meta Robots 1", "Meta-Robots 1"],
    "x_robots":       ["X-Robots-Tag 1"],
    "canonical":      ["Canonical Link Element 1", "Canonical-Linkelement 1",
                       "Kanonisches Linkelement 1", "Élément de lien canonique 1"],
    "word_count":     ["Word Count", "Wortanzahl", "Nombre de mots"],
    "text_ratio":     ["Text Ratio", "Textanteil", "Ratio de texte"],
    "crawl_depth":    ["Crawl Depth", "Crawltiefe", "Profondeur d'exploration"],
    "folder_depth":   ["Folder Depth", "Ordnertiefe"],
    "link_score":     ["Link Score"],
    "inlinks":        ["Inlinks"],
    "unique_inlinks": ["Unique Inlinks", "Einzigartige Inlinks"],
    "outlinks":       ["Outlinks"],
    "unique_outlinks": ["Unique Outlinks", "Einzigartige Outlinks"],
    "redirect_url":   ["Redirect URL", "Umleitungs-URL", "Weiterleitungs-URL", "URL de redirection"],
    "language":       ["Language"],
    "size_bytes":     ["Size (bytes)", "Size (Bytes)", "Größe (Bytes)", "Taille (octets)"],
    "closest_dupe":   ["Closest Similarity Match", "Duplikat am nächsten gelegene Übereinstimmung"],
    "near_dupes":     ["No. Near Duplicates", "Anzahl der Nahduplikate"],

    # --- inlinks exports ---
    "type":           ["Type", "Typ"],
    "source":         ["Source", "Quelle", "Source"],
    "destination":    ["Destination", "Ziel", "Destination"],
    "alt_text":       ["Alt Text", "Alt-Text", "Texte alternatif"],
    "anchor":         ["Anchor", "Anker", "Ancre", "Anchor Text", "Ankertext"],
    "follow":         ["Follow"],
    "target":         ["Target"],
    "rel":            ["Rel"],
    "path_type":      ["Path Type", "Pfadtyp"],
    "link_path":      ["Link Path", "Linkpfad"],
    "link_position":  ["Link Position", "Linkposition"],
    "link_origin":    ["Link Origin", "Link-Ursprung"],

    # --- redirect chains ---
    "chain_type":     ["Chain Type", "Kettentyp"],
    "num_redirects":  ["Number of Redirects", "Anzahl der Umleitungen", "Anzahl der Weiterleitungen"],
    "loop":           ["Loop", "Schleife", "Boucle"],
    "final_address":  ["Final Address", "Finale Adresse", "Adresse finale"],
    "final_status":   ["Final Status Code", "Finaler Status-Code", "Code de statut final"],
    "final_indexability": ["Final Indexability", "Finale Indexierbarkeit"],

    # --- hreflang ---
    "hreflang_url":   ["Hreflang URL", "Hreflang-URL"],
    "occurrences":    ["Occurrences", "Vorkommen"],
}

_LOOKUP = {}
for canon, names in ALIASES.items():
    for n in names:
        _LOOKUP[n.strip().lower()] = canon


def canon_header(h):
    """map one raw header to its canonical key (or a normalised fallback)"""
    key = _LOOKUP.get((h or "").strip().lower())
    if key:
        return key
    return "raw:" + re.sub(r"\s+", "_", (h or "").strip().lower())


# export type -> (columns that must be present, columns that must be absent)
# The image export is a strict subset of the inlinks export, so it is only
# recognised when the inlinks-specific columns are missing.
SIGNATURES = {
    "internal_html":  ({"address", "status_code", "indexability", "title", "meta_desc", "h1", "word_count"},
                       set()),
    "redirect_chains": ({"chain_type", "num_redirects", "final_address"}, set()),
    "hreflang":       ({"address", "hreflang_url"}, set()),
    "inlinks":        ({"type", "source", "destination", "status_code"}, set()),
    "image_inlinks":  ({"source", "destination", "alt_text"}, {"type", "status_code"}),
    "orphan_pages":   ({"address", "source"}, {"destination", "status_code"}),
}

# order matters: the most specific signature wins
DETECT_ORDER = ["redirect_chains", "internal_html", "hreflang", "inlinks",
                "image_inlinks", "orphan_pages"]


def sniff(path, sample_rows=3):
    """return (export_type, canonical_headers, encoding) for one CSV/TSV file"""
    for enc in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            with open(path, encoding=enc, newline="") as f:
                head = f.read(8192)
                if not head.strip():
                    return None, [], enc
                delim = "\t" if head.count("\t") > head.count(",") else ","
                f.seek(0)
                r = csv.reader(f, delimiter=delim)
                raw = next(r)
                # Screaming Frog sometimes prefixes a title row; retry on the next line
                if len(raw) < 3:
                    raw = next(r)
            cols = [canon_header(h) for h in raw]
            cset = set(cols)
            for t in DETECT_ORDER:
                need, forbid = SIGNATURES[t]
                if need <= cset and not (forbid & cset):
                    return t, cols, enc
            return None, cols, enc
        except (UnicodeDecodeError, StopIteration):
            continue
        except FileNotFoundError:
            return None, [], None
    return None, [], None


def read(path):
    """yield dicts keyed by canonical column name"""
    t, cols, enc = sniff(path)
    with open(path, encoding=enc or "utf-8-sig", newline="") as f:
        head = f.read(8192)
        delim = "\t" if head.count("\t") > head.count(",") else ","
        f.seek(0)
        r = csv.reader(f, delimiter=delim)
        raw = next(r)
        if len(raw) < 3:
            raw = next(r)
        for row in r:
            if not any(row):
                continue
            yield {cols[i]: (row[i] if i < len(row) else "") for i in range(len(cols))}


def load(path):
    return list(read(path))


def scan_folder(folder):
    """classify every csv/tsv/xlsx in a folder -> {export_type: [paths]}"""
    found = {}
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name)
        if not os.path.isfile(p):
            continue
        if not name.lower().endswith((".csv", ".tsv", ".txt")):
            continue
        t, _, _ = sniff(p)
        if t:
            found.setdefault(t, []).append(p)
    return found


def subtype_of_inlinks(path, sample=2000):
    """All inlinks exports share one signature. Which one it is follows from the
    status codes of the linked targets: a redirect export holds only 3xx, an error
    export only 4xx/5xx/0, and the complete 'All Inlinks' export is dominated by 200."""
    counts = {}
    for i, row in enumerate(read(path)):
        c = (row.get("status_code") or "").strip() or "0"
        counts[c] = counts.get(c, 0) + 1
        if i >= sample:
            break
    if not counts:
        return "inlinks_other"
    total = sum(counts.values())
    ok = sum(n for c, n in counts.items() if c.startswith("2"))
    if ok / total >= 0.5:
        return "all_inlinks"
    codes = set(counts)
    if codes <= {"301", "302", "303", "307", "308"}:
        return "inlinks_3xx"
    if codes <= {"0", ""}:
        return "inlinks_error"
    if all(c.startswith(("4", "5")) or c in ("0", "") for c in codes):
        return "inlinks_error"
    return "inlinks_mixed"
