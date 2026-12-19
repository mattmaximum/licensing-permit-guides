#!/usr/bin/env python3
"""Stage 3 prep: state transition + fetch extra sources for plumbing-tx build."""
import sys, json, os
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import *

s = load_state()
s["stage_ends"]["stage2-prioritize"] = now()
s["stage_starts"]["stage3-build"] = now()
s["current_stage"] = "stage3-build"
s["decisions"].append({"t": now(), "decision": "Winner: plumbing-tx (total 9; pest-ca tied but loses tie-break: no permit pathway). Site = 'How to verify a plumbing contractor and pull a plumbing permit in Texas.'"})
save_state(s)
log("stage2", "decision.md written", "ok", "winner plumbing-tx")

# extra sources
extra = []
for url, name in [
    ("https://www.tdlr.texas.gov/verify.htm", "tdlr-verify"),
    ("https://tsbpe.texas.gov/", "tsbpe-home"),
]:
    status, note, base = fetch(url, save_as=f"src-{name}")
    extra.append((url, status, note, base))
    log("stage3", f"fetch extra {name}", "ok" if status == 200 else "error", f"{status} {note}")
    print(f"{name}: {status} {note}")

# local permit office evidence: search for a city/county plumbing permit page
res = searxng("city plumbing permit required building department texas official")
p = os.path.join(SOURCES, "search-plumbing-tx-permits-local.json")
json.dump({"query": "city plumbing permit required building department texas official",
           "engine": "searxng-local", "fetched_at": now(), "results": res}, open(p, "w"), indent=1)
best = None
for r in res:
    u = r.get("url", "")
    if ".gov" in u and any(w in (r.get("title","")+r.get("content","")).lower() for w in ("permit", "plumbing")):
        best = r
        break
if best:
    status, note, base = fetch(best["url"], save_as="src-local-plumbing-permit")
    extra.append((best["url"], status, note, base))
    print(f"local-permit: {status} {note} <- {best['url']}")
    log("stage3", "fetch local permit example", "ok" if status == 200 else "error", best["url"])
else:
    print("local-permit: no .gov candidate found")
    s["open_problems"].append("No city .gov plumbing-permit page found in first search; permit-locality claim may need unverified flag.")

json.dump({"extra_sources": [{"url": u, "status": st, "note": n, "saved": os.path.relpath(b, W)+".html" if b else None} for u, st, n, b in extra]},
          open(os.path.join(W, "research", "extra_sources.json"), "w"), indent=1)
save_state(s)
print("done")
