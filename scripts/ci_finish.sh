#!/usr/bin/env bash
# After the Manager: attach videos, commit the office, report on Telegram.
# usage: ci_finish.sh <rhythm> <manager step outcome>
set -uo pipefail
RHYTHM="$1"; OUTCOME="${2:-unknown}"
PLAN="daily/${RUN_DATE}/${RUN_HOUR}/plan.json"
if [ "$RHYTHM" = production ] && [ -f "$PLAN" ]; then
  HOLD=""; [ "${DRY_RUN:-true}" = true ] && HOLD="--hold"
  python3 scripts/attach_videos.py "$PLAN" "run-${RUN_DATE}-${RUN_HOUR}" $HOLD || OUTCOME="failure (attach)"
fi
# Checkout keeps no credentials (the Manager must not see them): authenticate pushes here only.
git config --local http.https://github.com/.extraheader "AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 | tr -d '\n')"
python3 company/tools/proposals.py notify || true
# Never commit the publisher's files from here (single writer per file).
git add daily company ':!company/published' ':!uploads.csv' 2>/dev/null
git commit -qm "${RHYTHM}: ${RUN_DATE} ${RUN_HOUR:-} (${OUTCOME})" || echo "nothing to commit"
for i in 1 2 3; do git pull -q --rebase && git push -q && break; sleep $((i * 5)); done
case "$RHYTHM" in
  production) REPORT="company/reports/${RUN_DATE}-${RUN_HOUR}.md" ;;
  *) REPORT="company/reports/${RUN_DATE}-${RHYTHM}.md" ;;
esac
if [ "$OUTCOME" = success ] && [ -f "$REPORT" ]; then
  MSG="$(head -n 12 "$REPORT")"
else
  MSG="⚠ AiLeap ${RHYTHM} run ${RUN_DATE} ${RUN_HOUR:-} incomplete (${OUTCOME}). Log: ${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}"
fi
python3 company/tools/telegram.py send "$MSG" || true
