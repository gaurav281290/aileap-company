#!/usr/bin/env bash
# Install the current autopilot workflow (autopilot/autopilot.yml) into .github/workflows/.
# Run it yourself from the repo folder after the autopilot's schedule or steps change:
#   bash autopilot/install_workflow_update.sh
# It commits but does not push: run `git push` afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
cp autopilot/autopilot.yml .github/workflows/autopilot.yml
git add .github/workflows/autopilot.yml
git commit -m "Autopilot workflow: one Short every 2 hours"
echo "Done. Now run: git push"
