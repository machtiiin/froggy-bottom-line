# -*- coding: utf-8 -*-
"""Work out where a broken link should point instead.

The person fixing the link cannot decide the target, so every broken destination
gets a proposal plus an honest confidence flag. Rules are ordered by how much
evidence they rest on; anything that cannot be corroborated stays "open" rather
than guessing, because a wrong "safe" proposal is worse than an empty cell.
"""
import collections, difflib, re

STOPWORDS = {
    "der", "die", "das", "und", "für", "von", "mit", "den", "dem", "des", "ein", "eine",
    "the", "and", "for", "of", "to", "in", "a", "an", "on", "at", "by", "with",
    "mehr", "hier", "klick", "click", "here", "more", "weitere", "weiter", "info",
    "informationen", "information", "read", "lesen", "seite", "page", "link",
}

CONF_SAFE, CONF_CHECK, CONF_OPEN, CONF_REMOVE = "safe", "check", "open", "remove"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tokens(s):
    return {w for w in norm(s).split() if len(w) > 2 and w not in STOPWORDS}


class LinkResolver:
    def __init__(self, live_urls, titles, domain, stale_patterns=None):
        """live_urls: set of reachable, indexable URLs
        titles:      {url: "title or h1"}
        domain:      "https://www.example.com"
        """
        self.live = set(live_urls)
        self.titles = titles
        self.domain = domain.rstrip("/")
        self.stale = re.compile(
            stale_patterns or r"/(form|node|event|events)/|(?:^|[/_-])(19|20)(0\d|1\d|2[0-5])(?:[/_-]|$)",
            re.I)
        self.by_slug = collections.defaultdict(list)
        for u in self.live:
            self.by_slug[self._slug(u)].append(u)
        self.by_title = collections.defaultdict(list)
        for u, t in titles.items():
            n = norm(self._strip_suffix(t))
            if len(n) > 4 and u not in self.by_title[n]:
                self.by_title[n].append(u)

    # ------------------------------------------------------------- helpers
    def path(self, u):
        return u.replace(self.domain, "") or "/"

    def _slug(self, u):
        q = self.path(u).rstrip("/")
        q = re.sub(r"/index\.html?$", "", q)
        q = re.sub(r"\.html?$", "", q)
        return q.split("/")[-1].lower()

    def _topcat(self, u):
        seg = self.path(u).strip("/").split("/")
        return seg[0] if seg else ""

    @staticmethod
    def _strip_suffix(t):
        """drop a trailing brand suffix like ' : Brand (Country)' or ' | Brand'"""
        return re.sub(r"\s*[:|–—-]\s*[^:|]{0,40}$", "", t or "").strip() or (t or "")

    def _title_hit(self, key, broken):
        c = self.by_title.get(key, [])
        if len(c) == 1:
            return c[0], True
        if not c:
            return None, False
        best = max(c, key=lambda u: difflib.SequenceMatcher(None, self.path(broken), self.path(u)).ratio())
        return best, False

    def _anchor_supports(self, anchor, candidate):
        """a candidate is only 'safe' if the visible link text does not contradict it"""
        if not anchor:
            return True
        at = tokens(anchor)
        if not at:
            return True
        kt = tokens(self.titles.get(candidate, "")) | tokens(self.path(candidate).replace("/", " "))
        if not kt:
            return False
        if at & kt:
            return True
        return difflib.SequenceMatcher(None, norm(anchor),
                                       norm(self.titles.get(candidate, ""))).ratio() >= 0.6

    # -------------------------------------------------------------- resolve
    def resolve(self, broken_url, anchor=""):
        """-> (proposal, confidence, reason_key)"""
        if self.stale.search(self.path(broken_url)):
            return "", CONF_REMOVE, "stale_target"

        a = norm(anchor)

        # 1 link text equals a live page's title -> strongest evidence
        if len(a) > 4 and a in self.by_title:
            u, unique = self._title_hit(a, broken_url)
            if u and unique:
                return u, CONF_SAFE, "anchor_equals_title"
            if u:
                return u, CONF_CHECK, "anchor_title_ambiguous"

        # 2 same last URL segment inside the same top-level section
        cands = self.by_slug.get(self._slug(broken_url), [])
        same = [u for u in cands if self._topcat(u) == self._topcat(broken_url)]
        if len(same) == 1:
            if self._anchor_supports(anchor, same[0]):
                return same[0], CONF_SAFE, "slug_same_section"
            return same[0], CONF_CHECK, "slug_contradicts_anchor"
        if len(cands) == 1:
            return cands[0], CONF_CHECK, "slug_other_section"

        # 3 link text close to a title
        if len(a) > 6:
            m = difflib.get_close_matches(a, list(self.by_title), n=1, cutoff=0.85)
            if m:
                u, _ = self._title_hit(m[0], broken_url)
                if u:
                    return u, CONF_CHECK, "anchor_similar_title"

        # 4 several pages share the slug -> pick the closest path
        if len(cands) > 1:
            best = max(cands, key=lambda u: difflib.SequenceMatcher(
                None, self.path(broken_url), self.path(u)).ratio())
            return best, CONF_CHECK, "slug_ambiguous"

        # 5 link text overlaps title and address of one live page
        at = tokens(anchor)
        if len(at) >= 2:
            best, score = None, 0.0
            for u in self.live:
                kt = tokens(self.titles.get(u, ""))
                if not kt:
                    continue
                s = len(at & kt) / len(at)
                s += 0.4 * len(at & tokens(self.path(u).replace("/", " "))) / len(at)
                if s > score:
                    best, score = u, s
            if best and score >= 1.0:
                return best, CONF_CHECK, "anchor_overlap"

        # 6 parent section still reachable -> stop-gap only
        q = re.sub(r"/index\.html?$", "", self.path(broken_url)).rstrip("/")
        while "/" in q.strip("/"):
            q = q.rsplit("/", 1)[0]
            for cand in (self.domain + q + "/index.html", self.domain + q + "/",
                         self.domain + q + ".html", self.domain + q):
                if cand in self.live:
                    return cand, CONF_CHECK, "parent_section"
        return "", CONF_OPEN, "no_candidate"


