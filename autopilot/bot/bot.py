#!/usr/bin/env python3
"""AiLeap Telegram bot: trending ideas -> AI-written Short scripts -> owner approval -> queue.

Runs on the publisher machine as a service (aileap-shorts-bot.service). Plain code except one Claude call
per script (writer.py). It is the only reader of the bot's Telegram messages.

  Every morning (06:30 Bangkok time) and on /ideas: the freshest on-topic headlines, with buttons.
  Each morning it writes up to AILEAP_BOT_AUTO_PER_DAY (12) Short scripts from the top stories by
  itself (no approval): each one that passes the checks goes to the front of autopilot/queue/short/
  (committed and pushed from its own clone), and the owner gets it with a "Remove" button.
  /ideas shows the list with buttons to write a specific story the same way.
  /queue: how many Shorts are waiting.  "resume youtube" / "resume x": lift a sign-out pause.

Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (the only chat it answers), ANTHROPIC_API_KEY,
     AILEAP_BOT_REPO (its git clone), AILEAP_BOT_STATE (a JSON file it keeps).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import run as ap  # noqa: E402
import topics  # noqa: E402
import writer  # noqa: E402

TZ = dt.timezone(dt.timedelta(hours=7))
IDEAS_AT = dt.time(6, 30)
IDEAS_SHOWN = 10
AUTO_PER_DAY = int(os.environ.get("AILEAP_BOT_AUTO_PER_DAY", "12"))  # scripts written and queued each morning
KEEP_DAYS = 3
HOLD = dt.timedelta(hours=1)  # a queued news Short waits this long before a run may use it (time to Remove)


# ------------------------------------------------------------------ Telegram
class Telegram:
    def __init__(self, token: str, chat_id: str):
        self.token, self.chat_id = token, str(chat_id)

    def _api(self, method: str, payload: dict, timeout: int = 70) -> dict:
        req = urllib.request.Request(f"https://api.telegram.org/bot{self.token}/{method}",
                                     data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)

    def updates(self, offset: int, wait: int = 50) -> list[dict]:
        return self._api("getUpdates", {"offset": offset, "timeout": wait,
                                        "allowed_updates": ["message", "callback_query"]}).get("result", [])

    def send(self, text: str, buttons: list[list[tuple[str, str]]] | None = None) -> int | None:
        payload = {"chat_id": self.chat_id, "text": text[:4000], "disable_web_page_preview": True}
        if buttons:
            payload["reply_markup"] = {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in row] for row in buttons]}
        return (self._api("sendMessage", payload).get("result") or {}).get("message_id")

    def answer(self, callback_id: str, text: str = "") -> None:
        self._api("answerCallbackQuery", {"callback_query_id": callback_id, "text": text[:180]})

    def drop_buttons(self, message_id: int) -> None:
        self._api("editMessageReplyMarkup", {"chat_id": self.chat_id, "message_id": message_id,
                                             "reply_markup": {"inline_keyboard": []}})


# ------------------------------------------------------------------ git (its own clone)
def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def pull(repo: Path) -> bool:
    if git(repo, "pull", "-q", "--rebase", "--autostash").returncode == 0:
        return True
    git(repo, "rebase", "--abort")
    return False


def commit_push(repo: Path, paths: list[str], message: str) -> bool:
    if git(repo, "add", "-A", "--", *paths).returncode != 0:
        return False
    if git(repo, "diff", "--cached", "--quiet").returncode != 0 and git(repo, "commit", "-qm", message).returncode != 0:
        return False
    for _ in range(3):
        if pull(repo) and git(repo, "push", "-q").returncode == 0:
            return True
        time.sleep(3)
    return False


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", ap.safe_name(title.lower())).strip("-")
    return s[:24].strip("-") or "story"


def draft_text(item: dict, idea: dict, limit: int = 3800) -> list[str]:
    """Everything that gets published (title, on-screen hook, description, tags, spoken lines,
    on-screen words, animation text), split into messages of at most `limit` characters."""
    lines = [f"📝 Draft Short: {item['title']}", f"(from: {idea['title']})", "",
             f"On screen at the start: {item.get('hook', '')}", "", "Spoken lines:"]
    for n, s in enumerate(item["scenes"], 1):
        extra = [f"on screen: {s['keyword']}"] if s.get("keyword") else []
        if s.get("visual"):
            extra.append("animation: " + json.dumps(s["visual"], ensure_ascii=False))
        lines.append(f"{n}. {s['text']}" + (f"  [{' | '.join(extra)}]" if extra else ""))
    lines += ["", "YouTube description:", item.get("description", ""), "",
              "Tags: " + ", ".join(item.get("tags", [])), "",
              f"Source: {idea['link']}", "Written by AI from the source. If anything is wrong, tap Remove before it goes out."]
    parts, cur = [], ""
    for line in lines:
        line += "\n"
        while line:
            room = limit - len(cur)
            if len(line) <= room:  # fits: add it
                cur, line = cur + line, ""
            elif len(line) <= limit and cur:  # fits in a fresh message: start one
                parts.append(cur)
                cur = ""
            else:  # longer than a whole message: split it, never cut it
                parts.append(cur + line[:room])
                cur, line = "", line[room:]
    parts.append(cur)
    return [x.rstrip() for x in parts if x.strip()]


# ------------------------------------------------------------------ the bot
class Bot:
    def __init__(self, tg: Telegram, repo: Path, state_path: Path, write=writer.write_script,
                 fetch=topics.fetch, now=lambda: dt.datetime.now(TZ)):
        self.tg, self.repo, self.state_path = tg, Path(repo), Path(state_path)
        self.write, self.fetch, self.now = write, fetch, now
        self.lock = threading.RLock()
        self.git_lock = threading.RLock()  # one git sequence at a time (worker thread and main loop)
        self.jobs: queue.Queue = queue.Queue()
        self.state = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}
        self.state.setdefault("offset", 0)
        self.state.setdefault("seq", 0)
        self.state.setdefault("ideas", {})
        self.state.setdefault("drafts", {})

    # -- state
    def save(self) -> None:
        with self.lock:
            cutoff = (self.now() - dt.timedelta(days=KEEP_DAYS)).isoformat()
            for k in ("ideas", "drafts"):
                self.state[k] = {i: v for i, v in self.state[k].items() if v.get("at", "") >= cutoff}
            tmp = self.state_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.state, indent=1, ensure_ascii=False))
            tmp.replace(self.state_path)

    def new_id(self, prefix: str) -> str:
        with self.lock:
            self.state["seq"] += 1
            return f"{prefix}{self.state['seq']}"

    # -- queue facts
    def waiting(self) -> int:
        with self.git_lock:
            pull(self.repo)
            return len(ap.available(self.repo, "short", self.repo / "autopilot/queue"))

    # -- ideas
    def send_ideas(self, auto: bool = False) -> None:
        cfg = topics.load_config()
        stories, failed = topics.collect(cfg, self.fetch)
        with self.lock:
            seen = {v["link"] for v in self.state["ideas"].values()}
        ranked = topics.rank(stories, cfg, dt.datetime.now(dt.timezone.utc), seen | topics.already_sent(self.repo))
        ideas = ranked[:max(IDEAS_SHOWN, AUTO_PER_DAY if auto else 0)]
        with self.lock:
            self.state["ideas_sent"] = self.now().date().isoformat()
        if not ideas:
            self.tg.send("💡 No fresh matching stories right now. Send /ideas later to check again.")
            self.save()
            return
        head = (f"🤖 Writing today's Shorts automatically from these {len(ideas)} stories. Each one that passes the "
                "checks goes straight into the queue; you get a message for each with a ❌ Remove button:"
                if auto else f"💡 Fresh story ideas ({len(ideas)}). Tap a number to have a Short written and queued:")
        lines, ids = [head], []
        for n, r in enumerate(ideas, 1):
            iid = self.new_id("i")
            with self.lock:
                self.state["ideas"][iid] = {"title": r["title"], "link": r["link"], "source": r["source"], "at": self.now().isoformat()}
            ids.append(iid)
            lines.append(f"{n}. {r['title']} — {r['source']}")
        lines.append(f"\nShorts waiting in the queue: {self.waiting()}")
        if auto:
            for iid in ids:
                self.jobs.put(iid)
            self.tg.send("\n".join(lines))
            self.save()
            return
        nums = [(f"✍️ {n}", f"w:{iid}") for n, iid in enumerate(ids, 1)]
        rows = [nums[i:i + 5] for i in range(0, len(nums), 5)] + [[(f"✍️ Write all {len(ids)}", "wall:" + ",".join(ids))]]
        if len(rows[-1][0][1]) > 64:  # Telegram limits button data to 64 bytes
            rows[-1] = [(f"✍️ Write all {len(ids)}", f"wall:{ids[0]}-{ids[-1]}")]
        self.tg.send("\n".join(lines), rows)
        self.save()

    # -- writing (worker thread)
    def worker(self) -> None:
        while True:
            iid = self.jobs.get()
            try:
                self.write_one(iid)
            except Exception:
                traceback.print_exc()
                self.tg.send("⚠ Something went wrong writing a script; it was skipped.")

    def write_one(self, iid: str) -> None:
        with self.lock:
            idea = self.state["ideas"].get(iid)
        if not idea:
            return
        res = self.write(idea["link"], idea["title"])
        if "ok" not in res:
            self.tg.send(f"⏭ Skipped \"{idea['title']}\": {res.get('skip') or res.get('error')}")
            return
        item = res["ok"]
        did = self.new_id("d")
        with self.lock:
            self.state["drafts"][did] = {"item": item, "idea": iid, "status": "pending", "at": self.now().isoformat()}
        msg = self.approve(did)  # no approval step: queued straight away (the owner can remove it)
        parts = draft_text(item, idea)
        parts[0] = f"{'🟢 Queued automatically' if msg.startswith('✅') else '⚠ Not queued: ' + msg}\n\n" + parts[0]
        for part in parts[:-1]:
            self.tg.send(part)
        queued = self.state["drafts"][did]["status"] == "approved"
        self.tg.send(parts[-1], [[("❌ Remove", f"rm:{did}")]] if queued else [[("🔁 Try again", f"a:{did}")]])

    # -- approving
    def approve(self, did: str) -> str:
        with self.lock:
            d = self.state["drafts"].get(did)
            if not d or d["status"] != "pending":
                return "This draft was already handled."
            d["status"] = "approving"
        item = dict(d["item"])
        problems = ap.validate({**item, "format": "short"}, "short")
        if problems:
            with self.lock:
                d["status"] = "pending"
            return "This draft no longer passes the checks: " + "; ".join(problems)[:150]
        stem = f"000-news-{self.now():%Y%m%d-%H%M%S}-{slugify(item['title'])}"
        rel = f"autopilot/queue/short/{stem}.json"
        not_before = (self.now() + HOLD).isoformat(timespec="minutes")
        with self.git_lock:
            pull(self.repo)
            (self.repo / rel).write_text(json.dumps({**item, "format": "short", "not_before": not_before},
                                                    indent=1, ensure_ascii=False) + "\n")
            ok = commit_push(self.repo, [rel], f"bot: queue news Short {stem}")
            if not ok:  # undo completely: no local commit or file left behind
                git(self.repo, "reset", "-q", "--hard", "@{upstream}")
                (self.repo / rel).unlink(missing_ok=True)
        with self.lock:
            d["status"] = "approved" if ok else "pending"
            d["file"] = rel if ok else None
        self.save()
        if not ok:
            return "Could not save it to GitHub just now; tap Try again in a minute."
        return f"✅ Queued. It goes out in one of the next runs (every 2 hours). Shorts waiting: {self.waiting()}"

    def remove(self, did: str) -> str:
        """Take a queued script out again, unless a run has already made it."""
        with self.lock:
            d = self.state["drafts"].get(did)
        if not d or d.get("status") != "approved" or not d.get("file"):
            return "Nothing to remove."
        rel = d["file"]
        qid = "short/" + Path(rel).stem
        with self.git_lock:
            if not pull(self.repo):
                return "Could not check GitHub just now; tap Remove again in a minute."
            if qid in ap.used_ids(self.repo):
                return "Too late: this Short was already made. Delete it on YouTube if needed."
            if (self.repo / rel).exists():
                (self.repo / rel).unlink()
            ok = commit_push(self.repo, [rel], f"bot: remove news Short {Path(rel).stem} (owner)")
            if ok and git(self.repo, "cat-file", "-e", f"@{{upstream}}:{rel}").returncode == 0:
                ok = False  # still on GitHub: not removed
            if not ok:
                git(self.repo, "reset", "-q", "--hard", "@{upstream}")
        if not ok:
            return "Could not save the removal to GitHub just now; tap Remove again in a minute."
        with self.lock:
            d["status"] = "removed"
        self.save()
        return "❌ Removed from the queue."

    def resume(self, platform: str) -> str:
        rel = f"company/published/_status.{platform}.json"
        with self.git_lock:
            pull(self.repo)
            if not (self.repo / rel).exists():
                return f"{platform} is not paused."
            (self.repo / rel).unlink()
            ok = commit_push(self.repo, [rel], f"bot: resume {platform} (owner)")
            if not ok:
                git(self.repo, "reset", "-q", "--hard", "@{upstream}")
        return (f"▶ {platform} resumed: the publisher starts again at its next check (within 10 minutes)."
                if ok else "Could not save the resume to GitHub just now; send it again in a minute.")

    # -- dispatch
    def handle(self, u: dict) -> None:
        if "callback_query" in u:
            cq = u["callback_query"]
            chat = str(((cq.get("message") or {}).get("chat") or {}).get("id", ""))
            if chat != self.tg.chat_id:
                return
            data = cq.get("data", "")
            kind, _, arg = data.partition(":")
            reply, drop = "", False
            if kind == "w" and arg in self.state["ideas"]:
                self.jobs.put(arg)
                reply = "Writing… it is queued in about a minute."
            elif kind == "wall":
                if "-" in arg:
                    a, b = (int(x.lstrip("i")) for x in arg.split("-"))
                    ids = [f"i{n}" for n in range(a, b + 1)]
                else:
                    ids = arg.split(",")
                ids = [i for i in ids if i in self.state["ideas"]]
                for i in ids:
                    self.jobs.put(i)
                reply, drop = f"Writing {len(ids)} Shorts… each is queued as it's done.", True
            elif kind == "a":
                reply, drop = self.approve(arg), True
            elif kind == "rm":
                reply = self.remove(arg)
                drop = reply.startswith("❌") or reply.startswith("Too late")
            elif kind == "r" and arg in self.state["drafts"]:
                with self.lock:
                    self.state["drafts"][arg]["status"] = "rejected"
                self.save()
                reply, drop = "Skipped.", True
            elif kind == "x" and arg in self.state["drafts"]:
                with self.lock:
                    self.state["drafts"][arg]["status"] = "rejected"
                    iid = self.state["drafts"][arg]["idea"]
                self.jobs.put(iid)
                reply, drop = "Rewriting… a new draft is on its way.", True
            self.tg.answer(cq["id"], reply[:180])
            if drop and (cq.get("message") or {}).get("message_id"):
                self.tg.drop_buttons(cq["message"]["message_id"])
            if reply and kind in ("a", "rm"):
                self.tg.send(reply)
            return
        msg = u.get("message") or {}
        if str((msg.get("chat") or {}).get("id", "")) != self.tg.chat_id:
            return
        text = (msg.get("text") or "").strip()
        m = re.fullmatch(r"(?i)resume\s+(youtube|x)", text)
        if m:
            self.tg.send(self.resume(m.group(1).lower()))
        elif text.lower() in ("/ideas", "ideas"):
            self.send_ideas()
        elif text.lower() in ("/queue", "queue"):
            self.tg.send(f"Shorts waiting in the queue: {self.waiting()} (one goes out every 2 hours).")
        else:
            self.tg.send("AiLeap bot. /ideas: fresh story ideas to turn into Shorts. /queue: Shorts waiting. "
                         "\"resume youtube\" or \"resume x\": restart uploads after signing in again.")

    def due_ideas(self) -> bool:
        now = self.now()
        return now.time() >= IDEAS_AT and self.state.get("ideas_sent") != now.date().isoformat()

    def loop(self) -> None:
        threading.Thread(target=self.worker, daemon=True).start()
        backoff = 5
        while True:
            try:
                if self.due_ideas():
                    self.send_ideas(auto=AUTO_PER_DAY > 0)
                for u in self.tg.updates(self.state["offset"] + 1 if self.state["offset"] else 0):
                    self.state["offset"] = u["update_id"]
                    self.save()  # never handle the same update twice, even after a crash
                    self.handle(u)
                backoff = 5
            except Exception:
                traceback.print_exc()
                time.sleep(backoff)
                backoff = min(backoff * 2, 300)


def main() -> None:
    need = ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "ANTHROPIC_API_KEY", "AILEAP_BOT_REPO", "AILEAP_BOT_STATE"]
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        sys.exit("aileap-shorts-bot: missing settings: " + ", ".join(missing))
    bot = Bot(Telegram(os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]),
              Path(os.environ["AILEAP_BOT_REPO"]), Path(os.environ["AILEAP_BOT_STATE"]))
    print("aileap-shorts-bot: running")
    bot.loop()


if __name__ == "__main__":
    main()
