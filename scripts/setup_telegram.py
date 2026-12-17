#!/usr/bin/env python3
"""One-time owner setup for the AiLeap Telegram bot. Run it yourself on your Mac:

    python3 scripts/setup_telegram.py [root@<publisher-host>]

1. Create a bot with @BotFather in Telegram and copy its token.
2. Run this script and paste the token when asked (it is not shown on screen).
3. When it shows a one-time code, send that code to your bot in Telegram, then press Enter.
   Only the chat that sends the code is bound, so nobody else can take the bot over.

It finds your chat id, saves TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID as GitHub
secrets of the repo (with the gh CLI you are already signed in to), and sends a test
message. The token is never printed or written to disk.
"""
from __future__ import annotations

import getpass
import json
import secrets
import subprocess
import sys
import urllib.request

REPO = "gaurav281290/aileap-company"


def chat_id_from_updates(res: dict, code: str | None = None):
    """Latest private chat; with `code`, only a chat that sent exactly that code."""
    chats = [u["message"]["chat"]["id"] for u in res.get("result", [])
             if u.get("message", {}).get("chat", {}).get("type") == "private"
             and (code is None or u["message"].get("text", "").strip() == code)]
    return chats[-1] if chats else None


def call(token: str, method: str, payload: dict) -> dict:
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def env_file_text(token: str, chat) -> str:
    return f"TELEGRAM_BOT_TOKEN={token}\nTELEGRAM_CHAT_ID={chat}\n"


def write_vps_env(host: str, token: str, chat) -> None:
    """Root-only env file the publisher service reads (sent over SSH stdin, never on argv)."""
    subprocess.run(["ssh", host, "install -m 600 /dev/stdin /etc/aileap/aileap.env"],
                   input=env_file_text(token, chat).encode(), check=True)


def set_secret(name: str, value: str) -> None:
    subprocess.run(["gh", "secret", "set", name, "-R", REPO], input=value.encode(), check=True)


def main() -> None:
    token = getpass.getpass("Paste the bot token from @BotFather (hidden): ").strip()
    me = call(token, "getMe", {})
    print(f"Bot: @{me['result']['username']}")
    code = "aileap-" + secrets.token_hex(3)
    input(f"In Telegram, open @{me['result']['username']} and send exactly: {code}\nThen press Enter here... ")
    chat = chat_id_from_updates(call(token, "getUpdates", {}), code=code)
    if chat is None:
        sys.exit("Code not found. Send the code to your bot, then run this again.")
    set_secret("TELEGRAM_BOT_TOKEN", token)
    set_secret("TELEGRAM_CHAT_ID", str(chat))
    if len(sys.argv) > 1:  # e.g. root@<publisher-host>
        write_vps_env(sys.argv[1], token, chat)
        print(f"Saved the publisher's alert settings on {sys.argv[1]}.")
    call(token, "sendMessage", {"chat_id": chat, "text": "AiLeap office online. Reports, alerts and proposals will arrive here."})
    print("Saved both GitHub secrets and sent a test message. Check Telegram.")


if __name__ == "__main__":
    main()
