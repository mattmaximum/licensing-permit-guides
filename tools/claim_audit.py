#!/usr/bin/env python3
"""claim_audit.py — claim-support audit harness (run 3, cycles 102+).

check_all proves a citation EXISTS; this proves the citation SUPPORTS the claim.

Subcommands:
  extract <site_dir>            parse pages -> claims (sentences/list items carrying an
                                external citation); write verify/claims/<site>.json skeleton
  brief <site_dir>              build one sidekick audit prompt per page (claims + verbatim
                                source excerpts); write jobs/prompts/audit-<site>-<page>.txt
  confirm <site_dir>            parse sidekick verdicts (jobs/audit/<site>-<page>.out),
                                deterministically verify each quote is an exact substring of
                                the saved source (whitespace-normalized), downgrade to
                                UNSUPPORTED on mismatch; write verify/claims/<site>.json
                                with claims_total / claims_supported / claims_supported_pct.

Verdict vocabulary: SUPPORTED | PARTIAL | UNSUPPORTED | MISSING-CONDITION
Sidekick output contract (one line per claim):
  CLAIM <claim_id> VERDICT=<V> QUOTE=<verbatim quote from the source text>
"""
import glob, html as htmllib, json, os, re, sys, time

W = "/home/hermes/overnight-licensing-site"
BLOCK_RE = re.compile(r"<(p|li)\b[^>]*>([\s\S]*?)</\1>", re.I)
TAG_RE = re.compile(r"<[^>]+>")
HREF_RE = re.compile(r'href="(https?://[^"]+)"')


def site_name(site_dir):
    return os.path.basename(os.path.normpath(site_dir))


def sources_index():
    """-> {norm_url: saved_file_path} from research/sources/*.url (+ site-local override)."""
    idx = {}
    for sdir in (os.path.join(W, "research", "sources"),):
        for uf in sorted(glob.glob(os.path.join(sdir, "*.url"))):
            u = open(uf).read().strip()
            if not u:
                continue
            stem = uf[:-4]
            saved = None
            for ext in (".html", ".pdf", ".txt", ".htm"):
                if os.path.exists(stem + ext):
                    saved = stem + ext
                    break
            idx[u] = saved
    return idx


def norm_url(u):
    p = re.match(r"(https?)://([^/]+)([^?#]*)", u)
    if not p:
        return u
    return f"{p.group(1)}://{p.group(2)}{p.group(3).rstrip('/')}"


def resolve(href, idx):
    n = norm_url(href)
    if n in idx:
        return idx[n]
    for saved_url, saved in idx.items():
        if norm_url(saved_url) == n:
            return saved
    return None


def html_to_text(raw):
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", raw, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = htmllib.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def pdf_to_text(path):
    try:
        from pypdf import PdfReader
        return re.sub(r"\s+", " ", " ".join((p.extract_text() or "") for p in PdfReader(path).pages)).strip()
    except Exception as e:
        return f"[PDF text extraction unavailable: {type(e).__name__}]"


def source_text(path):
    if not path:
        return None
    if path.endswith(".pdf"):
        return pdf_to_text(path)
    return html_to_text(open(path, encoding="utf-8", errors="ignore").read())


def extract_claims(site_dir):
    pages = sorted(p for p in glob.glob(os.path.join(site_dir, "*.html"))
                   if not os.path.basename(p).startswith("_"))
    claims = []
    for p in pages:
        name = os.path.basename(p)
        raw = open(p, encoding="utf-8", errors="replace").read()
        i = 0
        for m in BLOCK_RE.finditer(raw):
            inner = m.group(2)
            hrefs = HREF_RE.findall(inner)
            ext = [h for h in hrefs if h.startswith("http")]
            if not ext:
                continue
            text = htmllib.unescape(TAG_RE.sub(" ", inner))
            text = re.sub(r"\s+", " ", text).strip()
            i += 1
            claims.append({"claim_id": f"{site_name(site_dir)}-{name[:-5].replace('_', '-')}-{i:02d}",
                           "page": name, "text": text, "hrefs": ext})
    return claims


