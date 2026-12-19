#!/usr/bin/env python3
"""Stage 1 retry 2 for roofing-fl (state domain rule) + readability sanity on all official pages."""
import sys, json, os, re
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import *

s = load_state()
s["retries"]["stage1-official-fix"] = 2
cands = json.load(open(os.path.join(W, "research", "candidates.json")))
by_id = {c["id"]: c for c in cands}

# retry 2: accept .gov OR known state-agency domains (myfloridalicense.com = FL DBPR)
q = "Florida Construction Industry Licensing Board roofing myfloridalicense verify license"
res = searxng(q)
p = os.path.join(SOURCES, "search-roofing-fl-official-fix3.json")
json.dump({"query": q, "engine": "searxng-local", "fetched_at": now(), "results": res}, open(p, "w"), indent=1)
STATE_DOMAINS = (".gov", "myfloridalicense.com", "myfloridadlp.com", "flsenate.gov", "florida.gov")
best = None
for r in res:
    u = r.get("url", "")
    score = 0
    if any(d in u for d in STATE_DOMAINS): score += 4
    t = (r.get("title", "") + " " + r.get("content", "")).lower()
    for w in ("license", "licensing", "board", "verify", "search", "roofing"):
        if w in t: score += 1
    if best is None or score > best[0]:
        best = (score, r)
if best:
    url = best[1]["url"]
    status, note, base = fetch(url, save_as="official-roofing-fl-fix3")
    print(f"roofing-fl retry2: {status} {note} {url}")
    if status == 200 and any(d in url for d in STATE_DOMAINS):
        by_id["roofing-fl"]["official"] = {"url": url, "title": best[1].get("title",""),
            "status": status, "note": note, "saved": os.path.relpath(base, W) + ".html",
            "search_score": best[0], "fix_pass": 2}
        log("stage1", "fix official roofing-fl", "ok", url)

json.dump(cands, open(os.path.join(W, "research", "candidates.json"), "w"), indent=1)

# readability sanity: text length + key phrases on each saved official page
print("\n--- readability ---")
for c in cands:
    o = c["official"]
    path = os.path.join(W, o["saved"]) if o.get("saved") else None
    if path and os.path.exists(path):
        html = open(path, encoding="utf-8", errors="replace").read()
        txt = html_to_text(html)
        has_lookup = bool(re.search(r'(?i)(license|permit)', txt))
        print(f"{c['id']:16} chars={len(txt):7} license-words={has_lookup} first120={txt[:120]!r}")
    else:
        print(f"{c['id']:16} NO SAVED PAGE")
save_state(s)
