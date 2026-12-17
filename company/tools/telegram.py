#!/usr/bin/env python3
"""Talk to the owner through the private AiLeap Telegram bot.

Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (the only chat the bot talks to or listens to).
CLI: python3 company/tools/telegram.py send "<text>"
"""
import json
import os
import sys
import urllib.request

LIMIT = 4000


def _call(method: str, payload: dict) -> dict:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _configured() -> bool:
    if os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"):
        return True
    print("telegram: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set, skipping", file=sys.stderr)
    return False


def send(text: str) -> None:
    if not _configured():
        return
    chat = os.environ["TELEGRAM_CHAT_ID"]
    for i in range(0, max(len(text), 1), LIMIT):
        _call("sendMessage", {"chat_id": chat, "text": text[i:i + LIMIT], "disable_web_page_preview": True})


def read_replies(offset: int) -> tuple[list[str], int]:
    """Texts the owner sent since `offset`, and the offset to use next time."""
    if not _configured():
        return [], offset
    owner = str(os.environ["TELEGRAM_CHAT_ID"])
    res = _call("getUpdates", {"offset": offset, "timeout": 0})
    texts, new_offset = [], offset
    for u in res.get("result", []):
        new_offset = max(new_offset, u["update_id"] + 1)
        msg = u.get("message") or {}
        if str(msg.get("chat", {}).get("id")) == owner and msg.get("text"):
            texts.append(msg["text"])
    return texts, new_offset


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "send":
        send(" ".join(sys.argv[2:]))
    else:
        sys.exit("usage: telegram.py send <text>")
