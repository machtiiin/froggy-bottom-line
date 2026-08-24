# -*- coding: utf-8 -*-
"""Business relevance per URL.

A crawl error only matters in proportion to the page it sits on. Relevance is
derived from real performance data (Search Console first, SISTRIX as an optional
second opinion) and falls back to crawl-internal proxies when no data exists.

Classes:
  A  high     the page earns traffic today
  B  medium   the page is seen in search
  C  low      barely visible
  D  none     no search data at all -> candidate for noindex / removal, never a task
"""
import csv, json, math, os, re

CLASSES = ("A", "B", "C", "D")
ORDER = {c: i for i, c in enumerate(CLASSES)}

DEFAULT_THRESHOLDS = {
    "A_clicks": 10, "A_impressions": 1000,
    "B_clicks": 1,  "B_impressions": 100,
    "C_impressions": 10,
}


class Relevance:
    def __init__(self, gsc=None, sistrix=None, thresholds=None, crawl_index=None):
        """gsc:     {url: {"clicks": int, "impressions": int, "position": float}}
        sistrix:    {url: {"traffic": float, "keywords": int}}  (optional)
        crawl_index:{url: {"inlinks": int, "crawl_depth": int, "link_score": float}}
        """
        self.gsc = gsc or {}
        self.sistrix = sistrix or {}
        self.crawl = crawl_index or {}
        self.t = dict(DEFAULT_THRESHOLDS, **(thresholds or {}))
        self.has_performance = bool(self.gsc) or bool(self.sistrix)

    # ---------------------------------------------------------------- lookup
    def _norm(self, u):
        return (u or "").split("#")[0].rstrip("/") or "/"

    def _get(self, table, u):
        if u in table:
            return table[u]
        n = self._norm(u)
        return table.get(n) or table.get(n + "/") or {}

    def clicks(self, u):
        return int(self._get(self.gsc, u).get("clicks", 0) or 0)

    def impressions(self, u):
        return int(self._get(self.gsc, u).get("impressions", 0) or 0)

    def sistrix_traffic(self, u):
        return float(self._get(self.sistrix, u).get("traffic", 0) or 0)

    # ---------------------------------------------------------------- class
    def klass(self, u):
        c, i = self.clicks(u), self.impressions(u)
        s = self.sistrix_traffic(u)
        if c >= self.t["A_clicks"] or i >= self.t["A_impressions"] or s >= 50:
            return "A"
        if c >= self.t["B_clicks"] or i >= self.t["B_impressions"] or s >= 5:
            return "B"
        if i >= self.t["C_impressions"] or s > 0:
            return "C"
        if self.has_performance:
            return "D"
        return self._fallback(u)

    def _fallback(self, u):
        """no performance data available at all -> use crawl signals"""
        m = self._get(self.crawl, u)
        if not m:
            return "C"
        depth = int(m.get("crawl_depth") or 99)
        inl = int(m.get("unique_inlinks") or m.get("inlinks") or 0)
        if depth <= 1 or inl >= 50:
            return "A"
        if depth <= 3 or inl >= 10:
            return "B"
        if inl >= 2:
            return "C"
        return "D"

    def rank(self, u):
        """sort key: best class first, then most clicks"""
        return (ORDER[self.klass(u)], -self.clicks(u), -self.impressions(u), u)

    def label(self, u, lang="en"):
        k = self.klass(u)
        de = {"A": "A hoch", "B": "B mittel", "C": "C gering", "D": "D ohne Sichtbarkeit"}
        en = {"A": "A high", "B": "B medium", "C": "C low", "D": "D no visibility"}
        return (de if lang == "de" else en)[k]

    # ------------------------------------------------- noindex / prune advice
    def prune_candidates(self, pages, dupe_key=None):
        """pages: iterable of dicts from the internal export (canonical keys).

        Returns rows for pages that carry no search value, with the reason.
        These are never handed out as fix-tasks; they are a decision list.
        """
        out = []
        for p in pages:
            u = p.get("address", "")
            if not u or p.get("status_code") != "200":
                continue
            if self.klass(u) != "D":
                continue
            reasons = []
            if self.has_performance:
                reasons.append("no_search_data")
            wc = int(p.get("word_count") or 0)
            if wc < 150:
                reasons.append("thin_content")
            if (p.get("indexability") or "").lower().startswith(("non", "nicht")):
                reasons.append("already_not_indexable")
            if dupe_key and dupe_key.get(u):
                reasons.append("near_duplicate")
            nd = int(p.get("near_dupes") or 0)
            if nd:
                reasons.append("near_duplicate")
            inl = int(p.get("unique_inlinks") or p.get("inlinks") or 0)
            if inl <= 1:
                reasons.append("hardly_linked")
            out.append({
                "url": u,
                "word_count": wc,
                "inlinks": inl,
                "clicks": self.clicks(u),
                "impressions": self.impressions(u),
                "reasons": sorted(set(reasons)),
            })
        out.sort(key=lambda r: (-len(r["reasons"]), r["url"]))
        return out


# -------------------------------------------------------------------- loaders
def load_gsc_csv(path):
    """accepts a CSV with url/clicks/impressions[/position] in any common spelling"""
    table = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        head = f.read(4096)
        f.seek(0)
        delim = "\t" if head.count("\t") > head.count(",") else ","
        for row in csv.DictReader(f, delimiter=delim):
            low = { (k or "").strip().lower(): v for k, v in row.items() }
            url = (low.get("url") or low.get("page") or low.get("seite")
                   or low.get("häufigste seiten") or low.get("top pages") or "")
            if not url.startswith("http"):
                continue
            def num(*keys):
                for k in keys:
                    v = low.get(k)
                    if v not in (None, ""):
                        return float(str(v).replace(".", "").replace(",", "."))
                return 0
            table[url] = {
                "clicks": int(num("clicks", "klicks")),
                "impressions": int(num("impressions", "impressionen")),
                "position": num("position", "durchschnittliche position", "average position"),
            }
    return table


def load_gsc_json(path):
    """the shape returned by the Search Console MCP (rows[].keys[0])"""
    d = json.load(open(path, encoding="utf-8"))
    rows = d.get("rows", d) if isinstance(d, dict) else d
    return {r["keys"][0]: {"clicks": r.get("clicks", 0),
                           "impressions": r.get("impressions", 0),
                           "position": r.get("position", 0)} for r in rows}


def load_any(path):
    if path.lower().endswith(".json"):
        return load_gsc_json(path)
    return load_gsc_csv(path)
