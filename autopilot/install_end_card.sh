#!/usr/bin/env bash
# One-time install of the "Like / Share / Subscribe" end card. Run it yourself from the repo folder:
#   bash autopilot/install_end_card.sh
# It copies the two studio design files from autopilot/studio_patch/ into studio/src/ and commits.
# It does not push: run `git push` afterwards. Every video then gets a 3-second end card after
# its last line (the small "Follow @AiLeapPro" label it replaces is removed).
set -euo pipefail
cd "$(dirname "$0")/.."
cp autopilot/studio_patch/Video.tsx studio/src/Video.tsx
cp autopilot/studio_patch/Root.tsx studio/src/Root.tsx
git add studio/src/Video.tsx studio/src/Root.tsx
git commit -m "Studio: 3-second Like / Share / Subscribe end card on every video"
echo "Done. Now run: git push"
