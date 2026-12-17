#!/usr/bin/env python3
"""One-time owner setup for the AiLeap Telegram bot. Run it yourself on your Mac:

    python3 scripts/setup_telegram.py

1. Create a bot with @BotFather in Telegram and copy its token.
2. Open your new bot in Telegram and send it /start.
3. Run this script and paste the token when asked (it is not shown on screen).

It finds your chat id, saves TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID as GitHub
secrets of the repo (with the gh CLI you are already signed in to), and sends a test
message. The token is never printed or written to disk.
"""
import getpass
import json
import subprocess
import sys
import urllib.request

REPO = "gaurav281290/aileap-company"


def chat_id_from_updates(res: dict):
    chats = [u["message"]["chat"]["id"] for u in res.get("result", [])
             if u.get("message", {}).get("chat", {}).get("type") == "private"]
    return chats[-1] if chats else None


def call(token: str, method: str, payload: dict) -> dict:
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def set_secret(name: str, value: str) -> None:
    subprocess.run(["gh", "secret", "set", name, "-R", REPO], input=value.encode(), check=True)


def main() -> None:
    token = getpass.getpass("Paste the bot token from @BotFather (hidden): ").strip()
    me = call(token, "getMe", {})
    print(f"Bot: @{me['result']['username']}")
    chat = chat_id_from_updates(call(token, "getUpdates", {}))
    if chat is None:
        sys.exit("No /start message found. Open your bot in Telegram, send /start, then run this again.")
    set_secret("TELEGRAM_BOT_TOKEN", token)
    set_secret("TELEGRAM_CHAT_ID", str(chat))
    call(token, "sendMessage", {"chat_id": chat, "text": "AiLeap office online. Reports, alerts and proposals will arrive here."})
    print("Saved both GitHub secrets and sent a test message. Check Telegram.")


if __name__ == "__main__":
    main()
