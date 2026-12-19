#!/usr/bin/env python3
"""Stage 1 fix pass: replace weak official sources (retry 1, new approach: targeted queries)."""
import sys, json, os, re
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import *

s = load_state()
s["retries"]["stage1-official-fix"] = 1
cands = json.load(open(os.path.join(W, "research", "candidates.json")))
by_id = {c["id"]: c for c in cands}

FIX = {
    "roofing-fl": ["Florida Construction Industry Licensing Board roofing contractor license",
                   "DBPR Florida roofing contractor license verify myfloridalicense"],
    "hvac-fl":    ["Florida air conditioning contractor license DBPR chapter 489",
                   "MyFloridaLicense air conditioning contractor Florida verify license"],
    "landscaping-nc": ["North Carolina Landscape Contractors Licensing Board official website",
                       "NC landscape contractor license board nc.gov"],
    "hvac-tx":    ["TDLR Texas air conditioning contractor license search",
                   "Texas air conditioning refrigeration contractor license TDLR"],
}

for cid, queries in FIX.items():
    entry = by_id[cid]
    got = None
    for qi, q in enumerate(queries):
        try:
            res = searxng(q)
            p = os.path.join(SOURCES, f"search-{cid}-official-fix{qi+1}.json")
            json.dump({"query": q, "engine": "searxng-local", "fetched_at": now(), "results": res},
                      open(p, "w"), indent=1)
            best = None
            for r in res:
                u = r.get("url", "")
                score = 0
                if ".gov" in u: score += 4
                if any(b in u for b in ("myfloridalicense", "tdlr", "nc.gov")): score += 2
                t = (r.get("title", "") + " " + r.get("content", "")).lower()
                for w in ("license", "licensing", "board", "permit", "verify", "search"):
                    if w in t: score += 1
                if "coastroofs" in u or "com/" == u[-4:]: score -= 5  # avoid commercial sites
                if best is None or score > best[0]:
                    best = (score, r)
            if best:
                url = best[1]["url"]
                status, note, base = fetch(url, save_as=f"official-{cid}-fix{qi+1}")
                print(f"{cid} q{qi+1}: {status} {note} {url}")
                if status == 200 and ".gov" in url:
                    got = {"url": url, "title": best[1].get("title",""), "status": status,
                           "note": note, "saved": os.path.relpath(base, W) + ".html",
                           "search_score": best[0], "fix_pass": qi+1}
                    break
        except Exception as e:
            log("stage1", f"fix {cid} q{qi+1}", "error", str(e))
            print(f"{cid} q{qi+1}: ERROR {e}")
    if got:
        entry["official"] = got
        log("stage1", f"fix official {cid}", "ok", got["url"])
    else:
        s["open_problems"].append(f"{cid}: could not find a .gov official source after fix pass; kept previous.")
        log("stage1", f"fix official {cid}", "error", "no .gov found, kept previous")

json.dump(cands, open(os.path.join(W, "research", "candidates.json"), "w"), indent=1)
save_state(s)
for c in cands:
    o = c["official"]
    print(f"FINAL {c['id']:16} {o['status']} {o['url']}")