def _xpath_shape(p):
    """strip positional indices so the same template slot collapses to one key"""
    return re.sub(r"\[\d+\]", "", p or "").strip()


def _parent_dir(u):
    q = re.sub(r"/index\.html?$", "", u)
    q = re.sub(r"\.html?$", "", q)
    return q.rsplit("/", 1)[0] + "/" if "/" in q else u


def find_template_patterns(error_rows, min_hits=25, max_sources=25):
    """Detect broken links that all come from one shared building block.

    Hundreds of dead links traced back to a handful of pages are one broken module,
    not hundreds of editorial mistakes, and fixing the module once clears them all.
    The strongest evidence is an identical link path (the element's position in the
    markup); where the crawl carries no link paths, sibling target directories are
    used instead.

    Returns (matcher(dest) -> bool, info) or (None, None).
    """
    def evaluate(keyfunc, needs_paths):
        groups = collections.defaultdict(lambda: {"hits": 0, "sources": set(), "dests": set()})
        for r in error_rows:
            if needs_paths and not (r.get("link_path") or "").strip():
                continue
            g = groups[keyfunc(r)]
            g["hits"] += 1
            g["sources"].add(r.get("source", ""))
            g["dests"].add(r.get("destination", ""))
        best = None
        for key, g in groups.items():
            if (g["hits"] >= min_hits and len(g["sources"]) <= max_sources
                    and len(g["dests"]) >= 2):
                if not best or g["hits"] > best[1]["hits"]:
                    best = (key, g)
        return best

    best = evaluate(lambda r: _xpath_shape(r.get("link_path", "")), True)
    how = "link_path"
    if not best:
        best = evaluate(lambda r: _parent_dir(r.get("destination", "")), False)
        how = "target_directory"
    if not best:
        return None, None

    key, g = best
    dests = set(g["dests"])
    return (lambda d: d in dests), {
        "evidence": how,
        "key": key,
        "hits": g["hits"],
        "pages": sorted(g["sources"]),
        "destinations": sorted(dests),
    }
