# -*- coding: utf-8 -*-
"""Turn classified Screaming Frog exports into findings.

A finding is one concrete piece of work: the page to open, what to change there,
and how sure we are about the target. Findings carry the relevance of the page
they sit on so the workbook can be ordered by what actually pays off.
"""
import collections, re

from . import columns as C
from .findings import CATALOGUE
from .matching import LinkResolver, find_template_patterns, CONF_SAFE, CONF_CHECK, CONF_OPEN, CONF_REMOVE

THIN_WORDS = 150

# detail strings are data, not instructions; the language is set by the caller
LANG = "en"
_STR = {
    "en": {"words": "%d words", "no_subheads": "no subheadings in a long text",
           "ctx": "%d of them from body text"},
    "de": {"words": "%d Wörter", "no_subheads": "keine Zwischenüberschriften bei längerem Text",
           "ctx": "%d davon aus dem Fließtext"},
}


def set_language(lang):
    global LANG, WORDS_LABEL, NO_SUBHEADS, CTX_LABEL
    LANG = lang if lang in _STR else "en"
    WORDS_LABEL = _STR[LANG]["words"]
    NO_SUBHEADS = _STR[LANG]["no_subheads"]
    CTX_LABEL = _STR[LANG]["ctx"]


set_language("en")


def _int(v, d=0):
    try:
        return int(float(str(v).replace(",", ".")))
    except (TypeError, ValueError):
        return d


