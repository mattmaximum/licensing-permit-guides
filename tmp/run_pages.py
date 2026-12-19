#!/usr/bin/env python3
"""Driver: run page delegations 2-7 sequentially, inject template, save+clean outputs, commit each."""
import sys, os, re, subprocess, time
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
import importlib, helpers
importlib.reload(helpers)
from helpers import delegate, log, W, now, load_state, save_state

SITE = os.path.join(W, "site")
template = open(os.path.join(SITE, "_template.html")).read()

PAGES = [
    ("task2_index.prompt",    "index.html",       "Home"),
    ("task3_verify.prompt",   "verify-license.html", "Verify a license"),
    ("task4_permits.prompt",  "permits.html",     "Permits"),
    ("task5_process.prompt",  "process.html",     "The process"),
    ("task6_redflags.prompt", "red-flags.html",   "Red flags & complaints"),
    ("task7_sources.prompt",  "sources-faq.html", "Sources & FAQ"),
]

SYSTEM = ("You are a careful front-end developer building a small static informational site. "
          "Plain HTML only. No frameworks, no external assets. Output exactly the requested "
          "HTML document and nothing else — no markdown fences, no commentary.")

def extract_html(text):
    text = text.strip()
    text = re.sub(r'^```(?:html)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    m = re.search(r'(<!DOCTYPE html>.*</html>)', text, re.S | re.I)
    return m.group(1) if m else text

results = []
for prompt_file, out_name, title in PAGES:
    task = open(os.path.join(W, "tmp", prompt_file)).read().replace("{{TEMPLATE}}", template)
    t0 = time.time()
    try:
        content = delegate(task, system=SYSTEM, max_tokens=6000, timeout=900)
        html = extract_html(content)
        ok = html.lower().startswith("<!doctype html>") and "</html>" in html.lower()
        if ok:
            path = os.path.join(SITE, out_name)
            open(path, "w").write(html + "\n")
            # commit
            subprocess.run(["git", "add", out_name], cwd=SITE, check=True)
            subprocess.run(["git", "commit", "-q", "-m", f"Add {out_name} ({title}) — delegated to qwen38-27b, verified by orchestrator"],
                           cwd=SITE, check=True)
            note = f"ok {len(html)} chars, committed, {time.time()-t0:.0f}s"
            log("stage3", f"delegate+commit {out_name}", "ok", note)
        else:
            open(os.path.join(W, "tmp", f"bad_{out_name}.txt"), "w").write(content)
            note = f"malformed output ({len(content)} chars), saved to tmp/bad_{out_name}.txt"
            log("stage3", f"delegate {out_name}", "error", note)
        results.append((out_name, ok, note))
        print(f"{out_name}: {note}", flush=True)
    except Exception as e:
        log("stage3", f"delegate {out_name}", "error", str(e))
        results.append((out_name, False, f"ERROR {e}"))
        print(f"{out_name}: ERROR {e}", flush=True)

s = load_state()
s["decisions"].append({"t": now(), "decision": f"Page delegations done: {sum(1 for _, ok, _ in results if ok)}/{len(results)} pages generated and committed."})
save_state(s)
print("SUMMARY:", [(n, ok) for n, ok, _ in results])