def cmd_extract(site_dir):
    claims = extract_claims(site_dir)
    out = {"site": site_name(site_dir), "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "claims_total": len(claims), "claims": claims}
    os.makedirs(os.path.join(W, "verify", "claims"), exist_ok=True)
    path = os.path.join(W, "verify", "claims", site_name(site_dir) + ".json")
    # merge: carry over verdicts for claims whose (page, normalized text) is unchanged,
    # so re-extracting after a fix does not wipe audits of untouched pages.
    if os.path.exists(path):
        try:
            old = json.load(open(path))
            oldmap = {(c.get("page"), re.sub(r"\s+", " ", c.get("text", "")).strip()): c
                      for c in old.get("claims", [])}
            carried = 0
            for c in claims:
                k = (c["page"], re.sub(r"\s+", " ", c["text"]).strip())
                if k in oldmap:
                    prev = oldmap[k]
                    for f in ("verdict", "quote", "quote_verbatim", "note", "audited_at"):
                        if f in prev:
                            c[f] = prev[f]
                    carried += 1
            print(f"carried {carried} prior verdicts")
        except Exception:
            pass
    json.dump(out, open(path, "w"), indent=1)
    print(f"{len(claims)} claims across {len(set(c['page'] for c in claims))} pages -> {path}")


def cmd_brief(site_dir):
    site = site_name(site_dir)
    idx = sources_index()
    claims = extract_claims(site_dir)
    by_page = {}
    for c in claims:
        by_page.setdefault(c["page"], []).append(c)
    src_cache = {}
    os.makedirs(os.path.join(W, "jobs", "prompts"), exist_ok=True)
    for page, pcs in sorted(by_page.items()):
        lines = [f"You are auditing claim support on one web page of the '{site}' guide site.",
                 "",
                 "For EVERY claim below, decide whether the cited source actually SUPPORTS it.",
                 "Verdicts: SUPPORTED (source states it), PARTIAL (source supports part of it,",
                 "e.g. missing a condition/qualifier), UNSUPPORTED (source does not say it),",
                 "MISSING-CONDITION (claim states a rule but omits a condition the source attaches).",
                 "",
                 "Output contract — exactly one line per claim, nothing else:",
                 "CLAIM <claim_id> VERDICT=<SUPPORTED|PARTIAL|UNSUPPORTED|MISSING-CONDITION> QUOTE=<verbatim quote>",
                 "The QUOTE must be copied VERBATIM from the source text provided below",
                 "(exact substring; whitespace-normalized). No quotes around it. No extra lines.",
                 "If the source text is unavailable for a claim, verdict is UNSUPPORTED and QUOTE=NONE.",
                 ""]
        for c in pcs:
            lines.append(f"--- CLAIM {c['claim_id']} (page {c['page']}) ---")
            lines.append(c["text"])
            lines.append(f"cited: {', '.join(c['hrefs'])}")
            lines.append("")
        # source excerpts (deduped per href)
        seen = set()
        for c in pcs:
            for h in c["hrefs"]:
                if h in seen:
                    continue
                seen.add(h)
                saved = resolve(h, idx)
                lines.append(f"=== SOURCE for {h} ===")
                if saved is None:
                    lines.append("[no saved copy of this source]")
                else:
                    t = src_cache.get(saved)
                    if t is None:
                        t = source_text(os.path.join(W, "research", "sources", saved)) or ""
                        src_cache[saved] = t
                    lines.append(t if len(t) <= 15000 else t[:15000] + " [...truncated...]")
                lines.append("=== END SOURCE ===")
                lines.append("")
        prompt_path = os.path.join(W, "jobs", "prompts", f"audit-{site}-{page[:-5].replace('_', '-')}.txt")
        open(prompt_path, "w").write("\n".join(lines))
        print(f"brief: {prompt_path} ({len(pcs)} claims)")


def cmd_confirm(site_dir):
    site = site_name(site_dir)
    idx = sources_index()
    claims = extract_claims(site_dir)
    claim_by_id = {c["claim_id"]: c for c in claims}
    src_cache = {}

    def stext(path):
        if path not in src_cache:
            src_cache[path] = (source_text(os.path.join(W, "research", "sources", path))
                               if path else None)
        return src_cache[path]

    results = []
    pages = sorted(set(c["page"] for c in claims))
    for page in pages:
        stem = page[:-5].replace("_", "-")
        out_path = os.path.join(W, "jobs", "audit", f"audit-{site}-{stem}.out")
        verdicts = {}
        if os.path.exists(out_path):
            for line in open(out_path, encoding="utf-8", errors="replace"):
                m = re.match(r"\s*CLAIM\s+(\S+)\s+VERDICT=(\S+)\s+QUOTE=(.*)$", line)
                if m:
                    verdicts[m.group(1)] = {"verdict": m.group(2).upper(), "quote": m.group(3).strip()}
        for c in [c for c in claims if c["page"] == page]:
            v = verdicts.get(c["claim_id"])
            rec = {"claim_id": c["claim_id"], "page": c["page"], "text": c["text"],
                   "hrefs": c["hrefs"]}
            if v is None:
                rec.update(verdict="NO-VERDICT", note="sidekick output missing for this claim")
            else:
                verdict, quote = v["verdict"], v["quote"]
                # deterministic quote check
                if quote in ("", "NONE", "none"):
                    ok = False
                    note = "no quote provided"
                else:
                    texts = [stext(resolve(h, idx)) for h in c["hrefs"]]
                    texts = [re.sub(r"\s+", " ", t) for t in texts if t]
                    ok = any(re.sub(r"\s+", " ", quote) in t for t in texts)
                    note = "" if ok else "quote not found verbatim in saved source"
                if not ok and verdict in ("SUPPORTED", "PARTIAL", "MISSING-CONDITION"):
                    verdict = "UNSUPPORTED"
                rec.update(verdict=verdict, quote=quote, quote_verbatim=ok, note=note)
            results.append(rec)
    total = len(results)
    supported = sum(1 for r in results if r["verdict"] == "SUPPORTED")
    out = {"site": site, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "claims_total": total,
           "claims_supported": supported,
           "claims_supported_pct": round(100.0 * supported / total, 1) if total else None,
           "verdict_counts": {v: sum(1 for r in results if r["verdict"] == v)
                              for v in ("SUPPORTED", "PARTIAL", "UNSUPPORTED", "MISSING-CONDITION", "NO-VERDICT")},
           "claims": results}
    os.makedirs(os.path.join(W, "verify", "claims"), exist_ok=True)
    path = os.path.join(W, "verify", "claims", site + ".json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"{site}: {supported}/{total} supported ({out['claims_supported_pct']}%) -> {path}")
    print("verdicts:", out["verdict_counts"])


def main():
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    cmd = sys.argv[1]
    site_dir = os.path.abspath(sys.argv[2])
    {"extract": cmd_extract, "brief": cmd_brief, "confirm": cmd_confirm}[cmd](site_dir)


if __name__ == "__main__":
    main()