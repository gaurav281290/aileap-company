#!/usr/bin/env bash
# Copy the publisher's systemd units from this (owner's) checkout to the VPS as root.
# usage: bash publisher/push_units.sh root@<publisher-host>
set -euo pipefail
HOST="${1:?usage: push_units.sh root@<host>}"
cd "$(dirname "$0")"
# Refuse unit files last changed by a bot (the publisher and CI can push to this repo).
for f in aileap-publisher.service aileap-publisher.timer aileap-xvfb.service aileap-vnc.service; do
  who="$(git log -1 --format=%an -- "$f")"
  case "$who" in aileap-publisher|aileap-bot) echo "refusing: $f was last changed by $who — review it first"; exit 1 ;; esac
  git diff --quiet HEAD -- "$f" || { echo "refusing: $f has uncommitted changes"; exit 1; }
done
scp -q aileap-publisher.service aileap-publisher.timer aileap-xvfb.service aileap-vnc.service "$HOST":/etc/systemd/system/
ssh "$HOST" 'chown root:root /etc/systemd/system/aileap-*; chmod 644 /etc/systemd/system/aileap-*; systemctl daemon-reload'
echo "units installed"
