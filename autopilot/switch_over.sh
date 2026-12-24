#!/usr/bin/env bash
# One-time switch from the AI Manager to the autopilot. Run it yourself from the repo folder:
#   bash autopilot/switch_over.sh
# It (1) installs .github/workflows/autopilot.yml, (2) removes the timetable from the three AI
# workflows (production, scouts, weekly) so they only run if started by hand, (3) commits.
# It does not push: run `git push` afterwards (GitHub only sees the change once pushed).
set -euo pipefail
cd "$(dirname "$0")/.."
cp autopilot/autopilot.yml .github/workflows/autopilot.yml
python3 - <<'PY'
import re, pathlib
for name in ("production", "scouts", "weekly"):
    p = pathlib.Path(f".github/workflows/{name}.yml")
    text = p.read_text()
    new = re.sub(r"^  schedule:\n(?:    - cron: .*\n)+", "", text, flags=re.M)
    if new != text:
        p.write_text(new)
        print(f"{name}.yml: timetable removed (still startable by hand)")
    else:
        print(f"{name}.yml: no timetable found, left as is")
PY
git add .github/workflows/autopilot.yml .github/workflows/production.yml .github/workflows/scouts.yml .github/workflows/weekly.yml
git commit -m "Switch daily production to the autopilot (no AI agent); AI workflows by hand only"
echo "Done. Now run: git push"
