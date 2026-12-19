#!/usr/bin/env python3
"""Accept/reject sidekick fact-extraction output deterministically.

Every fact's "quote" must be a whitespace-normalized substring of the cleaned source
text (tools/source_text.py output, same max_chars as the brief). Reject the whole job
if any quote fails (re-queue with the failure reason), per run-3 §1.

Usage: python3 tools/facts_check.py <facts.out> <source-file> [max_chars]
Exit 0 = all quotes verified; prints JSON summary. Exit 1 = failure.
"""
import json
import re
import subprocess
import sys
import os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def repair_array(raw: str):
    """Parse the sidekick's JSON array, repairing dropped '{' braces.

    Returns (facts, repaired: bool) or (None, False) if unparseable.
    """
    m = re.search(r"\[.*\]", raw, re.S)
    if not m:
        return None, False
    s = m.group(0)
    for _ in range(20):
        try:
            return json.loads(s), s != m.group(0)
        except json.JSONDecodeError:
            fixed = re.sub(r',(\s*)("fact"\s*:)', r',\1{\2', s)
            fixed = re.sub(r'(\[\s*)("fact"\s*:)', r'\1{\2', fixed)
            if fixed == s:
                return None, False
            s = fixed
    return None, False


def main():
    out_path, src_path = sys.argv[1], sys.argv[2]
    max_chars = sys.argv[3] if len(sys.argv) > 3 else "14000"
    raw = open(out_path, encoding="utf-8", errors="replace").read()
    # model sometimes wraps in ```json fences and drops '{' braces
    facts, _repaired = repair_array(raw)
    if facts is None:
        print(json.dumps({"ok": False, "error": "no parseable JSON array in output"}))
        sys.exit(1)
    r = subprocess.run(["python3", os.path.join(W, "tools/source_text.py"), src_path, max_chars],
                       capture_output=True, text=True, cwd=W)
    src = norm(r.stdout)
    ok, bad = [], []
    for f in facts:
        q = norm(f.get("quote", ""))
        if q and q in src:
            ok.append(f)
        else:
            bad.append({"fact": f.get("fact", "")[:80], "quote": (f.get("quote") or "")[:80]})
    summary = {"ok": not bad, "facts_total": len(facts), "facts_verified": len(ok),
               "facts_failed": len(bad), "failures": bad[:5]}
    print(json.dumps(summary, indent=1))
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()