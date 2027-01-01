#!/usr/bin/env python3
"""Fresh topic ideas, fetched from news feeds with plain code (no AI).

Every morning: read the feeds in autopilot/feeds.json, keep stories from the last 36 hours,
score them by AiLeap's subjects (AI, phones, scams, security, money) and by how many
sources carry the same story, skip politics and anything sent before, then
  - write company/ideas/<date>.md (top 12, with links), and
  - send the top 6 to Telegram.
Someone then turns the good ones into scripts in autopilot/queue/ (see AUTONOMY.md).

    python3 autopilot/topics.py <date>           # fetch, save, send
    python3 autopilot/topics.py <date> --no-send # fetch and save only
"""
from __future__ import annotations

import datetime as dt
import email.utils
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
MAX_AGE_H = 36
SAVE_N, SEND_N = 12, 6
ATOM = "{http://www.w3.org/2005/Atom}"
STOP = set("a an the and or of to in on for with is are was be by at as from it its this that how why what new your you".split())


def load_config(path: Path = HERE / "feeds.json") -> dict:
    return json.loads(path.read_text())


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; topic-reader/1.0)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(3_000_000)


def _date(s: str | None) -> dt.datetime | None:
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def _text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext()) if el is not None else "").strip()


LINK_RE = re.compile(r"https?://[^\s<>\x00-\x1f\x7f]+")
# anything that looks like a credential would make the commit's secret scan block the whole run
SECRETISH = re.compile(
    r"(?i)(api[_-]?key|token|secret|passw(or)?d|auth)\s*[=:]|[A-Za-z0-9_]{32,}"
    r"|\b(AKIA|ASIA|ghp_|gho_|ghs_|github_pat_|sk-|xox[abpr]-|AIza|glpat-)")
MD_CHARS = re.compile(r"[\[\]()<>!`*_\\|#~]")


def clean_link(link: str) -> str | None:
    """A safe http(s) link without query or fragment (Hacker News keeps its item id), or None."""
    link = (link or "").strip()
    if not LINK_RE.fullmatch(link):
        return None
    u = urllib.parse.urlsplit(link)
    if u.scheme not in ("http", "https") or not u.hostname or u.username is not None or u.password is not None or "@" in u.netloc:
        return None
    try:
        netloc = u.hostname + (f":{u.port}" if u.port else "")
    except ValueError:
        return None
    query = ""
    if u.hostname == "news.ycombinator.com":
        ids = urllib.parse.parse_qs(u.query).get("id", [])
        query = f"id={ids[0]}" if ids and ids[0].isdigit() else ""
    out = urllib.parse.urlunsplit((u.scheme, netloc, u.path, query, ""))
    return None if SECRETISH.search(out) else out


def clean_title(title: str) -> str | None:
    if SECRETISH.search(title):
        return None
    title = re.sub(r"[\x00-\x1f\x7f]", " ", title)
    title = re.sub(r"https?://\S+", "", title)  # no links inside headlines
    title = MD_CHARS.sub(" ", title)  # no markdown or HTML formatting
    title = re.sub(r"\s+", " ", title).strip()[:200]
    return None if not title or SECRETISH.search(title) or "::" in title else title


def parse(xml: bytes, source: str) -> list[dict]:
    """RSS 2.0 or Atom -> [{title, link, date, source}]."""
    # stdlib expat: no external entities are fetched, and Python 3.12+ bundles an expat
    # that limits entity expansion; feeds are also capped at 3 MB in fetch().
    root = ET.fromstring(xml)
    out = []
    for it in root.iter("item"):
        out.append({"title": _text(it.find("title")), "link": _text(it.find("link")),
                    "date": _date(_text(it.find("pubDate")) or _text(it.find("{http://purl.org/dc/elements/1.1/}date"))),
                    "source": source})
    for e in root.iter(f"{ATOM}entry"):
        link = next((l.get("href") for l in e.findall(f"{ATOM}link") if l.get("rel", "alternate") == "alternate"), None)
        out.append({"title": _text(e.find(f"{ATOM}title")), "link": link or "",
                    "date": _date(_text(e.find(f"{ATOM}published")) or _text(e.find(f"{ATOM}updated"))),
                    "source": source})
    safe = []
    for s in out:
        title, link = clean_title(s["title"]), clean_link(s["link"])
        if title and link:
            safe.append({**s, "title": title, "link": link})
    return safe


