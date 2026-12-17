#!/usr/bin/env bash
# Copy the publisher's systemd units from this (owner's) checkout to the VPS as root.
# usage: bash publisher/push_units.sh root@<publisher-host>
set -euo pipefail
HOST="${1:?usage: push_units.sh root@<host>}"
cd "$(dirname "$0")"
# Unit files run as root, and bots can push to this repo, so only install files whose
# fingerprints the owner approved. Pins live outside the repo, on the owner's machine.
UNITS="aileap-publisher.service aileap-publisher.timer aileap-xvfb.service aileap-vnc.service"
PINS="${HOME}/.config/aileap/units.sha256"
mkdir -p "$(dirname "$PINS")"
for f in $UNITS; do  # refuse hidden bytes that could disguise what is shown below
  if LC_ALL=C grep -q '[^[:print:][:space:]]' "$f" || LC_ALL=C grep -q $'\r' "$f"; then
    echo "refusing: $f contains control or non-ASCII characters"; exit 1
  fi
done
if ! shasum -a 256 -c "$PINS" --status 2>/dev/null; then
  echo "These unit files differ from the last version you approved:"
  for f in $UNITS; do echo "----- $f"; cat -v "$f"; done
  read -r -p "Install exactly these files on $HOST as root? Type yes: " ok
  [ "$ok" = yes ] || { echo "Nothing installed."; exit 1; }
  shasum -a 256 $UNITS > "$PINS"
fi
scp -q aileap-publisher.service aileap-publisher.timer aileap-xvfb.service aileap-vnc.service "$HOST":/etc/systemd/system/
ssh "$HOST" 'chown root:root /etc/systemd/system/aileap-*; chmod 644 /etc/systemd/system/aileap-*; systemctl daemon-reload'
echo "units installed"
