#!/usr/bin/env python3
"""Apply sidekick claim-fix outputs deterministically.

For each completed jobs/done/c102-fix-*.json (status ok), parse the JSON array,
splice each FIX/REMOVE into the target page at the <li> level, then verify:
  - html-validate passes on the patched page
  - every external href in the page is in (old hrefs ∪ fix source_urls)
  - every FIX quote is a whitespace-normalized substring of the cleaned saved source
Pages that fail any check are left untouched and reported (re-queue with reason).

Usage: python3 tools/apply_fixes.py [--dry]
"""
import glob
import html as htmllib
import json
import os
import re
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, "research", "sources")
VALIDATE = os.path.join(W, "tmp", "tools", "node_modules", ".bin", "html-validate")
SITE_DIRS = {"site": "site", "roofing-fl": "sites/roofing-fl", "hvac-fl": "sites/hvac-fl"}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def li_regex_for(text):
    """Regex matching a sentence even when inline tags sit between words."""
    words = [re.escape(w) for w in norm(text).split()]
    return re.compile(r"(?:\s|<[^>]+>)+".join(words), re.I)


def find_li(raw, text):
    rx = li_regex_for(text)
    m = rx.search(raw)
    if not m:
        return None
    start = raw.rfind("<li", 0, m.start())
    end = raw.find("</li>", m.end())
    if start == -1 or end == -1:
        return None
    return (start, end + 5)


def source_clean(url):
    for u in glob.glob(os.path.join(SRC, "*.url")):
        if open(u).read().strip().rstrip("/") == url.rstrip("/"):
            base = u[:-4]
            ext = ".pdf" if os.path.exists(base + ".pdf") else ".html"
            r = subprocess.run(["python3", os.path.join(W, "tools", "source_text.py"), base + ext],
                               capture_output=True, text=True, cwd=W)
            return norm(r.stdout)
    return None


def validate_page(path):
    r = subprocess.run([VALIDATE, "--formatter", "json", path], capture_output=True, text=True, cwd=W)
    try:
        msgs = json.loads(r.stdout)
        return sum(1 for m in msgs if m.get("severity", 0) >= 2)
    except Exception:
        return -1


def main():
    dry = "--dry" in sys.argv
    applied, failed = [], []
    for done_p in sorted(glob.glob(os.path.join(W, "jobs", "done", "c102-fix-*.json"))):
        d = json.load(open(done_p))
        if d.get("status") != "ok":
            failed.append((d.get("id"), "job not ok"))
            continue
        jid = d["id"]
        site = jid.split("-")[1] if jid.count("-") >= 2 else None
        # locate site + page from the prompt file
        prompt = open(os.path.join(W, "jobs", "prompts", jid + ".txt")).read()
        pm = re.search(r"PAGE: (\S+) \(published", prompt)
        if not pm:
            failed.append((jid, "cannot locate page in prompt"))
            continue
        page_path = pm.group(1)
        out_p = d["out"]
        raw = open(out_p, encoding="utf-8", errors="replace").read()
        m = re.search(r"\[.*\]", raw, re.S)
        if not m:
            failed.append((jid, "no JSON array"))
            continue
        fixes = json.loads(m.group(0))
        claims = {}
        for site_name, sitedir in SITE_DIRS.items():
            cf = os.path.join(W, "verify", "claims", site_name + ".json")
            if os.path.exists(cf):
                for c in json.load(open(cf))["claims"]:
                    claims[c["claim_id"]] = c
        page_full = os.path.join(W, page_path)
        new_html = open(page_full).read()
        old_hrefs = set(re.findall(r'href="(http[^"]+)"', new_html))
        problems = []
        # apply in reverse order of position so offsets stay valid
        edits = []
        for fx in fixes:
            cid = fx.get("claim_id")
            c = claims.get(cid)
            if not c:
                problems.append(f"{cid}: claim not found in claims file")
                continue
            span = find_li(new_html, c["text"])
            if not span:
                problems.append(f"{cid}: <li> not located on page")
                continue
            if fx.get("action") == "REMOVE":
                edits.append((span, None, cid, ""))
            else:
                nl = fx.get("new_li_html") or ""
                quote = norm(fx.get("quote") or "")
                su = fx.get("source_url") or ""
                if not nl.strip().startswith("<li"):
                    problems.append(f"{cid}: new_li_html missing")
                    continue
                if not quote:
                    problems.append(f"{cid}: FIX without quote")
                    continue
                src = source_clean(su)
                if src is None:
                    problems.append(f"{cid}: source_url not saved: {su}")
                    continue
                if quote not in src:
                    problems.append(f"{cid}: quote not verbatim in source")
                    continue
                edits.append((span, nl, cid, su))
        if problems:
            failed.append((jid, "; ".join(problems[:4])))
            continue
        for (start, end), repl, cid, su in sorted(edits, key=lambda e: -e[0][0]):
            new_html = new_html[:start] + (repl or "") + new_html[end:]
        # href check
        new_hrefs = set(re.findall(r'href="(http[^"]+)"', new_html))
        allowed = old_hrefs | {fx.get("source_url", "").rstrip("/") for fx in fixes if fx.get("source_url")}
        stray = {h.rstrip("/") for h in new_hrefs} - {a.rstrip("/") for a in allowed}
        if stray:
            failed.append((jid, f"stray hrefs: {stray}"))
            continue
        if dry:
            applied.append((jid, page_path, len(edits), "dry"))
            continue
        tmp_p = page_full + ".tmp"
        open(tmp_p, "w").write(new_html)
        nerr = validate_page(tmp_p)
        if nerr != 0:
            os.remove(tmp_p)
            failed.append((jid, f"html-validate errors={nerr}"))
            continue
        os.replace(tmp_p, page_full)
        applied.append((jid, page_path, len(edits), "applied"))
    for a in applied:
        print("APPLIED", a)
    for f in failed:
        print("FAILED ", f)
    print(f"applied={len(applied)} failed={len(failed)}")


if __name__ == "__main__":
    main()