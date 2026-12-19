#!/usr/bin/env bash
# Local oMLX endpoint smoke test (key read from Hermes config, localhost only)
set -euo pipefail
KEY=*** -c "import re;print(re.search(r'studio-deep:.*?api_key: (\S+)', open('/home/hermes/.hermes/config.yaml').read(), re.S).group(1))")
echo "key length: ${#KEY}"
curl -s -m 10 -H "Authorization: Bearer $KEY" http://192.168.88.222:8000/v1/models
echo
echo "--- chat test ---"
curl -s -m 120 -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"qwen38-27b","messages":[{"role":"user","content":"Reply with exactly: PONG"}],"max_tokens":10}' \
  http://192.168.88.222:8000/v1/chat/completions
