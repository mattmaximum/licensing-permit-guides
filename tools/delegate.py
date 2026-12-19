#!/usr/bin/env python3
"""delegate.py — ONE bounded task to the deep-work model via the oMLX endpoint.

usage: delegate.py --prompt-file F --out OUT [--model qwen38-27b] [--max-tokens 6000]
                   [--temperature 0.3] [--retries 3] [--system-file S] [--timeout 900]

Rules honored:
  - oMLX API key read from Hermes config at call time; NEVER written to disk/logs/output.
  - Thinking mode disabled (chat_template_kwargs enable_thinking=false).
  - Empty response or transport error = failure; retried up to --retries times.
  - Output path must be inside WORKDIR.
Exit 0 on success (prints JSON status), 1 on failure.
"""
import sys, os, re, json, time, urllib.request

W = "/home/hermes/overnight-licensing-site"
ENDPOINT = "http://192.168.88.222:8000/v1/chat/completions"


def get_key():
    cfg = open("/home/hermes/.hermes/config.yaml").read()
    m = re.search(r"studio-deep:.*?api_key: (\S+)", cfg, re.S)
    if not m:
        raise RuntimeError("oMLX api key not found in Hermes config")
    return m.group(1)


def main():
    a = sys.argv[1:]
    def opt(name, default=None):
        return a[a.index(name) + 1] if name in a else default
    prompt_file = opt("--prompt-file")
    out = opt("--out")
    model = opt("--model", "qwen38-27b")
    max_tokens = int(opt("--max-tokens", "6000"))
    temperature = float(opt("--temperature", "0.3"))
    retries = int(opt("--retries", "3"))
    timeout = int(opt("--timeout", "900"))
    system_file = opt("--system-file")
    if not prompt_file or not out:
        print(json.dumps({"ok": False, "reason": "missing --prompt-file or --out"}))
        sys.exit(1)
    prompt_file, out = os.path.abspath(prompt_file), os.path.abspath(out)
    if not prompt_file.startswith(W) or not out.startswith(W):
        print(json.dumps({"ok": False, "reason": "paths must be inside WORKDIR"}))
        sys.exit(1)
    prompt = open(prompt_file, encoding="utf-8").read()
    system = open(system_file, encoding="utf-8").read() if system_file else None
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    payload = json.dumps({"model": model, "messages": msgs, "max_tokens": max_tokens,
                          "temperature": temperature,
                          "chat_template_kwargs": {"enable_thinking": False}}).encode()
    key = get_key()
    last = "unknown"
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(ENDPOINT, data=payload,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                resp = json.loads(r.read().decode())
            msg = resp["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            if content:
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, "w", encoding="utf-8") as f:
                    f.write(content)
                print(json.dumps({"ok": True, "attempt": attempt, "model": model,
                                  "chars": len(content), "out": out}))
                sys.exit(0)
            last = "empty-content"
            rc = resp["choices"][0].get("message", {}).get("reasoning_content")
            if rc:
                last = f"empty-content(reasoning-burned-budget:{len(rc)}ch)"
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:150]}"
        time.sleep(2 * attempt)
    print(json.dumps({"ok": False, "model": model, "attempts": retries, "reason": last}))
    sys.exit(1)


if __name__ == "__main__":
    main()
