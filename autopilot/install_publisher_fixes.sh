#!/usr/bin/env bash
# One-time install of two publisher fixes. Run it yourself from the repo folder:
#   bash autopilot/install_publisher_fixes.sh
# 1. .github/workflows/autopilot.yml: each daily run reads your Telegram replies, so replying
#    "resume youtube" (or "resume x") to the AiLeap bot lifts a sign-out pause at the next run.
# 2. publisher/aileap-vnc.service: the sign-in screen sharing accepts viewers again (drops -localhost).
# It commits but does not push: run `git push` afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
cp autopilot/autopilot.yml .github/workflows/autopilot.yml
cp autopilot/publisher_patch/aileap-vnc.service publisher/aileap-vnc.service
git add .github/workflows/autopilot.yml publisher/aileap-vnc.service
git commit -m "Autopilot reads Telegram 'resume' replies; publisher VNC accepts its unix-socket viewers"
echo "Done. Now run: git push"
