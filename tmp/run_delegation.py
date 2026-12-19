#!/usr/bin/env python3
"""Delegation runner: reads prompt from argv[1], writes model output to argv[2], logs to run.log.jsonl."""
import sys, os
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import delegate, log, W, now, load_state, save_state

prompt_file, out_file, stage = sys.argv[1], sys.argv[2], sys.argv[3]
task = open(prompt_file).read()
system = ("You are a careful front-end developer building a small static informational site. "
          "Plain HTML, CSS, vanilla JS only. No frameworks, no external assets, no build steps. "
          "Output exactly what is asked, using the file markers given. Never invent facts or URLs.")
try:
    content = delegate(task, system=system, max_tokens=6000, timeout=1500)
    open(out_file, "w").write(content)
    log(stage, f"delegate {os.path.basename(prompt_file)}", "ok", f"-> {os.path.relpath(out_file, W)} ({len(content)} chars)")
    print(f"OK {len(content)} chars -> {out_file}")
except Exception as e:
    log(stage, f"delegate {os.path.basename(prompt_file)}", "error", str(e))
    print(f"ERROR: {e}")
    sys.exit(1)
