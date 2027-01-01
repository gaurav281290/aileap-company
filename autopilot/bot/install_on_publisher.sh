#!/usr/bin/env bash
# Install or update the AiLeap Telegram bot on the publisher machine. Run as root there:
#   bash /opt/aileap-publisher/repo/autopilot/bot/install_on_publisher.sh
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
install -m 644 "$D/bot-repo/autopilot/bot/aileap-bot.service" /etc/systemd/system/aileap-bot.service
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