def words(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", title.lower()) if w not in STOP and len(w) > 2}


def already_sent(root: Path, today: str = "") -> set[str]:
    links = set()
    for f in (root / "company/ideas").glob("*.md"):
        if f.stem == today:
            continue  # a re-run of the same day lists the same ideas again
        links.update(re.findall(r"^\s+<(https?://[^>\s]+)>$", f.read_text(), flags=re.M))
    return links


def rank(stories: list[dict], cfg: dict, now: dt.datetime, seen: set[str] = frozenset()) -> list[dict]:
    subjects = {k: [w.lower() for w in v] for k, v in cfg["subjects"].items()}
    avoid = [w.lower() for w in cfg.get("avoid", [])]
    fresh = []
    for s in stories:
        if s["link"] in seen or s["date"] is None:
            continue
        age = (now - s["date"]).total_seconds() / 3600
        if not -2 <= age <= MAX_AGE_H:
            continue
        t = f" {s['title'].lower()} "
        if any(re.search(rf"\b{re.escape(a)}\b", t) for a in avoid):
            continue
        hits = sorted({k for k, kws in subjects.items() if any(re.search(rf"\b{re.escape(w)}\b", t) for w in kws)})
        if not hits:
            continue
        fresh.append({**s, "age_h": age, "subjects": hits, "words": words(s["title"])})
    # group the same story told by different sources (shared key words)
    groups: list[list[dict]] = []
    for s in sorted(fresh, key=lambda x: x["age_h"]):
        for g in groups:
            if len(s["words"] & g[0]["words"]) >= 3 and s["source"] not in {x["source"] for x in g}:
                g.append(s)
                break
        else:
            groups.append([s])
    ranked = []
    for g in groups:
        lead = g[0]
        score = 2 * len(lead["subjects"]) + 3 * (len(g) - 1) + max(0, 3 - lead["age_h"] / 12)
        ranked.append({**lead, "score": round(score, 1), "also": [x["source"] for x in g[1:]]})
    ranked.sort(key=lambda x: -x["score"])
    # at most 3 ideas from one source, so one busy feed doesn't fill the list
    out, per = [], {}
    for r in ranked:
        if per.get(r["source"], 0) < 3:
            out.append(r)
            per[r["source"]] = per.get(r["source"], 0) + 1
    return out


def collect(cfg: dict, fetcher=fetch) -> tuple[list[dict], list[str]]:
    stories, failed = [], []
    for f in cfg["feeds"]:
        try:
            stories += parse(fetcher(f["url"]), f["name"])
        except Exception as e:  # one broken feed must not stop the rest
            failed.append(f"{f['name']} ({type(e).__name__})")
    return stories, failed


def render_md(date: str, ideas: list[dict], failed: list[str], n_feeds: int) -> str:
    lines = [f"# Fresh topic ideas — {date}", "",
             f"Fetched by autopilot/topics.py (no AI) from {n_feeds - len(failed)} of {n_feeds} feeds, last {MAX_AGE_H} hours.",
             "These are headlines, not checked facts: open the link and confirm before writing a script.", ""]
    if failed:
        lines += [f"Feeds that failed: {', '.join(failed)}", ""]
    if not ideas:
        lines.append("No fresh stories matched AiLeap's subjects today.")
    for i, r in enumerate(ideas, 1):
        also = f"; also {', '.join(r['also'])}" if r["also"] else ""
        lines.append(f"{i}. **{r['title']}** — {r['source']}{also} · {', '.join(r['subjects'])} · "
                     f"{r['age_h']:.0f} h old · score {r['score']}  \n   <{r['link']}>")
    return "\n".join(lines) + "\n"


def render_telegram(date: str, ideas: list[dict]) -> str:
    if not ideas:
        return f"💡 AiLeap topic ideas {date}: no fresh matching stories today."
    lines = [f"💡 AiLeap fresh topic ideas {date} (headlines, check before writing):"]
    for i, r in enumerate(ideas, 1):
        lines.append(f"{i}. {r['title']} — {r['source']}\n{r['link']}")
    lines.append("To use one: add a script to autopilot/queue/ (see AUTONOMY.md).")
    return "\n".join(lines)


def secret_scan_ok(path: Path) -> bool:
    """Run the same scanner as the commit step (gitleaks) on this file alone, if it is installed."""
    import shutil
    if not shutil.which("gitleaks"):
        return True
    r = subprocess.run(["gitleaks", "detect", "--no-git", "--source", str(path), "--redact", "--no-banner", "--exit-code", "1"],
                       capture_output=True)
    return r.returncode == 0


def main(argv: list[str], fetcher=fetch, now: dt.datetime | None = None) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[0]):
        print(__doc__)
        return 2
    date = args[0]
    root = Path(os.environ.get("AILEAP_ROOT") or CODE)
    out = root / "company/ideas" / f"{date}.md"
    if out.exists() and "--force" not in argv:
        # runs come every 2 hours; the ideas list is made and sent once a day
        print(f"topics: {out.relative_to(root)} already made today, skipping")
        return 0
    cfg = load_config()
    stories, failed = collect(cfg, fetcher)
    ideas = rank(stories, cfg, now or dt.datetime.now(dt.timezone.utc), already_sent(root, date))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_md(date, ideas[:SAVE_N], failed, len(cfg["feeds"])))
    if not secret_scan_ok(out):
        # never let feed text block the run's commit: drop the file, say so
        out.write_text(f"# Fresh topic ideas — {date}\n\nToday's list was dropped: the secret scanner flagged feed text.\n")
        ideas = []
    # feed text is untrusted: log only a count, never the headlines themselves
    print(f"topics: {len(ideas[:SAVE_N])} ideas saved to {out.relative_to(root)}; {len(failed)} feed(s) failed")
    if "--no-send" not in argv and os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"):
        subprocess.run([sys.executable, str(CODE / "company/tools/telegram.py"), "send",
                        render_telegram(date, ideas[:SEND_N])], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
