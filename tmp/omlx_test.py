#!/usr/bin/env python3
"""Smoke test local oMLX endpoint (deep-work model). Key from Hermes config, localhost only."""
import re, json, urllib.request

cfg = open('/home/hermes/.hermes/config.yaml').read()
key = re.search(r'studio-deep:.*?api_key: (\S+)', cfg, re.S).group(1)
print("key length:", len(key))

def post(path, payload, timeout=120):
    req = urllib.request.Request(
        f"http://192.168.88.222:8000/v1{path}",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

models = post("/models", {}) if False else None
# GET models
req = urllib.request.Request("http://192.168.88.222:8000/v1/models",
                             headers={"Authorization": f"Bearer {key}"})
with urllib.request.urlopen(req, timeout=10) as r:
    print("models:", r.read().decode()[:400])

resp = post("/chat/completions", {
    "model": "qwen38-27b",
    "messages": [{"role": "user", "content": "Reply with exactly: PONG"}],
    "max_tokens": 10})
print("chat:", resp["choices"][0]["message"]["content"][:100])
