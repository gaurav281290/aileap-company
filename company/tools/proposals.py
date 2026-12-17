#!/usr/bin/env python3
"""Level 3 proposals. The record is company/decisions.json, written only by this tool
(agents are denied direct edits). company/PROPOSALS.md is a readable copy, regenerated
on every change; editing it changes nothing.

CLI:
  python3 company/tools/proposals.py propose "<title>" "<why>" "<exact change>"
  python3 company/tools/proposals.py notify         # send queued proposals (workflow Finish step)
  python3 company/tools/proposals.py apply          # record the owner's Telegram replies
  python3 company/tools/proposals.py status <N>     # open | approved | rejected | unknown
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telegram  # noqa: E402

DECISION = re.compile(r"^\s*(approve|reject)\s+P?(\d+)\s*$", re.I)
RESUME = re.compile(r"^\s*resume\s+(youtube|x)\s*$", re.I)


def _root() -> Path:
    return Path(os.environ.get("AILEAP_ROOT") or Path(__file__).resolve().parents[2])


def _read(name: str) -> dict:
    return json.loads((_root() / "company" / name).read_text())


def _write(name: str, data: dict) -> None:
    (_root() / "company" / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def _today() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime("%Y-%m-%d")


def _one_line(s: str) -> str:
    return " ".join(str(s).split()).lstrip("#").strip()


def _render(dec: dict) -> None:
    out = ["# Proposals for the owner", "",
           "Readable copy of company/decisions.json (the record). Editing this file changes nothing.",
           "The owner answers on Telegram: `approve N` / `reject N`."]
    for n, it in sorted(dec["items"].items(), key=lambda kv: int(kv[0])):
        state = it["status"] if it["status"] == "open" else f"{it['status']} {it.get('decided', '')}".strip()
        out += ["", f"## P{n} — {it['title']} ({state})", "",
                f"- Raised: {it['raised']}", f"- Why: {it['why']}", f"- Change: {it['change']}"]
    (_root() / "company/PROPOSALS.md").write_text("\n".join(out) + "\n")


def propose(title: str, why: str, change: str) -> int:
    dec = _read("decisions.json")
    n = dec["next"]
    item = {"title": _one_line(title), "why": _one_line(why), "change": _one_line(change),
            "status": "open", "raised": _today()}
    item["notified"] = False
    dec["items"][str(n)] = item
    dec["next"] = n + 1
    _write("decisions.json", dec)
    _render(dec)
    return n


def notify() -> list[int]:
    """Send not-yet-sent proposals to the owner (run by the workflow's Finish step)."""
    dec = _read("decisions.json")
    sent = []
    for n, it in sorted(dec["items"].items(), key=lambda kv: int(kv[0])):
        if it.get("notified") is False:
            telegram.send(f"AiLeap proposal P{n}: {it['title']}\n\nWhy: {it['why']}\nChange: {it['change']}\n\n"
                          f"Reply: approve {n} / reject {n}")
            it["notified"] = True
            sent.append(int(n))
    if sent:
        _write("decisions.json", dec)
    return sent


def status(n: int) -> str:
    return _read("decisions.json")["items"].get(str(n), {}).get("status", "unknown")


def apply_replies() -> list[tuple[int, str]]:
    state = _read("state.json")
    texts, state["telegram_offset"] = telegram.read_replies(state["telegram_offset"])
    dec = _read("decisions.json")
    done = []
    for text in texts:
        m = DECISION.match(text)
        if m:
            it = dec["items"].get(m.group(2))
            if it and it["status"] == "open":
                it["status"] = "approved" if m.group(1).lower() == "approve" else "rejected"
                it["decided"] = _today()
                done.append((int(m.group(2)), it["status"]))
            continue
        m = RESUME.match(text)
        if m:
            platform = m.group(1).lower()
            path = _root() / "company/published/_status.json"
            st = json.loads(path.read_text()) if path.exists() else {}
            if platform in st.get("blocked", {}):
                del st["blocked"][platform]
                path.write_text(json.dumps(st) + "\n")
            done.append((0, f"resume {platform}"))
    _write("state.json", state)
    if any(n for n, _ in done):
        _write("decisions.json", dec)
        _render(dec)
    return done


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "propose" and len(sys.argv) == 5:
        print(f"P{propose(*sys.argv[2:5])}")
    elif cmd == "notify":
        print("sent", notify())
    elif cmd == "apply":
        for n, what in apply_replies():
            print(f"P{n} {what}" if n else what)
    elif cmd == "status" and len(sys.argv) == 3:
        print(status(int(sys.argv[2].lstrip("Pp"))))
    else:
        sys.exit(__doc__)
