#!/usr/bin/env python3
"""Shared helpers for the overnight licensing-site assignment. All paths inside WORKDIR."""
import json, os, re, datetime, urllib.request, urllib.parse

W = "/home/hermes/overnight-licensing-site"
STATE = os.path.join(W, "state.json")
LOG = os.path.join(W, "run.log.jsonl")
SOURCES = os.path.join(W, "research", "sources")
T0 = "2026-12-19T03:00:55Z"  # first action, wall-clock cap 9h -> deadline 12:00:55Z, stop-start 11:15:55Z

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def log(stage, action, result="ok", note=""):
    with open(LOG, "a") as f:
        f.write(json.dumps({"ts": now(), "stage": stage, "action": action,
                            "result": result, "note": str(note)[:200]}) + "\n")

def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"current_stage": "setup", "t0": T0, "stage_starts": {}, "stage_ends": {},
            "decisions": [], "retries": {}, "open_problems": [], "assumptions": [],
            "serve_url": None}

def save_state(s):
    s["updated"] = now()
    json.dump(s, open(STATE, "w"), indent=1)

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:80] or "item"

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

def searxng(q, limit=15):
    url = "http://127.0.0.1:8888/search?" + urllib.parse.urlencode({"q": q, "format": "json"})
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode())
    return data.get("results", [])[:limit]

def fetch(url, save_as=None, timeout=30):
    """Fetch URL, save body + .url file under research/sources/. Returns (status, note, basepath)."""
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            status = r.status
            ctype = r.headers.get("Content-Type", "")
        if b"captcha" in body[:4000].lower() or b"are you a robot" in body[:4000].lower():
            note = "fetched-but-captcha-marker"
        elif b"log in" in body[:2000].lower() and b"password" in body[:4000].lower():
            note = "fetched-login-wall-marker"
        else:
            note = f"fetched ({ctype.split(';')[0]})"
        if save_as is None:
            path_part = urllib.parse.urlsplit(url).path.rstrip("/")
            save_as = slugify(path_part.split("/")[-1] or urllib.parse.urlsplit(url).netloc)
        base = os.path.join(SOURCES, save_as)
        i = 2
        while os.path.exists(base + ".html"):
            base = os.path.join(SOURCES, f"{save_as}-{i}")
            i += 1
        with open(base + ".html", "wb") as f:
            f.write(body)
        with open(base + ".url", "w") as f:
            f.write(url + "\n")
        return status, note, base
    except urllib.error.HTTPError as e:
        return e.code, f"HTTPError {e.code}", None
    except Exception as e:
        return 0, f"{type(e).__name__}: {e}", None

def html_to_text(html):
    html = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', html)
    html = re.sub(r'(?s)<[^>]+>', ' ', html)
    html = re.sub(r'&nbsp;', ' ', html)
    html = re.sub(r'&amp;', '&', html)
    html = re.sub(r'\s+', ' ', html)
    return html.strip()

_key_cache = None
def _key():
    global _key_cache
    if _key_cache is None:
        cfg = open('/home/hermes/.hermes/config.yaml').read()
        _key_cache = re.search(r'studio-deep:.*?api_key: (\S+)', cfg, re.S).group(1)
    return _key_cache

def delegate(task, system=None, max_tokens=4000, timeout=1200, temperature=0.3):
    """One bounded task to the deep-work model qwen38-27b (local oMLX). Returns content string."""
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": task}]
    req = urllib.request.Request("http://192.168.88.222:8000/v1/chat/completions",
        data=json.dumps({"model": "qwen38-27b", "messages": msgs,
                         "max_tokens": max_tokens, "temperature": temperature,
                         "chat_template_kwargs": {"enable_thinking": False}}).encode(),
        headers={"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.loads(r.read().decode())
    msg = resp["choices"][0]["message"]
    return msg.get("content") or ""
