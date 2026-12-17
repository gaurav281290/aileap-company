#!/usr/bin/env bash
# Create a long-lived Claude token, test it, and save it as the repo's GitHub secret,
# without copying anything by hand. Run it yourself on your Mac:
#   bash scripts/save_claude_token.sh
set -euo pipefail
REPO="gaurav281290/aileap-company"
TMP="$(mktemp -d)"; chmod 700 "$TMP"; trap 'rm -rf "$TMP"' EXIT

# Record the interactive session (the token wraps across lines on screen).
script -q "$TMP/out" claude setup-token

TOKEN="$(python3 - "$TMP/out" <<'PY'
import re, sys
raw = open(sys.argv[1], errors="ignore").read()
raw = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", raw)        # terminal colour codes
flat = re.sub(r"\s+", "", raw)
m = re.search(r"(sk-ant-oat01-[A-Za-z0-9_-]+?)(?=Storethistoken)", flat)
print(m.group(1) if m else "")
PY
)"
[ -n "$TOKEN" ] || { echo "Could not find the token in the output. Nothing was saved."; exit 1; }
echo "Found a token of ${#TOKEN} characters. Testing it..."
if ! CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" claude -p "reply with just: ok" </dev/null >"$TMP/test" 2>&1; then
  echo "The token did not work (nothing was saved):"; cat "$TMP/test"; exit 1
fi
printf '%s' "$TOKEN" | gh secret set CLAUDE_CODE_OAUTH_TOKEN -R "$REPO"
echo "Token works and is saved as a GitHub secret."
