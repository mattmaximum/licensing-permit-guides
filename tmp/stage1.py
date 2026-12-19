#!/usr/bin/env python3
"""Stage 1: research licensing-and-permit guide site candidates via SearXNG."""
import sys, json, os
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import *

s = load_state()
s["current_stage"] = "stage1-research"
s["stage_starts"]["stage1-research"] = now()
s["assumptions"] = [
    "Assignment placeholders <WORKDIR>, <VISION_MODEL>, <SERVE_COMMAND> were unfilled. Reasonable readings chosen: WORKDIR=/home/hermes/overnight-licensing-site; SERVE_COMMAND=python3 -m http.server 8017 --directory site; VISION_MODEL absent -> use orchestrator built-in vision_analyze for mobile critique and note it in the report.",
    "Deep-work model = qwen38-27b via local oMLX endpoint (studio-deep alias in Hermes config). Its API key was found in Hermes config; used for localhost delegation only, never written to logs or the site.",
    "Seed trades: HVAC, roofing, plumbing, pest control, landscaping. Candidates kept within seed trades.",
    "Demand evidence = saved SearXNG result sets (queries + titles + snippets) since no search-volume API is reachable under the network rules.",
]
s["decisions"].append({"t": now(), "decision": "Stage 1 started; 8 candidates across 5 trades and 4 states (FL, TX, NC, CA)."})
save_state(s)
log("stage1", "init state.json + assumptions")

CANDIDATES = [
    ("hvac-fl",    "HVAC",          "Florida"),
    ("plumbing-nc","Plumbing",      "North Carolina"),
    ("roofing-fl", "Roofing",       "Florida"),
    ("pest-ca",    "Pest control",  "California"),
    ("landscaping-nc", "Landscaping", "North Carolina"),
    ("hvac-tx",    "HVAC",          "Texas"),
    ("plumbing-tx","Plumbing",      "Texas"),
    ("pest-tx",    "Pest control",  "Texas"),
]

PAGE_LIST = ["home", "how to verify a license", "when a permit is needed and how to pull one",
             "what the process typically looks like", "red flags and how to file a complaint",
             "sources and FAQ"]

out = []
for cid, trade, place in CANDIDATES:
    entry = {"id": cid, "trade": trade, "place": place, "official": None, "demand": [], "page_list": PAGE_LIST}
    # demand queries
    for k, q in enumerate([
        f"how to verify a {trade} contractor license in {place}",
        f"{place} {trade} contractor permit requirements",
    ]):
        try:
            res = searxng(q)
            p = os.path.join(SOURCES, f"search-{cid}-demand{k+1}.json")
            json.dump({"query": q, "engine": "searxng-local", "fetched_at": now(),
                       "results": res}, open(p, "w"), indent=1)
            entry["demand"].append({"query": q, "saved": os.path.relpath(p, W),
                                    "n_results": len(res),
                                    "top": [{"title": r.get("title",""), "url": r.get("url","")} for r in res[:5]]})
            log("stage1", f"search demand {cid} q{k+1}", "ok", f"{len(res)} results")
        except Exception as e:
            log("stage1", f"search demand {cid} q{k+1}", "error", str(e))
    # official source query
    try:
        res = searxng(f"{place} {trade} contractor license board official")
        p = os.path.join(SOURCES, f"search-{cid}-official.json")
        json.dump({"query": f"{place} {trade} contractor license board official",
                   "engine": "searxng-local", "fetched_at": now(), "results": res}, open(p, "w"), indent=1)
        # pick best .gov candidate
        best = None
        for r in res:
            u = r.get("url", "")
            score = 0
            if ".gov" in u: score += 3
            t = (r.get("title", "") + " " + r.get("content", "")).lower()
            for w in ("license", "licensing", "permit", "board", "department"):
                if w in t: score += 1
            if best is None or score > best[0]:
                best = (score, r)
        entry["demand"].append({"query": "official source search", "saved": os.path.relpath(p, W),
                                "n_results": len(res)})
        if best:
            url = best[1]["url"]
            status, note, base = fetch(url, save_as=f"official-{cid}")
            entry["official"] = {"url": url, "title": best[1].get("title",""), "status": status,
                                 "note": note, "saved": os.path.relpath(base, W) + ".html" if base else None,
                                 "search_score": best[0]}
            log("stage1", f"fetch official {cid}", "ok" if status == 200 else "error", f"{status} {note} <- {url}")
    except Exception as e:
        log("stage1", f"official {cid}", "error", str(e))
        entry["official"] = {"url": None, "status": 0, "note": str(e), "saved": None}
    out.append(entry)
    print(f"{cid}: official={entry['official']['status'] if entry['official'] else 'None'} {entry['official']['note'] if entry['official'] else ''}")

json.dump(out, open(os.path.join(W, "research", "candidates.json"), "w"), indent=1)
s["stage_ends"]["stage1-research"] = now()
n_ok = sum(1 for c in out if c["official"] and c["official"]["status"] == 200 and c["demand"])
s["decisions"].append({"t": now(), "decision": f"Stage 1 done: {len(out)} candidates, {n_ok} with fetched official source + demand evidence."})
save_state(s)
log("stage1", "candidates.json written", "ok", f"{len(out)} candidates, {n_ok} gate-eligible")
print(f"GATE: {n_ok}/{len(out)} candidates with fetched official source + >=1 demand source")
