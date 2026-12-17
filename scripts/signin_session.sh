#!/usr/bin/env bash
# One-time owner sign-in on the publisher machine, run on the owner's Mac:
#   bash scripts/signin_session.sh root@<publisher-host> youtube   (then again with: x)
# Opens a remote-desktop window (macOS Screen Sharing) onto the publisher's Chrome profile
# through an SSH tunnel. The VNC server has no network port; a one-time password is shown.
set -euo pipefail
HOST="${1:?usage: signin_session.sh root@<host> youtube|x}"; PLATFORM="${2:?youtube or x}"
case "$PLATFORM" in
  youtube) PORT=9333; URL="https://studio.youtube.com/" ;;
  x) PORT=9335; URL="https://x.com/login" ;;
  *) echo "platform must be youtube or x"; exit 1 ;;
esac
PASS=$(ssh "$HOST" "bash -s" <<REMOTE
set -e
D=/opt/aileap-publisher
cp \$D/repo/publisher/aileap-vnc.service /etc/systemd/system/ && systemctl daemon-reload
P=\$(head -c 9 /dev/urandom | base64 | tr -dc 'a-zA-Z0-9' | head -c 8)
sudo -u aileap x11vnc -storepasswd "\$P" \$D/vnc/passwd >/dev/null 2>&1
chmod 600 \$D/vnc/passwd
systemctl restart aileap-vnc
pkill -u aileap -f "remote-debugging-port=$PORT" || true
sudo -u aileap env DISPLAY=:99 nohup google-chrome --user-data-dir=\$D/profiles/$PLATFORM \
  --remote-debugging-port=$PORT --remote-debugging-address=127.0.0.1 --no-first-run \
  --no-default-browser-check --disable-dev-shm-usage --window-size=1380,880 --window-position=0,0 \
  "$URL" >/dev/null 2>&1 &
sleep 3; echo "\$P"
REMOTE
)
ssh -N -L 5901:/opt/aileap-publisher/vnc/vnc.sock "$HOST" & TUNNEL=$!
trap 'kill $TUNNEL 2>/dev/null; ssh "$HOST" "pkill -u aileap -f remote-debugging-port=$PORT; systemctl stop aileap-vnc" || true' EXIT
sleep 2
echo
echo "Screen Sharing is opening. Password: $PASS   (one-time, works only through this tunnel)"
open "vnc://localhost:5901"
echo "Sign in to $PLATFORM in that window ($( [ "$PLATFORM" = x ] && echo 'as @AiLeapPro only' || echo 'with the AiLeap channel account')),"
read -r -p "then close Screen Sharing and press Enter here to finish... "
