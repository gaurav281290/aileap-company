#!/usr/bin/env bash
# After the Manager: attach and release (production), scan, commit, push, report on Telegram.
# usage: ci_finish.sh <rhythm> <manager step outcome>
set -uo pipefail
RHYTHM="$1"; OUTCOME="${2:-unknown}"
# Checkout keeps no credentials (the Manager must not see them): authenticate pushes here only.
git config --local http.https://github.com/.extraheader "AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 | tr -d '\n')"
python3 company/tools/proposals.py notify || true

if [ "$RHYTHM" = production ]; then
  MODE=--live; [ "${DRY_RUN:-true}" = true ] && MODE=--dry
  RESULT=--failure; [ "$OUTCOME" = success ] && RESULT=--success
  python3 scripts/finish_run.py "$RUN_DATE" "$RUN_HOUR" "$MODE" "$RESULT" || OUTCOME="failure (attach)"
fi

# Never commit the publishers' files from here (single writer per file).
git add daily company ':!company/published' ':!uploads.csv' 2>/dev/null
if ! gitleaks protect --staged --redact --no-banner; then
  git reset -q
  OUTCOME="failure (secret scan blocked the commit)"
else
  git commit -qm "${RHYTHM}: ${RUN_DATE} ${RUN_HOUR:-} (${OUTCOME})" || echo "nothing to commit"
  PUSHED=no
  for i in 1 2 3; do
    if git pull -q --rebase --autostash && git push -q; then PUSHED=yes; break; fi
    git rebase --abort 2>/dev/null; sleep $((i * 5))
  done
  [ "$PUSHED" = yes ] || OUTCOME="failure (push)"
fi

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
[ "$OUTCOME" = success ]
