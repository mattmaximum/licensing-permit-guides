#!/usr/bin/env python3
"""Convert a saved source (HTML or PDF) to readable plain text for delegation briefs.

Usage: python3 tools/source_text.py <source-file> [max_chars]
Prints cleaned text. HTML: strips scripts/styles/tags, collapses whitespace.
PDF: pypdf text extraction.
"""
import re
import sys


def html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?is)<!--.*?-->", " ", raw)
    # block-level tags -> newlines so lists/paragraphs stay separable
    raw = re.sub(r"(?i)</(p|div|li|tr|h[1-6]|section|article|td|th|ul|ol|table|header|footer|nav|br)\s*>", "\n", raw)
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    import html as h
    raw = h.unescape(raw)
    lines = [re.sub(r"[ \t\u00a0]+", " ", l).strip() for l in raw.split("\n")]
    out, blank = [], 0
    for l in lines:
        if not l:
            blank += 1
            if blank > 1:
                continue
        else:
            blank = 0
        out.append(l)
    return "\n".join(out)


def pdf_to_text(path: str) -> str:
    from pypdf import PdfReader
    r = PdfReader(path)
    return "\n\n".join((p.extract_text() or "") for p in r.pages)


def main():
    path = sys.argv[1]
    max_chars = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    if path.lower().endswith(".pdf"):
        txt = pdf_to_text(path)
    else:
        txt = html_to_text(open(path, encoding="utf-8", errors="replace").read())
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if len(txt) > max_chars:
        txt = txt[:max_chars] + "\n[...truncated]"
    print(txt)


if __name__ == "__main__":
    main()