#!/usr/bin/env python3
"""orient.py NN — ORIENT step of a cycle: logs elapsed time (never estimated),
rebuilds working context ONLY from state.json, backlog.json and the previous
cycle's result file. Prints a compact summary. Usage: orient.py NNN
"""
import json, os, sys, time

W = "/home/hermes/overnight-licensing-site"

def main():
    cyc = sys.argv[1] if len(sys.argv) > 1 else "???"
    now = int(time.time())
    st = json.load(open(f"{W}/state.json"))
    elapsed = now - st["started_at"]
    hh, rem = divmod(elapsed, 3600)
    mm, ss = divmod(rem, 60)
    cutoff = st["time_rules"]["cycle_cutoff_epoch"]
    hard = st["time_rules"]["hard_stop_epoch"]
    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
    with open(f"{W}/run.log.jsonl", "a") as f:
        f.write(json.dumps({"ts": iso, "cycle": cyc, "event": "orient",
                            "elapsed_s": elapsed, "elapsed_hm": f"{hh}h{mm:02d}m"}) + "\n")
    print(f"== ORIENT cycle {cyc} ==")
    print(f"elapsed: {elapsed}s ({hh}h{mm:02d}m{ss:02d}s) | cycle cutoff in {cutoff - now}s "
          f"| hard stop in {hard - now}s")
    print(f"improve_done={st['improve_cycles_done']} explore_done={st['explore_cycles_done']} "
          f"improve_since_last_explore={st['improve_since_last_explore']} "
          f"no_delta_streak={st['last_consecutive_no_delta']}")
    hb = st["next_heartbeat"]
    if not hb["h1_done"] and now >= hb["h1_epoch"]:
        print("!! HEARTBEAT DUE: 1h mark passed — post Discord heartbeat now")
    if not hb["h2_done"] and now >= hb["h2_epoch"]:
        print("!! HEARTBEAT DUE: 2h mark passed — post Discord heartbeat now")
    if now >= cutoff:
        print("!! CYCLE CUTOFF REACHED — do not start this cycle; go to wrap-up")
    # sites
    for name, s in st["sites"].items():
        print(f"site {name}: {s.get('name')} dir={s['dir']} port={s.get('port')} url={s.get('url')} "
              f"pages={s.get('pages')} unverified={s.get('unverified_claims')}")
    # backlog open items
    bl = json.load(open(f"{W}/backlog.json"))
    open_items = [b for b in bl if b["status"] == "open"]
    open_items.sort(key=lambda b: b["priority"])
    print(f"backlog open: {len(open_items)}")
    for b in open_items[:12]:
        print(f"  [{b['priority']}] {b['id']} ({b['type']}, {b['target']}): {b['title']}")
    # previous cycle result
    cycles = sorted(f for f in os.listdir(f"{W}/cycles") if f.endswith("-result.md"))
    if cycles:
        last = cycles[-1]
        print(f"last result file: cycles/{last}")
        txt = open(f"{W}/cycles/{last}").read()
        print("--- last result (first 1200 chars) ---")
        print(txt[:1200])
    else:
        print("no previous cycle result; baseline: cycles/000-baseline.json")

if __name__ == "__main__":
    main()
