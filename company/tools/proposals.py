#!/usr/bin/env python3
"""Level 3 proposals: write them to company/PROPOSALS.md, ask the owner on Telegram,
and record the owner's replies ("approve N", "reject N", "resume youtube|x").

CLI:
  python3 company/tools/proposals.py propose "<title>" "<why>" "<exact change>"
  python3 company/tools/proposals.py apply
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


def _load_state() -> dict:
    return json.loads((_root() / "company/state.json").read_text())


def _save_state(state: dict) -> None:
    (_root() / "company/state.json").write_text(json.dumps(state) + "\n")


def _today() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime("%Y-%m-%d")


def propose(title: str, why: str, change: str) -> int:
    state = _load_state()
    n = state["next_proposal"]
    path = _root() / "company/PROPOSALS.md"
    with path.open("a") as f:
        f.write(f"\n## P{n} — {title} (open)\n\n- Raised: {_today()}\n- Why: {why}\n- Change: {change}\n")
    state["next_proposal"] = n + 1
    _save_state(state)
    telegram.send(f"AiLeap proposal P{n}: {title}\n\nWhy: {why}\nChange: {change}\n\nReply: approve {n} / reject {n}")
    return n


def apply_replies() -> list[tuple[int, str]]:
    state = _load_state()
    texts, state["telegram_offset"] = telegram.read_replies(state["telegram_offset"])
    path = _root() / "company/PROPOSALS.md"
    doc = path.read_text()
    done = []
    for text in texts:
        m = DECISION.match(text)
        if m:
            word, n = m.group(1).lower(), int(m.group(2))
            head = re.compile(rf"^(## P{n} — .*) \(open\)$", re.M)
            if head.search(doc):
                verdict = "approved" if word == "approve" else "rejected"
                doc = head.sub(rf"\1 ({verdict} {_today()})", doc, count=1)
                done.append((n, verdict))
            continue
        m = RESUME.match(text)
        if m:
            platform = m.group(1).lower()
            status_path = _root() / "company/published/_status.json"
            status = json.loads(status_path.read_text()) if status_path.exists() else {}
            if platform in status.get("blocked", {}):
                del status["blocked"][platform]
                status_path.write_text(json.dumps(status) + "\n")
            done.append((0, f"resume {platform}"))
    path.write_text(doc)
    _save_state(state)
    return done


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "propose" and len(sys.argv) == 5:
        print(f"P{propose(*sys.argv[2:5])}")
    elif cmd == "apply":
        for n, what in apply_replies():
            print(f"P{n} {what}" if n else what)
    else:
        sys.exit(__doc__)
