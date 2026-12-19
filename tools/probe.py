#!/usr/bin/env python3
"""probe.py — throughput probe for qwen38-27b on oMLX (run 3 setup).

Sends 1, 2 and 4 concurrent ~800-token requests. Records aggregate tok/s and
per-request latency to cycles/100-probe.json. Picks POOL_N: highest concurrency
whose aggregate throughput beats concurrency-1 by >=15%; falls back to 2 if the
endpoint serializes. Usage: python3 tools/probe.py
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm_key import get_endpoint

W = "/home/hermes/overnight-licensing-site"
MODEL = "qwen38-27b"
PROMPT = ("Write a detailed, plain-language 600-word explanation of how a residential "
          "building permit process works in a typical US city: application, plan review, "
          "inspections, final sign-off. Output only the essay, no headings, no preamble.")


def one_request(base, key, idx):
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 1000,
        "temperature": 0.3,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(
        f"{base}/chat/completions", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            resp = json.loads(r.read().decode())
        lat = time.time() - t0
        ch = resp["choices"][0]
        content = ch["message"].get("content") or ""
        usage = resp.get("usage", {}) or {}
        return {
            "idx": idx, "latency_s": round(lat, 1),
            "completion_tokens": usage.get("completion_tokens"),
            "tok_per_s": round((usage.get("completion_tokens") or 0) / lat, 1) if lat > 0 else 0,
            "chars": len(content), "finish_reason": ch.get("finish_reason"),
            "error": None,
        }
    except Exception as e:
        return {"idx": idx, "latency_s": round(time.time() - t0, 1), "error": str(e)[:200]}


def main():
    base, key = get_endpoint()
    results = {}
    for conc in (1, 2, 4):
        print(f"probing concurrency {conc}...", flush=True)
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=conc) as ex:
            reqs = list(ex.map(lambda i: one_request(base, key, i), range(conc)))
        wall = time.time() - t0
        ok = [r for r in reqs if not r.get("error") and r.get("completion_tokens")]
        total_tok = sum(r["completion_tokens"] for r in ok)
        agg = round(total_tok / wall, 1) if wall > 0 else 0
        results[str(conc)] = {
            "wall_s": round(wall, 1),
            "aggregate_tok_s": agg,
            "requests": reqs,
        }
        print(f"  conc={conc}: wall={wall:.1f}s aggregate={agg} tok/s "
              f"per-req latency={[r['latency_s'] for r in reqs]}", flush=True)
        time.sleep(3)

    base_agg = results["1"]["aggregate_tok_s"]
    pool_n = 1
    for conc in ("2", "4"):
        if results[conc]["aggregate_tok_s"] >= base_agg * 1.15:
            pool_n = int(conc)
    if pool_n == 1:
        pool_n = 2  # fallback per run-3 rules: POOL_N=2 still useful (overlap with orchestrator)
    results["POOL_N"] = pool_n
    results["model"] = MODEL
    results["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = os.path.join(W, "cycles", "100-probe.json")
    json.dump(results, open(out, "w"), indent=1)
    print(f"POOL_N={pool_n} -> {out}")


if __name__ == "__main__":
    main()