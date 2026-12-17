#!/bin/zsh
# Starts (or reuses) the dedicated AiLeap Chrome profile with a local debugging port
# so pipeline/upload.py can drive YouTube Studio. Sign in once in this window.
PROFILE="$(cd "$(dirname "$0")/.." && pwd)/.chrome-aileap"
if curl -s http://127.0.0.1:9333/json/version >/dev/null; then echo "already running"; exit 0; fi
open -na "Google Chrome" --args --user-data-dir="$PROFILE" --remote-debugging-port=9333 \
  --remote-debugging-address=127.0.0.1 --no-first-run --no-default-browser-check \
  "https://studio.youtube.com/"
for i in {1..20}; do curl -s http://127.0.0.1:9333/json/version >/dev/null && { echo started; exit 0; }; sleep 1; done
echo "failed to start"; exit 1