class Crawl:
    """Everything the analysis needs, already normalised."""

    def __init__(self, files, relevance, domain=None):
        """files: {export_type: [paths]} from columns.scan_folder, plus optional
        'inlinks_error' / 'inlinks_3xx' subtype keys resolved by the caller."""
        self.files = files
        self.rel = relevance
        self.pages = []
        for p in files.get("internal_html", []):
            self.pages += C.load(p)
        self.domain = domain or self._guess_domain()
        self.by_url = {r.get("address", ""): r for r in self.pages}
        self.live = {r["address"] for r in self.pages
                     if r.get("status_code") == "200"
                     and not (r.get("indexability") or "").lower().startswith(("non", "nicht"))}
        self.titles = {}
        for r in self.pages:
            if r.get("address") in self.live:
                self.titles[r["address"]] = (r.get("title") or r.get("h1") or "").strip()
        self.redirect_map = {r["address"]: r.get("redirect_url", "")
                             for r in self.pages if (r.get("redirect_url") or "").strip()}
        # a combined export can be registered under both keys, so filter by status
        self.error_inlinks = [r for r in self._load_many("inlinks_error")
                              if (r.get("status_code") or "0").strip().startswith(("4", "5"))
                              or (r.get("status_code") or "").strip() in ("0", "")]
        self.redirect_inlinks = [r for r in self._load_many("inlinks_3xx")
                                 if (r.get("status_code") or "").strip().startswith("3")]
        self.image_inlinks = self._load_many("image_inlinks")
        self.chains = self._load_many("redirect_chains")
        self.all_inlinks = self._load_many("all_inlinks")
        self.hreflang = self._load_many("hreflang")
        self.orphans = self._load_many("orphan_pages")
        self.notes = []

    def _load_many(self, key):
        out = []
        for p in self.files.get(key, []):
            out += C.load(p)
        return out

    def _guess_domain(self):
        for r in self.pages:
            a = r.get("address", "")
            m = re.match(r"^(https?://[^/]+)", a)
            if m:
                return m.group(1)
        return ""

    def is_multilingual(self):
        if self.hreflang:
            return True
        langs = {(r.get("raw:language") or r.get("language") or "").strip()[:2]
                 for r in self.pages}
        return len({l for l in langs if l}) > 1

    # ------------------------------------------------------------------ level 1
    def findings_level1(self):
        out = []
        errs = [r for r in self.error_inlinks]
        tpl_match, tpl_info = find_template_patterns(errs)
        resolver = LinkResolver(self.live, self.titles, self.domain)

        # one shared broken block -> a handful of tasks instead of hundreds of rows
        if tpl_info:
            per_page = collections.Counter(r.get("source", "") for r in errs
                                           if tpl_match(r.get("destination", "")))
            for page, n in per_page.items():
                out.append(self._f("broken_link_template", page,
                                   count=n,
                                   detail=", ".join(sorted(tpl_info["destinations"])[:4]),
                                   proposal="", confidence=CONF_REMOVE))
            self.notes.append({
                "kind": "template_block",
                "hits": tpl_info["hits"],
                "pages": len(tpl_info["pages"]),
                "evidence": tpl_info["evidence"],
            })

        # individual broken links
        for r in errs:
            dest = r.get("destination", "")
            src = r.get("source", "")
            if tpl_match and tpl_match(dest):
                continue
            code = (r.get("status_code") or "").strip()
            typ = (r.get("type") or "").lower()
            if "sitemap" in typ:
                out.append(self._f("sitemap_404", dest, detail=dest, role_override="tech"))
                continue
            if code.startswith("5"):
                out.append(self._f("server_error", dest, detail=src))
                continue
            if code in ("0", ""):
                out.append(self._f("no_response", dest, detail=src))
                continue
            prop, conf, reason = resolver.resolve(dest, r.get("anchor", ""))
            fid = "broken_link_remove" if conf == CONF_REMOVE else "broken_link_content"
            out.append(self._f(fid, src,
                               anchor=r.get("anchor", "").strip(),
                               target=dest, proposal=prop, confidence=conf,
                               reason=reason,
                               position=r.get("link_position", "")))

        # pages that are broken themselves
        for r in self.pages:
            code = (r.get("status_code") or "").strip()
            u = r.get("address", "")
            if code.startswith("5"):
                out.append(self._f("server_error", u, detail=r.get("status", "")))

        # titles, headings, empty pages
        for r in self.pages:
            u = r.get("address", "")
            if u not in self.live:
                continue
            if not (r.get("title") or "").strip():
                out.append(self._f("missing_title", u, current="",
                                   proposal=self._title_from_h1(r)))
            if not (r.get("h1") or "").strip():
                out.append(self._f("missing_h1", u, current=(r.get("title") or "")))
            if _int(r.get("word_count")) < THIN_WORDS:
                out.append(self._f("empty_page", u, count=_int(r.get("word_count")),
                                   detail=WORDS_LABEL % _int(r.get("word_count"))))

        # redirect chains and loops
        for r in self.chains:
            addr = r.get("address", "")
            hops = _int(r.get("num_redirects"))
            final_code = (r.get("final_status") or "").strip()
            if (r.get("loop") or "").lower() in ("true", "wahr", "ja", "yes"):
                out.append(self._f("redirect_loop", addr, detail=r.get("final_address", ""),
                                   count=hops))
            elif final_code.startswith("4") or final_code.startswith("5"):
                out.append(self._f("redirect_to_404", addr,
                                   detail=f"{r.get('final_address','')} ({final_code})", count=hops))
            elif hops >= 3:
                out.append(self._f("redirect_chain", addr, detail=r.get("final_address", ""),
                                   count=hops))

        # hreflang
        for r in self.hreflang:
            out.append(self._f("hreflang_issue", r.get("address", ""),
                               detail=r.get("hreflang_url", "")))

        # one decision row per broken destination, so the call is made once
        undecided = collections.defaultdict(lambda: {"n": 0, "anchors": collections.Counter(),
                                                     "prop": "", "conf": "", "reason": ""})
        for f in out:
            if f["finding"] != "broken_link_content" or f["confidence"] == CONF_SAFE:
                continue
            g = undecided[f["target"]]
            g["n"] += 1
            if f["anchor"]:
                g["anchors"][f["anchor"]] += 1
            g["prop"], g["conf"], g["reason"] = f["proposal"], f["confidence"], f["reason"]
        for dest, g in undecided.items():
            top = g["anchors"].most_common(1)
            out.append(self._f("link_target_decision", dest,
                               count=g["n"], anchor=top[0][0] if top else "",
                               proposal=g["prop"], confidence=g["conf"], reason=g["reason"]))

        # noindex candidates
        for row in self.rel.prune_candidates(self.pages):
            out.append(self._f("prune_candidate", row["url"],
                               detail=", ".join(row["reasons"]),
                               count=row["word_count"]))
        return out

    # ------------------------------------------------------------------ level 2
    def findings_level2(self):
        out = []

        # links that travel through a redirect
        for r in self.redirect_inlinks:
            dest = r.get("destination", "")
            target = self.redirect_map.get(dest, "")
            if not target and dest.startswith("http://"):
                target = "https://" + dest[len("http://"):]
            if not target:
                continue
            out.append(self._f("link_to_redirect", r.get("source", ""),
                               anchor=r.get("anchor", "").strip(),
                               target=dest, proposal=target, confidence=CONF_SAFE,
                               position=r.get("link_position", "")))

        live_pages = [r for r in self.pages if r.get("address") in self.live]

        # duplicate titles / descriptions
        for field, fid in (("title", "duplicate_title"), ("meta_desc", "duplicate_meta_desc")):
            groups = collections.defaultdict(list)
            for r in live_pages:
                v = (r.get(field) or "").strip()
                if v:
                    groups[v].append(r)
            for v, rs in groups.items():
                if len(rs) < 2:
                    continue
                for r in rs:
                    u = r["address"]
                    if self.rel.klass(u) == "D":
                        continue
                    others = [x["address"] for x in rs if x["address"] != u]
                    out.append(self._f(fid, u, current=v,
                                       detail=" | ".join(others[:6]),
                                       count=len(rs),
                                       proposal=self._title_proposal(r) if field == "title" else ""))

        # missing description, heading problems
        for r in live_pages:
            u = r["address"]
            if self.rel.klass(u) == "D":
                continue
            if not (r.get("meta_desc") or "").strip():
                out.append(self._f("missing_meta_desc", u, current=(r.get("title") or "")))
            if (r.get("h1_2") or "").strip():
                out.append(self._f("multiple_h1", u, current=(r.get("h1") or ""),
                                   detail=(r.get("h1_2") or "")))
            if not (r.get("h2") or "").strip() and _int(r.get("word_count")) > 400:
                out.append(self._f("heading_gap", u, current=(r.get("h1") or ""),
                                   detail=NO_SUBHEADS))

        # images without alternative text, grouped by image
        by_img = collections.defaultdict(set)
        for r in self.image_inlinks:
            if (r.get("alt_text") or "").strip():
                continue
            by_img[r.get("destination", "")].add(r.get("source", ""))
        host = re.sub(r"^https?://", "", self.domain).lower()
        for img_url, pages in by_img.items():
            if not img_url:
                continue
            best = min(pages, key=self.rel.rank) if pages else ""
            if best and self.rel.klass(best) == "D":
                continue
            internal = host in img_url.lower()
            fid = "image_missing_alt" if internal else "image_external_alt"
            out.append(self._f(fid, best, target=img_url, count=len(pages),
                               detail=img_url.rsplit("/", 1)[-1] if internal else "",
                               proposal=self._alt_proposal(img_url) if internal else ""))
        return out

    # ------------------------------------------------------------------ level 3
    def findings_level3(self):
        out = []
        if not self.all_inlinks:
            return out

        inbound = collections.Counter()
        contextual = collections.Counter()
        for r in self.all_inlinks:
            d = r.get("destination", "")
            if not d:
                continue
            inbound[d] += 1
            pos = (r.get("link_position") or "").strip().lower()
            if pos in ("content", "inhalt", "contenu", ""):
                contextual[d] += 1

        for r in self.pages:
            u = r.get("address", "")
            if u not in self.live:
                continue
            k = self.rel.klass(u)
            depth = _int(r.get("crawl_depth"), 99)
            total, ctx = inbound.get(u, 0), contextual.get(u, 0)

            if total == 0:
                out.append(self._f("orphan_page", u, count=0))
            elif k == "A" and total < 5:
                out.append(self._f("top_page_underlinked", u, count=total,
                                   detail=CTX_LABEL % ctx))
            elif k in ("A", "B") and total >= 3 and ctx == 0:
                out.append(self._f("navigation_only", u, count=total))
            if k in ("A", "B") and depth >= 5:
                out.append(self._f("deep_page", u, count=depth))

        for r in self.orphans:
            u = r.get("address", "")
            if u and u not in inbound:
                out.append(self._f("orphan_page", u, count=0, detail=r.get("source", "")))

        # where does internal linking actually go?
        share_d = sum(n for u, n in inbound.items() if self.rel.klass(u) == "D")
        total_links = sum(inbound.values()) or 1
        if share_d / total_links > 0.25:
            worst = sorted(((n, u) for u, n in inbound.items() if self.rel.klass(u) == "D"),
                           reverse=True)[:10]
            out.append(self._f("link_equity_leak", self.domain,
                               count=round(share_d / total_links * 100),
                               detail="; ".join(u for _, u in worst)))
        return out

    # ------------------------------------------------------------------ helpers
    def brand_suffix(self):
        """The suffix most titles on this site end with, e.g. ' | Brand'.

        Derived from the crawl rather than configured: whatever tail the majority of
        titles share is the site's convention, and a drafted title should keep it.
        """
        if getattr(self, "_suffix", None) is not None:
            return self._suffix
        tails = collections.Counter()
        for r in self.pages:
            t = (r.get("title") or "").strip()
            m = re.search(r"(\s*[:|·–—-]\s*[^:|·–—-]{2,40})$", t)
            if m:
                tails[m.group(1)] += 1
        self._suffix = ""
        if tails:
            tail, n = tails.most_common(1)[0]
            if n >= max(3, 0.3 * len([r for r in self.pages if (r.get("title") or "").strip()])):
                self._suffix = tail
        return self._suffix

    def _title_from_h1(self, row):
        """A page with no title but a heading already states its own subject."""
        h1 = (row.get("h1") or "").strip()
        if not h1:
            return ""
        return f"{h1}{self.brand_suffix()}"

    def _title_proposal(self, row):
        """a first draft only; the workbook marks it as needing sign-off"""
        h1 = (row.get("h1") or "").strip()
        title = (row.get("title") or "").strip()
        base = re.sub(r"\s*[:|–—-]\s*[^:|]{0,40}$", "", title).strip()
        suffix = title[len(base):] if base and title.startswith(base) else ""
        seg = [s for s in re.sub(r"^https?://[^/]+", "", row.get("address", "")).strip("/").split("/")
               if s and not s.startswith("index.")]
        context = seg[-2].replace("-", " ").replace("_", " ").title() if len(seg) >= 2 else ""
        if h1 and h1.lower() != base.lower():
            return f"{h1}{suffix}"
        if context:
            return f"{base} {context}{suffix}".replace("  ", " ")
        return ""

    @staticmethod
    def _alt_proposal(img_url):
        import os, urllib.parse
        n = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(img_url).path))
        n = re.sub(r"\.(jpe?g|png|gif|svg|webp|avif)$", "", n, flags=re.I)
        n = re.sub(r"[_\-]+", " ", n)
        n = re.sub(r"\s+", " ", n).strip()
        if len(n) < 4:
            return ""
        if re.fullmatch(r"[a-z0-9]{10,}", n.replace(" ", ""), flags=re.I):
            return ""
        if not re.search(r"[aeiouAEIOU]", n) or re.fullmatch(r"[\d\s]+", n):
            return ""
        return n

    def _f(self, fid, page, **kw):
        meta = CATALOGUE[fid]
        role = kw.pop("role_override", None) or meta["role"]
        return dict(
            finding=fid, role=role, level=meta["level"], severity=meta["severity"],
            approval=meta["approval"], page=page,
            relevance=self.rel.klass(page) if page.startswith("http") else "A",
            clicks=self.rel.clicks(page) if page.startswith("http") else 0,
            impressions=self.rel.impressions(page) if page.startswith("http") else 0,
            anchor=kw.get("anchor", ""), target=kw.get("target", ""),
            current=kw.get("current", ""), proposal=kw.get("proposal", ""),
            confidence=kw.get("confidence", ""), reason=kw.get("reason", ""),
            detail=kw.get("detail", ""), count=kw.get("count", ""),
            position=kw.get("position", ""),
        )


def collect(crawl, level):
    out = crawl.findings_level1()
    if level >= 2:
        out += crawl.findings_level2()
    if level >= 3:
        out += crawl.findings_level3()
    # confidence downgrades the priority, relevance and severity drive it up
    rank = {"A": 0, "B": 1, "C": 2, "D": 3}
    conf_rank = {CONF_SAFE: 0, CONF_REMOVE: 0, "": 1, CONF_CHECK: 2, CONF_OPEN: 3}
    out.sort(key=lambda f: (f["severity"], rank[f["relevance"]],
                            conf_rank.get(f["confidence"], 1), -int(f["clicks"] or 0), f["page"]))
    return out
