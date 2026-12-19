#!/usr/bin/env python3
"""Stage 4 checks: HTML validation, link check, source check, unverified extraction. Outputs under verify/."""
import sys, os, re, json, subprocess, html as htmllib, urllib.request
sys.path.insert(0, "/home/hermes/overnight-licensing-site")
from helpers import W, log, SOURCES, now

SITE = os.path.join(W, "site")
VERIFY = os.path.join(W, "verify")
os.makedirs(VERIFY, exist_ok=True)
PAGES = ["index.html", "verify-license.html", "permits.html", "process.html", "red-flags.html", "sources-faq.html"]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

def page_urls(path):
    txt = open(path, encoding="utf-8").read()
    hrefs = re.findall(r'(?:href|src)="([^"]+)"', txt)
    return txt, hrefs

# ---------- 1. HTML validation ----------
val_results = {}
env = dict(os.environ)
for p in PAGES:
    f = os.path.join(SITE, p)
    if not os.path.exists(f):
        val_results[p] = {"errors": ["MISSING FILE"], "warnings": []}
        continue
    r = subprocess.run(["npx", "--yes", "html-validate", "--formatter", "json", p],
                       cwd=SITE, capture_output=True, text=True, timeout=120, env=env)
    try:
        data = json.loads(r.stdout)
        errs = [f"{m.get('line')}:{m.get('column')} {m.get('message')} [{m.get('ruleId')}]"
                for d in data for m in d.get("messages", []) if m.get("severity", 2) >= 2]
        warns = [f"{m.get('line')}:{m.get('column')} {m.get('message')} [{m.get('ruleId')}]"
                 for d in data for m in d.get("messages", []) if m.get("severity") == 1]
        val_results[p] = {"errors": errs, "warnings": warns}
    except Exception as e:
        val_results[p] = {"errors": [f"validator-output-unparseable: {e}; stdout={r.stdout[:200]}; stderr={r.stderr[:200]}"], "warnings": []}
json.dump(val_results, open(os.path.join(VERIFY, "html-validation.json"), "w"), indent=1)
n_err = sum(len(v["errors"]) for v in val_results.values())
log("stage4", "html validation", "ok" if n_err == 0 else "error", f"{n_err} errors across {len(PAGES)} pages")
print(f"VALIDATION: {n_err} errors")
for p, v in val_results.items():
    for e in v["errors"][:5]:
        print(f"  {p}: {e}")

# ---------- 2. Link check ----------
link_results = []
for p in PAGES:
    f = os.path.join(SITE, p)
    if not os.path.exists(f):
        continue
    _, hrefs = page_urls(f)
    for h in hrefs:
        if h.startswith(("http://", "https://")):
            kind = "external"
        elif h.startswith("#") or h.startswith("mailto:"):
            continue
        else:
            kind = "internal"
        entry = {"page": p, "href": h, "kind": kind}
        if kind == "internal":
            target = os.path.normpath(os.path.join(SITE, h.split("#")[0].split("?")[0]))
            entry["ok"] = os.path.exists(target)
        else:
            ok = False
            for attempt in range(3):
                try:
                    req = urllib.request.Request(h, headers=UA, method="HEAD")
                    with urllib.request.urlopen(req, timeout=25) as r:
                        entry["status"] = r.status
                        ok = r.status < 400
                        break
                except urllib.error.HTTPError as e:
                    # some servers reject HEAD; retry with GET
                    if attempt == 1:
                        try:
                            req = urllib.request.Request(h, headers=UA)
                            with urllib.request.urlopen(req, timeout=25) as r:
                                r.read(2000)
                                entry["status"] = r.status
                                ok = r.status < 400
                                break
                        except urllib.error.HTTPError as e2:
                            entry["status"] = e2.code
                        except Exception as e2:
                            entry["status"] = str(e2)[:80]
                    else:
                        entry["status"] = f"HTTPError {e.code}"
                except Exception as e:
                    entry["status"] = f"{type(e).__name__}: {str(e)[:80]}"
            entry["ok"] = ok
        link_results.append(entry)
json.dump(link_results, open(os.path.join(VERIFY, "link-check.json"), "w"), indent=1)
bad = [l for l in link_results if not l["ok"]]
log("stage4", "link check", "ok" if not bad else "error", f"{len(link_results)} links, {len(bad)} broken")
print(f"LINKS: {len(link_results)} checked, {len(bad)} broken")
for l in bad:
    print(f"  {l['page']}: {l['href']} -> {l.get('status')}")

# ---------- 3. Source check ----------
OFFICIAL = re.compile(r'https?://[^"\'\s>]+')
src_results = []
saved_urls = {}
for fn in os.listdir(SOURCES):
    if fn.endswith(".url"):
        u = open(os.path.join(SOURCES, fn)).read().strip()
        saved_urls[u] = fn
for p in PAGES:
    f = os.path.join(SITE, p)
    if not os.path.exists(f):
        continue
    txt, _ = page_urls(f)
    for u in sorted(set(OFFICIAL.findall(txt))):
        if not any(d in u for d in ("tsbpe.texas.gov", "tdlr.texas.gov", "austintexas.gov")):
            continue  # internal links handled above
        resolves = False
        status = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(u, headers=UA)
                with urllib.request.urlopen(req, timeout=25) as r:
                    r.read(1000)
                    resolves = r.status < 400
                    status = r.status
                    break
            except urllib.error.HTTPError as e:
                status = e.code
            except Exception as e:
                status = f"{type(e).__name__}"
        has_copy = any(saved.startswith(u) or u.startswith(saved) for saved in saved_urls) or u in saved_urls
        # looser match: any saved .url whose URL shares host+path prefix
        if not has_copy:
            for saved_u in saved_urls:
                if saved_u.split("?")[0].rstrip("/") == u.split("?")[0].rstrip("/"):
                    has_copy = True
                    break
        src_results.append({"page": p, "url": u, "resolves": resolves, "status": status, "saved_copy": has_copy})
json.dump(src_results, open(os.path.join(VERIFY, "source-check.json"), "w"), indent=1)
bad_src = [s for s in src_results if not (s["resolves"] and s["saved_copy"])]
log("stage4", "source check", "ok" if not bad_src else "error", f"{len(src_results)} cited official URLs, {len(bad_src)} problems")
print(f"SOURCES: {len(src_results)} cited, {len(bad_src)} problems")
for s in bad_src:
    print(f"  {s['page']}: {s['url']} resolves={s['resolves']} status={s['status']} saved={s['saved_copy']}")

# ---------- 4. Unverified extraction -> site/unverified.json ----------
unverified = []
for p in PAGES:
    f = os.path.join(SITE, p)
    if not os.path.exists(f):
        continue
    txt = open(f, encoding="utf-8").read()
    for m in re.finditer(r'<[^>]*data-unverified="true"[^>]*>(.*?)</', txt, re.S):
        claim = htmllib.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if claim:
            unverified.append({"page": p, "claim": claim[:300]})
json.dump(unverified, open(os.path.join(SITE, "unverified.json"), "w"), indent=1)
log("stage4", "unverified extraction", "ok", f"{len(unverified)} claims")
print(f"UNVERIFIED: {len(unverified)} claims -> site/unverified.json")
print("DONE")
