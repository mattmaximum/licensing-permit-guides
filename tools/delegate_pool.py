#!/usr/bin/env python3
"""delegate_pool.py — non-blocking job queue for qwen38-27b delegation (run 3).

Orchestrator drops jobs as jobs/queue/<id>.json and polls jobs/done/<id>.json.
A background worker keeps POOL_N jobs in flight. Never blocks the caller.

Job file (jobs/queue/<id>.json):
  {"id","type","model","thinking"(bool),"max_tokens","temperature",
   "prompt_file"(rel to W),"out"(rel to W),"queued_ts","notes"}

Done file (jobs/done/<id>.json):
  {"id","status"(ok|empty|truncated|error),"latency_s","chars","attempt",
   "finish_reason","thinking","mode_note","ts","error"?}

Ledger: jobs/ledger.jsonl — one JSON line per event (drop/queued/start/done/retry).

CLI:
  delegate_pool.py drop --id ID --type T --prompt-file P --out O [--max-tokens N]
                        [--thinking] [--model M] [--temperature F] [--notes S]
  delegate_pool.py status
  delegate_pool.py run --pool N            # daemon: keep N jobs in flight
  delegate_pool.py stats                   # busy % / counts from ledger
"""
import argparse, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm_key import get_endpoint

W = "/home/hermes/overnight-licensing-site"
_JD = os.environ.get("DELEGATE_JOBS_DIR")  # optional secondary jobs dir (queue2 etc.)
if _JD:
    QDIR = os.path.join(W, _JD, "queue")
    IDIR = os.path.join(W, _JD, "inflight")
    DDIR = os.path.join(W, _JD, "done")
else:
    QDIR = os.path.join(W, "jobs", "queue")
    IDIR = os.path.join(W, "jobs", "inflight")
    DDIR = os.path.join(W, "jobs", "done")
PDIR = os.path.join(W, "jobs", "prompts")
LEDGER = os.path.join(W, "jobs", "ledger.jsonl")
MAX_LIFETIME_S = 4 * 3600 + 1800  # daemon self-exit safety


def ensure_dirs():
    for d in (QDIR, IDIR, DDIR, PDIR):
        os.makedirs(d, exist_ok=True)


def ledger(event, **kw):
    ensure_dirs()
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "epoch": int(time.time()), "event": event}
    rec.update(kw)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def call_llm(job):
    """One chat completion. Returns dict with content/finish/usage or raises."""
    base, key = get_endpoint()  # key read at call time; never logged
    prompt = open(os.path.join(W, job["prompt_file"])).read()
    payload = {
        "model": job.get("model", "qwen38-27b"),
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": job.get("max_tokens", 6000),
        "temperature": job.get("temperature", 0.3),
        "chat_template_kwargs": {"enable_thinking": bool(job.get("thinking", False))},
    }
    req = urllib.request.Request(
        f"{base}/chat/completions", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1800) as r:
        resp = json.loads(r.read().decode())
    lat = time.time() - t0
    ch = resp["choices"][0]
    content = ch["message"].get("content") or ""
    usage = resp.get("usage", {}) or {}
    reasoning = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
    return {"content": content, "finish": ch.get("finish_reason"), "lat": lat,
            "completion_tokens": usage.get("completion_tokens"), "reasoning": reasoning}


