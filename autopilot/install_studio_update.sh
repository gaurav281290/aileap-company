#!/usr/bin/env bash
# One-time install of the studio update: the "Like / Share / Subscribe" end card and the animated
# scenes (motion graphics). Run it yourself from the repo folder:
#   bash autopilot/install_studio_update.sh
# It copies the design files from autopilot/studio_patch/ into studio/ and commits.
# It does not push: run `git push` afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
cp autopilot/studio_patch/Video.tsx autopilot/studio_patch/Root.tsx autopilot/studio_patch/Visuals.tsx studio/src/
cp autopilot/studio_patch/make_videos.mjs studio/scripts/make_videos.mjs
git add studio/src/Video.tsx studio/src/Root.tsx studio/src/Visuals.tsx studio/scripts/make_videos.mjs
git commit -m "Studio: end card (Like / Share / Subscribe) and animated motion-graphic scenes"
echo "Done. Now run: git push"
