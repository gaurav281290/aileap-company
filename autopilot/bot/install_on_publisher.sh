#!/usr/bin/env bash
# Install or update the AiLeap Telegram bot on the publisher machine. Run it FROM YOUR MAC, so root
# never runs a file the publisher's own (aileap) account could have changed:
#   ssh root@<publisher> 'bash -s' < autopilot/bot/install_on_publisher.sh
# Makes the bot's own git clone, a Python environment with the Anthropic SDK, and the service.
# The Anthropic API key goes in /etc/aileap/bot.env (the owner puts it there; see AUTONOMY.md).
# The bot starts only once that key exists.
set -euo pipefail
D=/opt/aileap-publisher
REPO_URL=$(sudo -u aileap git -C "$D/repo" remote get-url origin)
if [ ! -d "$D/bot-repo/.git" ]; then
  sudo -u aileap git clone -q "$REPO_URL" "$D/bot-repo"
  sudo -u aileap git -C "$D/bot-repo" config user.name "aileap-bot"
  sudo -u aileap git -C "$D/bot-repo" config user.email "aileap-bot@users.noreply.github.com"
else
  sudo -u aileap git -C "$D/bot-repo" pull -q --rebase --autostash
fi
[ -x "$D/botvenv/bin/python" ] || sudo -u aileap python3 -m venv "$D/botvenv"
sudo -u aileap "$D/botvenv/bin/pip" install -q --upgrade pip >/dev/null
sudo -u aileap "$D/botvenv/bin/pip" install -q "anthropic>=1,<2"
# The service definition lives here (sent from the Mac), not in an aileap-owned folder.
cat > /etc/systemd/system/aileap-bot.service <<'UNIT'
[Unit]
Description=AiLeap Telegram bot: trending ideas -> AI-written Short scripts -> owner approval -> queue
After=network-online.target
Wants=network-online.target

[Service]
User=aileap
WorkingDirectory=/opt/aileap-publisher/bot-repo
# Telegram token and chat id (shared with the publisher), then the Anthropic API key (bot only)
EnvironmentFile=/etc/aileap/aileap.env
EnvironmentFile=/etc/aileap/bot.env
Environment=AILEAP_BOT_REPO=/opt/aileap-publisher/bot-repo
Environment=AILEAP_BOT_STATE=/opt/aileap-publisher/work/bot-state.json
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/aileap-publisher/botvenv/bin/python /opt/aileap-publisher/bot-repo/autopilot/bot/bot.py
Restart=always
RestartSec=15
MemoryMax=300M
Nice=5

[Install]
WantedBy=multi-user.target
UNIT
chmod 644 /etc/systemd/system/aileap-bot.service
[ -f /etc/aileap/bot.env ] || install -m 600 /dev/null /etc/aileap/bot.env
systemctl daemon-reload
if grep -q '^ANTHROPIC_API_KEY=.' /etc/aileap/bot.env; then
  systemctl enable -q aileap-bot
  systemctl restart aileap-bot
  sleep 3
  systemctl is-active aileap-bot
else
  echo "Installed. Waiting for the Anthropic API key in /etc/aileap/bot.env before starting."
fi
