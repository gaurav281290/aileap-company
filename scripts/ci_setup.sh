#!/usr/bin/env bash
# GitHub runner setup: system tools, studio dependencies, whisper.cpp, Claude Code.
set -euo pipefail
sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg >/dev/null
( cd studio && [ -d node_modules ] || npm ci --no-audit --no-fund )
[ -x studio/whisper.cpp/main ] || [ -x studio/whisper.cpp/build/bin/whisper-cli ] || ( cd studio && node scripts/setup-whisper.mjs )
npm i -g @anthropic-ai/claude-code >/dev/null
git config user.name "aileap-bot"
git config user.email "aileap-bot@users.noreply.github.com"
