#!/usr/bin/env python3
"""Adds a poster URL (third column) to movies.txt from Wikipedia's film articles.

Usage: python3 tools/posters.py [movies.txt]
Keeps posters already in the file and looks up only titles without one. Titles are looked
up 50 to a request (Wikipedia rate-limits shared addresses) as written, then as
"Title (film)", "(TV film)", "(TV special)" and recent "(YEAR film)" pages. A page counts
only when its short description or suffix calls it a film, movie or special, and the year
matches when the title carries one like "(1947)". So a wrong poster
is rarer than a missing one, and the TV shows a titled card for those.
"""
import json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

path = sys.argv[1] if len(sys.argv) > 1 else "movies.txt"
API = "https://en.wikipedia.org/w/api.php?"
UA = {"User-Agent": "christmas-movies-posters/1.0 (personal TV list)"}
KIND = re.compile(r"\b(film|movie|special|animated|telefilm)\b", re.I)

def norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = t.replace("&", " and ")
    t = re.sub(r"^(the|a|an)\s+", "", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())

def batch(names):
    """Wikipedia pages for up to 50 exact titles: {asked title: page}, following redirects."""
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "formatversion": 2, "redirects": 1,
        "titles": "|".join(names), "prop": "pageimages|description",
        "piprop": "thumbnail", "pithumbsize": 400, "pilicense": "any"})
    for attempt in range(6):
        try:
            # POST: 50 titles make a URL too long for a GET.
            req = urllib.request.Request(API.rstrip("?"), data=q.encode(), headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r).get("query", {})
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 30 * (attempt + 1))
    alias = {}
    for k in ("normalized", "redirects"):
        for x in d.get(k, []):
            alias[x["from"]] = x["to"]
    pages = {p["title"]: p for p in d.get("pages", []) if "missing" not in p}
    out = {}
    for n in names:
        t = n
        while t in alias:
            t = alias[t]
        if t in pages:
            out[n] = pages[t]
    return out

def good(page, year):
    desc = page.get("description", "")
    name = page.get("title", "")
    suffix = re.search(r"\(([^)]*)\)\s*$", name)
    tag = desc + " " + (suffix.group(1) if suffix else "")
    if not KIND.search(tag) or "disambiguation" in desc.lower():
        return None
    if year and year not in tag:
        return None
    src = (page.get("thumbnail", {}).get("source") or "").split("?")[0]
    return src if src and not src.lower().endswith(".svg.png") else None

def lookup_all(titles):
    """Tries each title as written, then with (film), (YEAR film), (TV film), (TV special)."""
    found = {}
    def variants(t):
        m = re.search(r"\((\d{4})\)\s*$", t)
        year = m.group(1) if m else None
        bare = re.sub(r"\s*\(\d{4}\)\s*$", "", t)
        if year:
            return year, [f"{bare} ({year} film)", f"{bare} ({year} TV film)", bare]
        return None, [bare, f"{bare} (film)", f"{bare} (TV film)", f"{bare} (TV special)",
                      f"{bare} (2024 film)", f"{bare} (2025 film)", f"{bare} (2026 film)"]
    for round_ in range(7):
        ask = {}
        for t in titles:
            if t in found:
                continue
            year, vs = variants(t)
            if round_ < len(vs):
                ask[vs[round_]] = (t, year)
        if not ask:
            break
        names = list(ask)
        for i in range(0, len(names), 50):
            got = batch(names[i:i + 50])
            for n, page in got.items():
                t, year = ask[n]
                src = good(page, year)
                if src and t not in found:
                    found[t] = src
            time.sleep(2)
    return found

def search(title):
    """One title through Wikipedia search, for the ones no page name matched (slow: one call each)."""
    m = re.search(r"\((\d{4})\)\s*$", title)
    year = m.group(1) if m else None
    bare = re.sub(r"\s*\(\d{4}\)\s*$", "", title)
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "formatversion": 2, "redirects": 1,
        "generator": "search", "gsrsearch": f"{bare} {year or ''} film".strip(), "gsrlimit": 6,
        "prop": "pageimages|description", "piprop": "thumbnail", "pithumbsize": 400,
        "pilicense": "any"})
    req = urllib.request.Request(API + q, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        pages = json.load(r).get("query", {}).get("pages", [])
    pages.sort(key=lambda p: p.get("index", 99))
    for p in pages:
        if norm(re.sub(r"\s*\([^)]*\)\s*$", "", p.get("title", ""))) == norm(bare):
            src = good(p, year)
            if src:
                return src
    return None

lines = open(path, encoding="utf-8").read().splitlines()
rows = []
for line in lines:
    if not line.strip() or line.startswith("#"):
        rows.append(line)
        continue
    f = [p.strip() for p in line.split("|")]
    poster = f[2] if len(f) > 2 and f[2].startswith("https://") else None
    rows.append([f[0], f[1] if len(f) > 1 else "", poster])
need = [r[0] for r in rows if isinstance(r, list) and not r[2]]
got = lookup_all(need) if need else {}
for t in need:
    if t in got:
        continue
    try:
        src = search(t)
    except (urllib.error.HTTPError, ValueError):
        break  # rate-limited: the rest waits for next week's run
    if src:
        got[t] = src
    time.sleep(1.5)
out, missing, found = [], [], 0
for r in rows:
    if not isinstance(r, list):
        out.append(r)
        continue
    title, services, poster = r[0], r[1], r[2] or got.get(r[0])
    if poster:
        found += 1
        out.append(f"{title} | {services} | {poster}")
    else:
        missing.append(title)
        out.append(f"{title} | {services}")
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"posters: {found}, without: {len(missing)}")
for t in missing:
    print("  no poster:", t)