def process(job):
    """Run one job with retry/empty-handling (reused from delegate.py)."""
    attempt, max_attempts = 1, 3
    thinking = bool(job.get("thinking", False))
    note = ""
    last_err = None
    while attempt <= max_attempts:
        ledger("start", id=job["id"], type=job.get("type"), attempt=attempt,
               thinking=thinking, max_tokens=job.get("max_tokens"))
        try:
            res = call_llm(job)
        except Exception as e:
            last_err = str(e)[:300]
            ledger("error", id=job["id"], attempt=attempt, error=last_err)
            attempt += 1
            time.sleep(5)
            continue
        content = res["content"]
        if not content.strip():
            # empty content: if thinking was on, retry with thinking off (run-3 rule)
            if thinking:
                note = "empty-with-thinking -> retried thinking-off"
                ledger("retry_empty_thinking", id=job["id"], attempt=attempt)
                thinking = False
                attempt += 1
                continue
            last_err = "empty content"
            ledger("empty", id=job["id"], attempt=attempt,
                   finish=res["finish"], reasoning_tokens=res["reasoning"])
            attempt += 1
            time.sleep(3)
            continue
        if res["finish"] == "length":
            job["max_tokens"] = int(job.get("max_tokens", 6000) * 1.5)
            note = (note + "; " if note else "") + f"truncated -> max_tokens={job['max_tokens']}"
            ledger("retry_truncated", id=job["id"], attempt=attempt, new_max=job["max_tokens"])
            attempt += 1
            continue
        # success
        out_rel = job.get("out")
        if out_rel:
            out_path = os.path.join(W, out_rel)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "w") as f:
                f.write(content)
        done = {"id": job["id"], "status": "ok", "latency_s": round(res["lat"], 1),
                "chars": len(content), "attempt": attempt, "finish_reason": res["finish"],
                "thinking": thinking, "mode_note": note, "type": job.get("type"),
                "completion_tokens": res["completion_tokens"],
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        json.dump(done, open(os.path.join(DDIR, job["id"] + ".json"), "w"), indent=1)
        ledger("done", id=job["id"], type=job.get("type"), status="ok", attempt=attempt,
               latency_s=done["latency_s"], chars=done["chars"], thinking=thinking,
               mode_note=note)
        return
    # exhausted attempts
    done = {"id": job["id"], "status": "error", "latency_s": 0, "chars": 0,
            "attempt": attempt - 1, "finish_reason": None, "thinking": thinking,
            "mode_note": note, "type": job.get("type"),
            "error": last_err or "exhausted retries",
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(done, open(os.path.join(DDIR, job["id"] + ".json"), "w"), indent=1)
    ledger("done", id=job["id"], type=job.get("type"), status="error",
           error=done["error"], attempt=done["attempt"])


def runDaemon(a):
    pool_n = a.pool
    ensure_dirs()
    ledger("daemon_start", pool_n=pool_n, pid=os.getpid())
    t_start = time.time()
    slots = ThreadPoolExecutor(max_workers=pool_n)
    futures = {}
    while time.time() - t_start < MAX_LIFETIME_S:
        # reap finished
        for fut in list(futures):
            if fut.done():
                claimed = futures.pop(fut)
                try:
                    os.remove(claimed)  # clear inflight marker on completion
                except OSError:
                    pass
        # fill slots
        while len(futures) < pool_n:
            queued = sorted(
                (os.path.join(QDIR, f) for f in os.listdir(QDIR) if f.endswith(".json")),
                key=os.path.getmtime)
            claimed = None
            for qf in queued:
                inflight = os.path.join(IDIR, os.path.basename(qf))
                try:
                    os.rename(qf, inflight)  # atomic claim
                    claimed = inflight
                    break
                except OSError:
                    continue
            if claimed is None:
                break
            job = json.load(open(claimed))
            futures[slots.submit(process, job)] = claimed
        if not futures:
            time.sleep(5)
        else:
            time.sleep(2)
    for f in futures:
        f.cancel()
    ledger("daemon_stop", reason="lifetime")


def cmd_drop(a):
    ensure_dirs()
    job = {"id": a.id, "type": a.type, "model": a.model or "qwen38-27b",
           "thinking": bool(a.thinking), "max_tokens": a.max_tokens,
           "temperature": a.temperature, "prompt_file": a.prompt_file,
           "out": a.out, "notes": a.notes or "",
           "queued_ts": int(time.time())}
    if not os.path.exists(os.path.join(W, a.prompt_file)):
        sys.exit(f"prompt file missing: {a.prompt_file}")
    qpath = os.path.join(QDIR, a.id + ".json")
    json.dump(job, open(qpath, "w"), indent=1)
    ledger("drop", id=a.id, type=a.type, prompt_file=a.prompt_file, out=a.out,
           max_tokens=a.max_tokens, thinking=job["thinking"])
    print(f"queued {a.id}")


def cmd_status(_):
    queued = sorted(f for f in os.listdir(QDIR) if f.endswith(".json")) if os.path.isdir(QDIR) else []
    inflight = sorted(f for f in os.listdir(IDIR) if f.endswith(".json")) if os.path.isdir(IDIR) else []
    done = sorted(f for f in os.listdir(DDIR) if f.endswith(".json")) if os.path.isdir(DDIR) else []
    print(f"queued={len(queued)} inflight={len(inflight)} done={len(done)}")
    for f in inflight:
        j = json.load(open(os.path.join(IDIR, f)))
        print(f"  inflight: {j['id']} ({j.get('type')}) thinking={j.get('thinking')}")
    recent = done[-8:]
    for f in recent:
        d = json.load(open(os.path.join(DDIR, f)))
        print(f"  done: {d['id']} status={d['status']} chars={d['chars']} "
              f"lat={d.get('latency_s')}s attempt={d['attempt']} thinking={d.get('thinking')}")


def cmd_stats(_):
    if not os.path.exists(LEDGER):
        print("no ledger yet")
        return
    evs = [json.loads(l) for l in open(LEDGER) if l.strip()]
    starts = [e for e in evs if e["event"] == "start"]
    dones = [e for e in evs if e["event"] == "done"]
    ok = [e for e in dones if e["status"] == "ok"]
    first_try = [e for e in ok if e.get("attempt") == 1]
    lats = sorted(e["latency_s"] for e in ok if e.get("latency_s"))
    med = lats[len(lats) // 2] if lats else 0
    # busy time: sum of (done.start_ts - start_ts) is unreliable; use overlap of start/done pairs by id+attempt
    # simpler: busy_s = sum over done events of latency recorded in done files
    busy = 0.0
    if os.path.isdir(DDIR):
        for f in os.listdir(DDIR):
            try:
                d = json.load(open(os.path.join(DDIR, f)))
                busy += float(d.get("latency_s") or 0)
            except Exception:
                pass
    print(f"jobs dropped={sum(1 for e in evs if e['event']=='drop')} "
          f"done={len(dones)} ok={len(ok)} error={len(dones)-len(ok)} "
          f"first_try_ok={len(first_try)} ({round(100*len(first_try)/max(1,len(ok)))}% of ok) "
          f"median_latency={med}s busy_s={round(busy)}")
    types = {}
    for e in ok:
        types[e.get("type")] = types.get(e.get("type"), 0) + 1
    print("by type (ok):", types)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("drop")
    d.add_argument("--id", required=True)
    d.add_argument("--type", required=True)
    d.add_argument("--prompt-file", required=True)
    d.add_argument("--out", default=None)
    d.add_argument("--max-tokens", type=int, default=6000)
    d.add_argument("--thinking", action="store_true")
    d.add_argument("--model", default=None)
    d.add_argument("--temperature", type=float, default=0.3)
    d.add_argument("--notes", default=None)
    sub.add_parser("status")
    sub.add_parser("stats")
    r = sub.add_parser("run")
    r.add_argument("--pool", type=int, required=True)
    a = ap.parse_args()
    {"drop": cmd_drop, "status": cmd_status, "stats": cmd_stats, "run": runDaemon}[a.cmd](a)


if __name__ == "__main__":
    main()