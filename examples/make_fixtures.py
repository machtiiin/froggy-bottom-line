#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate small, realistic Screaming Frog exports for testing and demos.

Writes one folder per UI language so the language-agnostic detection can be
verified: the same crawl, once with German headers and once with English ones.

    python3 make_fixtures.py [target_dir]
"""
import csv, os, sys, random

DOMAIN = "https://www.example-lab.com"

HEADERS = {
    "internal_html": {
        "en": ["Address", "Content Type", "Status Code", "Status", "Indexability",
               "Indexability Status", "Title 1", "Title 1 Length", "Title 2",
               "Meta Description 1", "H1-1", "H1-2", "H2-1", "Meta Robots 1",
               "Canonical Link Element 1", "Word Count", "Crawl Depth", "Inlinks",
               "Unique Inlinks", "Outlinks", "Link Score", "Redirect URL"],
        "de": ["Adresse", "Inhaltstyp", "Status-Code", "Status", "Indexierbarkeit",
               "Indexierbarkeitsstatus", "Titel 1", "Länge von Titel 1", "Titel 2",
               "Meta Description 1", "H1-1", "H1-2", "H2-1", "Meta Robots 1",
               "Canonical-Linkelement 1", "Wortanzahl", "Crawltiefe", "Inlinks",
               "Einzigartige Inlinks", "Outlinks", "Link Score", "Umleitungs-URL"],
    },
    "inlinks": {
        "en": ["Type", "Source", "Destination", "Size (bytes)", "Alt Text", "Anchor",
               "Status Code", "Status", "Follow", "Target", "Rel", "Path Type",
               "Link Path", "Link Position", "Link Origin"],
        "de": ["Typ", "Quelle", "Ziel", "Größe (Bytes)", "Alt-Text", "Anker",
               "Status-Code", "Status", "Follow", "Target", "Rel", "Pfadtyp",
               "Linkpfad", "Linkposition", "Link-Ursprung"],
    },
    "image_inlinks": {
        "en": ["Source", "Destination", "Alt Text"],
        "de": ["Quelle", "Ziel", "Alt-Text"],
    },
    "redirect_chains": {
        "en": ["Chain Type", "Number of Redirects", "Loop", "Source", "Address",
               "Final Address", "Final Status Code"],
        "de": ["Kettentyp", "Anzahl der Umleitungen", "Schleife", "Quelle", "Adresse",
               "Finale Adresse", "Finaler Status-Code"],
    },
}

# (path, title, meta, h1, h2, words, depth, inlinks, status)
PAGES = [
    ("/", "Lab Analytics Instruments : ExampleLab", "Instruments and services for analytical labs.",
     "Lab Analytics Instruments", "Our range", 620, 0, 180, "200"),
    ("/products/index.html", "Products : ExampleLab", "All product categories at a glance.",
     "Products", "Categories", 410, 1, 95, "200"),
    ("/products/chromatography/index.html", "Chromatography : ExampleLab",
     "HPLC, GC and ion chromatography systems.", "Chromatography", "Systems", 520, 2, 42, "200"),
    ("/products/chromatography/hplc-2000/index.html", "HPLC-2000 : ExampleLab",
     "High performance liquid chromatograph.", "HPLC-2000", "Specifications", 780, 3, 18, "200"),
    ("/products/chromatography/hplc-3000/index.html", "HPLC-3000 : ExampleLab", "",
     "HPLC-3000", "Specifications", 640, 3, 11, "200"),
    ("/products/spectroscopy/index.html", "Spectroscopy : ExampleLab",
     "UV-Vis, FTIR and fluorescence spectroscopy.", "Spectroscopy", "Systems", 480, 2, 30, "200"),
    ("/products/spectroscopy/uv-1900/index.html", "UV-1900 : ExampleLab", "",
     "UV-1900", "", 95, 3, 7, "200"),
    ("/products/balances/index.html", "Balances : ExampleLab", "Analytical and precision balances.",
     "Balances", "Overview", 300, 2, 25, "200"),
    ("/products/balances/au-series/index.html", "Balances : ExampleLab",
     "Analytical and precision balances.", "AU Series", "Details", 350, 3, 9, "200"),
    ("/products/balances/tw-series/index.html", "Balances : ExampleLab",
     "Analytical and precision balances.", "TW Series", "Details", 340, 3, 8, "200"),
    ("/support/index.html", "Support : ExampleLab", "Service, training and technical support.",
     "Support", "Areas", 420, 1, 60, "200"),
    ("/support/hplc-basics/index.html", "HPLC Basics : ExampleLab",
     "Fundamentals of liquid chromatography.", "HPLC Basics", "Introduction", 900, 2, 14, "200"),
    ("/support/theoretical-plates.html", "Theoretical Plates : ExampleLab",
     "How column efficiency is calculated.", "Theoretical Plates", "Formula", 700, 3, 6, "200"),
    ("/about/company.html", "About us : ExampleLab", "Who we are.", "About us", "History", 380, 1, 40, "200"),
    ("/about/history-old.html", "About us : ExampleLab", "Who we are.", "", "", 60, 4, 1, "200"),
    ("/news/2021-user-meeting.html", "User meeting 2021 : ExampleLab", "", "User meeting 2021", "",
     120, 3, 2, "200"),
    ("/legal/imprint.html", "Imprint : ExampleLab", "Legal information.", "Imprint", "", 210, 1, 12, "200"),
    ("/products/chromatography/gc-1000/index.html", "", "", "GC-1000", "Specs", 430, 3, 5, "200"),
    ("/old/lc-systems.html", "", "", "", "", 0, 4, 3, "301"),
    ("/products/chromatography/hplc-1000/index.html", "", "", "", "", 0, 4, 6, "404"),
    ("/support/uv-fundamentals/index.html", "", "", "", "", 0, 4, 21, "404"),
    ("/products/balances/feat2/index.html", "", "", "", "", 0, 5, 40, "404"),
    ("/products/balances/feat4/index.html", "", "", "", "", 0, 5, 38, "404"),
    ("/products/balances/feat6/index.html", "", "", "", "", 0, 5, 52, "404"),
    ("/downloads/brochure-2020.pdf", "", "", "", "", 0, 3, 2, "404"),
    ("/api/broken-endpoint", "", "", "", "", 0, 4, 1, "500"),
]

REDIRECTS = {DOMAIN + "/old/lc-systems.html": DOMAIN + "/products/chromatography/index.html"}


def w(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        c = csv.writer(f)
        c.writerow(header)
        c.writerows(rows)


def build(lang, out):
    os.makedirs(out, exist_ok=True)
    H = lambda k: HEADERS[k][lang]

    # ---- internal html
    rows = []
    for p, title, meta, h1, h2, words, depth, inl, status in PAGES:
        url = DOMAIN + p
        idx = "Indexable" if lang == "en" else "Indexierbar"
        idxs = ""
        if status != "200":
            idx = "Non-Indexable" if lang == "en" else "Nicht indexierbar"
            idxs = ("Client Error" if status.startswith("4") else "Redirected") if lang == "en" \
                else ("Client-Fehler" if status.startswith("4") else "Umgeleitet")
        rows.append([url, "text/html", status,
                     {"200": "OK", "301": "Moved Permanently", "404": "Not Found",
                      "500": "Internal Server Error"}[status],
                     idx, idxs, title, len(title), "", meta, h1, "", h2, "", url, words, depth,
                     inl, inl, 20, REDIRECTS.get(url, "")])
    w(os.path.join(out, "internal_html.csv"), H("internal_html"), rows)

    # ---- broken link inlinks (4xx/5xx), including a shared broken block
    err = []
    content = "Content" if lang == "en" else "Content"
    pos_footer = "Footer"
    err.append(["Hyperlink", DOMAIN + "/support/index.html",
                DOMAIN + "/support/uv-fundamentals/index.html", "0", "",
                "Fundamentals of UV-Vis Spectroscopy", "404", "Not Found", "true", "", "",
                "Absolute", "//body/main/a", content, "HTML"])
    for src in ("/support/hplc-basics/index.html", "/support/theoretical-plates.html",
                "/products/spectroscopy/uv-1900/index.html"):
        err.append(["Hyperlink", DOMAIN + src, DOMAIN + "/support/uv-fundamentals/index.html", "0", "",
                    "Fundamentals of UV-Vis Spectroscopy", "404", "Not Found", "true", "", "",
                    "Absolute", "//body/main/a", content, "HTML"])
    err.append(["Hyperlink", DOMAIN + "/products/chromatography/index.html",
                DOMAIN + "/products/chromatography/hplc-1000/index.html", "0", "", "HPLC-2000",
                "404", "Not Found", "true", "", "", "Absolute", "//body/main/a", content, "HTML"])
    err.append(["Hyperlink", DOMAIN + "/news/2021-user-meeting.html",
                DOMAIN + "/downloads/brochure-2020.pdf", "0", "", "Brochure 2020",
                "404", "Not Found", "true", "", "", "Absolute", "//body/main/a", content, "HTML"])
    err.append(["Hyperlink", DOMAIN + "/", DOMAIN + "/api/broken-endpoint", "0", "", "Live status",
                "500", "Internal Server Error", "true", "", "", "Absolute", "//body/footer/a",
                pos_footer, "HTML"])
    # the shared block: three balance pages each linking to three dead feature pages, many times
    for src in ("/products/balances/index.html", "/products/balances/au-series/index.html",
                "/products/balances/tw-series/index.html"):
        for feat in ("feat2", "feat4", "feat6"):
            for _ in range(14):
                err.append(["Hyperlink", DOMAIN + src, f"{DOMAIN}/products/balances/{feat}/index.html",
                            "0", "", "", "404", "Not Found", "true", "", "", "Root Relative",
                            "//body/main/section[@class='feature-grid']/a", content, "HTML"])
    w(os.path.join(out, "errors_inlinks.csv"), H("inlinks"), err)

    # ---- 3xx inlinks
    red = []
    for src in ("/", "/products/index.html", "/support/index.html"):
        red.append(["Hyperlink", DOMAIN + src, DOMAIN + "/old/lc-systems.html", "0", "",
                    "LC systems", "301", "Moved Permanently", "true", "", "", "Absolute",
                    "//body/main/a", content, "HTML"])
    w(os.path.join(out, "redirect_inlinks.csv"), H("inlinks"), red)

    # ---- images without alt text: some local, some from a partner domain
    img = []
    for i in range(6):
        img.append([DOMAIN + "/products/chromatography/hplc-2000/index.html",
                    f"{DOMAIN}/media/hplc-2000-detector-{i}.jpg", ""])
    img.append([DOMAIN + "/about/company.html", DOMAIN + "/media/headquarters-munich.jpg", ""])
    for i in range(9):
        img.append([DOMAIN + "/support/theoretical-plates.html",
                    f"https://assets.partner-corp.com/d7/ckeditor/qn5042000{i}.gif", ""])
    w(os.path.join(out, "images_missing_alt.csv"), H("image_inlinks"), img)

    # ---- redirect chains
    ch = [
        ["HTTP Redirect" if lang == "en" else "HTTP-Umleitung", "3", "false",
         DOMAIN + "/", DOMAIN + "/old/lc-systems.html",
         DOMAIN + "/products/chromatography/index.html", "200"],
        ["HTTP Redirect" if lang == "en" else "HTTP-Umleitung", "2", "true",
         DOMAIN + "/products/index.html", DOMAIN + "/loop-a.html", DOMAIN + "/loop-b.html", "301"],
        ["HTTP Redirect" if lang == "en" else "HTTP-Umleitung", "2", "false",
         DOMAIN + "/support/index.html", DOMAIN + "/old/manual.html",
         DOMAIN + "/support/gone.html", "404"],
    ]
    w(os.path.join(out, "redirect_chains.csv"), H("redirect_chains"), ch)

    # ---- all inlinks (level 3)
    all_in = []
    for p, *_rest in PAGES:
        target = DOMAIN + p
        n = 1 if "/about/history-old" in p else 6 if "/products/" in p else 3
        for i in range(n):
            src = DOMAIN + ("/" if i % 2 == 0 else "/products/index.html")
            pos = content if i % 3 else ("Navigation" if lang == "en" else "Navigation")
            all_in.append(["Hyperlink", src, target, "0", "", p.strip("/")[:30] or "Home", "200", "OK",
                           "true", "", "", "Absolute", "//body/main/a", pos, "HTML"])
    w(os.path.join(out, "all_inlinks.csv"), H("inlinks"), all_in)

    # ---- a small GSC file matching the fixture
    gsc = [["url", "clicks", "impressions", "position"]]
    perf = {
        "/": (1500, 12000, 3.9), "/products/index.html": (300, 5000, 6.1),
        "/products/chromatography/index.html": (180, 3200, 7.0),
        "/products/chromatography/hplc-2000/index.html": (95, 1800, 8.2),
        "/products/chromatography/hplc-3000/index.html": (12, 700, 12.0),
        "/products/spectroscopy/index.html": (60, 1400, 9.4),
        "/products/spectroscopy/uv-1900/index.html": (4, 210, 15.2),
        "/products/balances/index.html": (40, 900, 11.0),
        "/products/balances/au-series/index.html": (18, 400, 10.5),
        "/products/balances/tw-series/index.html": (9, 260, 13.1),
        "/support/index.html": (150, 2600, 6.8),
        "/support/hplc-basics/index.html": (240, 3100, 5.2),
        "/support/theoretical-plates.html": (110, 1500, 7.7),
        "/about/company.html": (70, 1900, 4.3),
        "/legal/imprint.html": (5, 120, 9.0),
        "/products/chromatography/gc-1000/index.html": (22, 800, 9.9),
        "/news/2021-user-meeting.html": (0, 4, 40.0),
        "/about/history-old.html": (0, 1, 60.0),
    }
    for p, (c, i, pos) in perf.items():
        gsc.append([DOMAIN + p, c, i, pos])
    with open(os.path.join(out, "gsc_pages.csv"), "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(gsc)
    return out


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              "fixtures")
    for lang in ("de", "en"):
        d = build(lang, os.path.join(base, f"crawl_{lang}"))
        print("written:", d)
