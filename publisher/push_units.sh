#!/usr/bin/env bash
# Copy the publisher's systemd units from this (owner's) checkout to the VPS as root.
# usage: bash publisher/push_units.sh root@<publisher-host>
set -euo pipefail
HOST="${1:?usage: push_units.sh root@<host>}"
cd "$(dirname "$0")"
scp -q aileap-publisher.service aileap-publisher.timer aileap-xvfb.service aileap-vnc.service "$HOST":/etc/systemd/system/
ssh "$HOST" 'chown root:root /etc/systemd/system/aileap-*; chmod 644 /etc/systemd/system/aileap-*; systemctl daemon-reload'
echo "units installed"
