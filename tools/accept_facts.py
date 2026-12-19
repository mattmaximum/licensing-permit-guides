#!/usr/bin/env python3
"""Accept sidekick fact-extraction outputs: verify every quote against the saved
source, then merge verified facts into verify/facts/<site>.json.

Usage: python3 tools/accept_facts.py <site>
Reads jobs/done/facts-<source>.json (status ok) for all sources of the site,
runs tools/facts_check.py per output, merges verified facts. Prints summary.
"""
import glob
import json
import os
import re
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, "research", "sources")

SITE_SOURCES = {
    "electrical-pa": ["electrical-pa-phila-contractor-license", "electrical-pa-phila-electrical-permit",
                      "electrical-pa-phila-find-contractor", "electrical-pa-pittsburgh-trade-licenses",
                      "electrical-pa-pittsburgh-permitting", "electrical-pa-dli-contractor-licensing",
                      "electrical-pa-dos-electricians-board"],
    "contractor-tx": ["contractor-tx-houstaun-new-business-guide", "contractor-tx-austin-registration",
                      "contractor-tx-austin-select", "contractor-tx-dallas-guide",
                      "contractor-tx-sa-building-home-improvement", "contractor-tx-fortworth-registration"],
    "plumbing-nc": ["official-plumbing-nc", "plumbing-nc-board-applicant-info", "plumbing-nc-board-faq",
                    "plumbing-nc-board-renewal", "plumbing-nc-board-home",
                    "plumbing-nc-raleigh-residential-permits", "plumbing-nc-license-search"],
}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    site = sys.argv[1]
    out_file = os.path.join(W, "verify", "facts", f"{site}.json")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    existing = json.load(open(out_file)) if os.path.exists(out_file) else []
    seen = {(norm(f["fact"]), norm(f.get("quote", ""))) for f in existing}
    merged, stats = list(existing), {"sources_done": 0, "facts_new": 0, "facts_rejected": 0}
    pending = []
    for name in SITE_SOURCES[site]:
        done_p = os.path.join(W, "jobs", "done", f"facts-{name}.json")
        if not os.path.exists(done_p):
            done_p = os.path.join(W, "jobs2", "done", f"facts-{name}.json")
        if not os.path.exists(done_p):
            pending.append(name)
            continue
        d = json.load(open(done_p))
        if d.get("status") != "ok":
            pending.append(name + " (err)")
            continue
        stats["sources_done"] += 1
        ext = ".pdf" if os.path.exists(os.path.join(SRC, name + ".pdf")) else ".html"
        out_p = d.get("out") or os.path.join(W, "jobs", "facts", f"facts-{name}.out")
        if not os.path.exists(out_p):
            pending.append(name + " (no out)")
            continue
        r = subprocess.run(["python3", os.path.join(W, "tools", "facts_check.py"),
                            out_p, os.path.join(SRC, name + ext)],
                           capture_output=True, text=True, cwd=W)
        if r.returncode != 0:
            stats["facts_rejected"] += 1
            print(f"PARTIAL/REJECT {name}: {(r.stdout or r.stderr).strip()[:160]}")
            # continue: the independent substring check below admits only verified facts
        try:
            summary = json.loads(r.stdout)
        except Exception:
            summary = {}
        # re-read facts (facts_check printed summary; parse output file again)
        raw = open(out_p, encoding="utf-8", errors="replace").read()
        sys.path.insert(0, os.path.join(W, "tools"))
        from facts_check import repair_array
        facts, _ = repair_array(raw)
        facts = facts or []
        src = subprocess.run(["python3", os.path.join(W, "tools", "source_text.py"),
                              os.path.join(SRC, name + ext)], capture_output=True, text=True, cwd=W).stdout
        srcn = norm(src)
        for f in facts:
            q = norm(f.get("quote", ""))
            if q and q in srcn and (norm(f["fact"]), q) not in seen:
                seen.add((norm(f["fact"]), q))
                f["source"] = name
                f["source_url"] = open(os.path.join(SRC, name + ".url")).read().strip()
                merged.append(f)
                stats["facts_new"] += 1
    json.dump(merged, open(out_file, "w"), indent=1)
    print(json.dumps({**stats, "sources_pending": pending}))


if __name__ == "__main__":
    main()