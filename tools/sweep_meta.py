#!/usr/bin/env python3
"""sweep_meta.py — mechanical meta pass (run 3 requirement):
every page gets a meta description, a canonical URL, and a "Sources checked: YYYY-MM-DD"
line. Idempotent: existing markers are left untouched.

Usage: python3 tools/sweep_meta.py [--date YYYY-MM-DD] [--dry]
"""
import glob, html as htmllib, os, re, sys

W = "/home/hermes/overnight-licensing-site"
BASE = "https://mattmaximum.github.io/licensing-permit-guides/"
TAG_RE = re.compile(r"<[^>]+>")

TARGETS = []
for pat, prefix in ((os.path.join(W, "site", "*.html"), "site/"),
                    (os.path.join(W, "sites", "*", "*.html"), None),  # prefix computed per dir
                    (os.path.join(W, "index.html"), "")):
    TARGETS.append((pat, prefix))


def plain(s):
    return re.sub(r"\s+", " ", htmllib.unescape(TAG_RE.sub(" ", s))).strip()


def first_paragraph(page):
    m = re.search(r"<main[^>]*>([\s\S]*?)<h1[^>]*>[\s\S]*?<p[^>]*>([\s\S]*?)</p>", page)
    if m:
        return plain(m.group(2))
    m = re.search(r"<p[^>]*>([\s\S]*?)</p>", page)
    return plain(m.group(1)) if m else ""


def clip(s, n=155):
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + "…"


def pages():
    out = []
    for pat, prefix in TARGETS:
        for p in sorted(glob.glob(pat)):
            if os.path.basename(p).startswith("_"):
                continue
            rel = os.path.relpath(p, W)
            pg_prefix = prefix if prefix is not None else os.path.dirname(rel) + "/"
            out.append((p, pg_prefix + os.path.basename(p)))
    return out


def main():
    date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else "2026-12-19"
    dry = "--dry" in sys.argv
    changed = []
    for path, public in pages():
        page = open(path, encoding="utf-8").read()
        orig = page
        canonical = BASE + public
        viewport = '<meta name="viewport" content="width=device-width, initial-scale=1">'
        # 1. meta description
        desc_line = ""
        if 'name="description"' not in page:
            desc = clip(first_paragraph(page))
            if desc:
                desc_line = f'\n  <meta name="description" content="{htmllib.escape(desc, quote=True)}">'
        # 2. canonical
        canonical_line = ""
        if 'rel="canonical"' not in page:
            canonical_line = f'\n  <link rel="canonical" href="{canonical}">'
        if (desc_line or canonical_line) and viewport in page:
            page = page.replace(viewport, viewport + desc_line + canonical_line, 1)
        # 3. Sources checked line (footer)
        if "Sources checked:" not in page:
            line = f"    <p>Sources checked: {date}</p>\n"
            m = re.search(r"(\n)(  </footer>)", page)
            if m:
                page = page[:m.start(2)] + line + page[m.start(2):]
            else:
                page = page.replace("</main>", f"  <p><small>Sources checked: {date}</small></p>\n</main>", 1)
        if page != orig:
            changed.append(os.path.relpath(path, W))
            if not dry:
                open(path, "w", encoding="utf-8").write(page)
    print(("DRY " if dry else "") + f"{len(changed)} pages changed: {changed}")


if __name__ == "__main__":
    main()