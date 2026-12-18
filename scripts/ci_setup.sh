#!/usr/bin/env bash
# GitHub runner setup: system tools, studio dependencies, whisper.cpp, Claude Code.
set -euo pipefail
sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg >/dev/null
( cd studio && [ -d node_modules ] || npm ci --no-audit --no-fund )
[ -x studio/whisper.cpp/main ] || [ -x studio/whisper.cpp/build/bin/whisper-cli ] || ( cd studio && node scripts/setup-whisper.mjs )
npm i -g @anthropic-ai/claude-code >/dev/null
curl -sSfL https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz | sudo tar xz -C /usr/local/bin gitleaks
# Headless runs ignore .claude/settings.json allow rules until the workspace is trusted.
python3 - <<'PY'
import json, os, pathlib
p = pathlib.Path.home() / ".claude.json"
d = json.loads(p.read_text()) if p.exists() else {}
proj = d.setdefault("projects", {}).setdefault(os.getcwd(), {})
proj["hasTrustDialogAccepted"] = True
p.write_text(json.dumps(d))
PY
git config user.name "aileap-bot"
git config user.email "aileap-bot@users.noreply.github.com"
