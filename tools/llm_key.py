#!/usr/bin/env python3
"""llm_key.py — read oMLX endpoint credentials from ~/.hermes/config.yaml at call time.

NEVER prints the key. Callers use:
    from llm_key import get_endpoint   # -> (base_url, api_key)
"""
import os, yaml

CONFIG = os.path.expanduser("~/.hermes/config.yaml")


def get_endpoint():
    cfg = yaml.safe_load(open(CONFIG))
    m = cfg["model"]
    base = m["base_url"]
    # Sidekick key: studio-deep alias (qwen38-27b on oMLX). Top-level model.api_key
    # is the orchestrator's own provider key and is rejected (401) for sidekick calls.
    alias = (m.get("aliases") or {}).get("studio-deep") or {}
    key = alias.get("api_key")
    if not key:
        ak = m.get("api_key")
        key = ak if isinstance(ak, str) else None
    if not base or not key:
        raise RuntimeError("oMLX base_url/api_key missing from config.yaml")
    return base.rstrip("/"), key


if __name__ == "__main__":
    base, key = get_endpoint()
    print(f"base_url={base} key_length={len(key)} (value never printed)")