#!/usr/bin/env python3
"""Generate + drop page-draft jobs for a new site, built ONLY from verified facts.

Usage: python3 tools/gen_draft_briefs.py <site> [--max-tokens N]
Reads verify/facts/<site>.json (verified facts with verbatim quotes), builds one
brief per page (index, verify-license, permits, process, red-flags, sources-faq),
drops each as a draft job (thinking off).
"""
import json
import os
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = {
    "index": ("The home page: what this site covers, key facts at a glance (each a cited <li>), and a callout disclaimer.", "licenses"),
    "verify-license": ("How to verify that a contractor holds the required license/registration, including the official lookup tool(s) and what to do when a license is expired or missing.", "licenses"),
    "permits": ("Which jobs need a permit, who issues them (local vs state), and examples with citations.", "permits"),
    "process": ("Step-by-step process for a homeowner: hiring, permitting, inspections — only steps the sources support.", "process"),
    "red-flags": ("Warning signs when hiring, and how/where to file a complaint, per the sources.", "red-flags"),
    "sources-faq": ("List of every official source used on the site (name + URL + what it covers) and 3-5 FAQs answerable from the facts.", "checklist"),
}

TEMPLATE = """You are drafting one page of a public educational website about licensing and permits. The site name is "{site_title}". Every factual sentence on the page must be backed by one of the VERIFIED FACTS below, which were extracted verbatim from saved official government sources. You may not add any fact that is not in the list.

PAGE TO DRAFT: {page_name}.html — {page_brief}

VERIFIED FACTS (topic: the page's focus is marked; facts from all topics are usable where relevant):
{facts_block}

HTML TEMPLATE RULES (match the existing sites exactly):
- Full HTML document: <!DOCTYPE html>, <html lang="en">.
- <head>: <meta charset="utf-8">, <meta name="viewport" content="width=device-width, initial-scale=1">, <meta name="description" content="..."> (one sentence, plain language), <link rel="canonical" href="https://mattmaximum.github.io/licensing-permit-guides/{site_dir}/{page_name}.html">, <title>...</title>, <link rel="stylesheet" href="assets/style.css">.
- <header class="site-header"> with <h1><a href="index.html">{site_title}</a></h1> and <nav aria-label="Main navigation"><ul class="site-nav"> with exactly these links in order: index.html (Home), verify-license.html (Verify a license), permits.html (Permits), process.html (The process), red-flags.html (Red flags & complaints), sources-faq.html (Sources & FAQ).
- <main> with the page content. Use <h1> once, <h2>/<h3> for sections, <ul>/<li> for lists, <dl> where definitions fit.
- Every factual sentence or list item ends with a citation link: <a href="SOURCE_URL">short label</a> where SOURCE_URL is the source_url of the fact it states. Do not invent URLs.
- The index page must include a <div class="callout"><p><strong>Disclaimer:</strong> This site is for informational purposes only and is not legal advice. Always confirm details with the official sources linked on each page before making decisions.</p></div>
- <footer class="site-footer"> with exactly: <p>Informational only — not legal advice. Confirm details with the official source linked on each page.</p> <p>Last updated: December 2026</p> <p>Sources checked: 2026-12-19</p>
- BANNED: prices, fees, or cost estimates for services. Legal thresholds stated by the sources (dollar limits, hour requirements, deadlines that are conditions) ARE allowed.
- Do not name any business or contractor. Do not give legal advice.
- Plain language: short sentences, no jargon without explanation.

OUTPUT: ONLY the full HTML document for {page_name}.html. No commentary, no markdown fences.

ACCEPTANCE CHECKS (verified deterministically):
- Valid HTML5; every factual sentence maps to a fact above with its source_url cited.
- href set: only relative site links (the 6 nav pages) + source URLs from the facts. No other external URLs.
- No dollar amounts for services; thresholds only where a fact states them.
"""

SITE_TITLES = {
    "electrical-pa": "Pennsylvania Electrical Licensing & Permit Guide",
    "contractor-tx": "Texas General Contractor Guide",
    "plumbing-nc": "North Carolina Plumbing Licensing & Permit Guide",
}


def main():
    site = sys.argv[1]
    max_tokens = "8000"
    if "--max-tokens" in sys.argv:
        max_tokens = sys.argv[sys.argv.index("--max-tokens") + 1]
    facts = json.load(open(os.path.join(W, "verify", "facts", f"{site}.json")))
    if not facts:
        print("NO VERIFIED FACTS YET for", site)
        sys.exit(1)
    facts_block = "\n".join(
        "- [{topic}] {fact} (source: {source} — {url})".format(
            topic=f.get("topic", "?"), fact=f.get("fact", "?"),
            source=f.get("source", "?"), url=f.get("source_url", ""))
        for f in facts)
    title = SITE_TITLES[site]
    for page, (brief, _topic) in PAGES.items():
        jid = f"draft-{site}-{page}"
        prompt = TEMPLATE.format(site_title=title, site_dir=f"sites/{site}", page_name=page,
                                 page_brief=brief, facts_block=facts_block)
        pf = os.path.join(W, "jobs", "prompts", f"{jid}.txt")
        open(pf, "w").write(prompt)
        r = subprocess.run(["python3", os.path.join(W, "tools", "delegate_pool.py"), "drop",
                            "--id", jid, "--type", "draft", "--prompt-file", pf,
                            "--out", f"jobs/drafts/{jid}.out", "--max-tokens", max_tokens],
                           capture_output=True, text=True, cwd=W)
        print(jid, "|", len(prompt), "chars |", (r.stdout or r.stderr).strip()[:40])


if __name__ == "__main__":
    main()