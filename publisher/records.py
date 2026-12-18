"""Publish bookkeeping. The publisher machine is the only writer of
company/published/*.json and uploads.csv (the GitHub runs never touch them), and these
records are the guard against ever uploading or posting anything twice.

Record company/published/<key>.json: {"youtube": {state, url|error, attempts}, "x": {...}}
States: uploading -> done | failed | needs_check. A job left in "uploading" (machine
killed mid-upload) becomes needs_check and is never retried automatically.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
from pathlib import Path

MAX_ATTEMPTS = 2
MAX_X_POSTS_PER_DAY = 5
WINDOW_DAYS = 3
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
ASSET_RE = re.compile(r"^https://github\.com/gaurav281290/aileap-company/releases/download/"
                      r"run-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}/[a-z0-9][a-z0-9-]{0,80}\.mp4$")


def valid_key(key: str) -> bool:
    return bool(KEY_RE.match(key or ""))


def valid_asset(url: str) -> bool:
    return bool(ASSET_RE.match(url or ""))


def _pub(root: Path) -> Path:
    return Path(root) / "company/published"


def _path(root: Path, key: str, platform: str = "youtube") -> Path:
    """YouTube records in <key>.json (written by the VPS), X records in <key>.x.json
    (written by whichever machine posts to X), so the two never edit the same file."""
    if not valid_key(key):
        raise ValueError(f"bad record key {key!r}")
    return _pub(root) / (f"{key}.x.json" if platform == "x" else f"{key}.json")


def load(root: Path, key: str) -> dict:
    rec = {}
    for platform in ("youtube", "x"):
        p = _path(root, key, platform)
        if p.exists():
            rec[platform] = json.loads(p.read_text()).get(platform, {})
    return {k: v for k, v in rec.items() if v}


def _save_platform(root: Path, key: str, platform: str, data: dict) -> None:
    _pub(root).mkdir(parents=True, exist_ok=True)
    _path(root, key, platform).write_text(json.dumps({platform: data}, indent=1) + "\n")


def _now() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")


def start(root: Path, key: str, platform: str) -> None:
    _path(root, key, platform)
    p = load(root, key).get(platform, {})
    p.update(state="uploading", started=_now(), attempts=p.get("attempts", 0) + 1)
    _save_platform(root, key, platform, p)


def finish(root: Path, key: str, platform: str, state: str, url: str | None = None, error: str | None = None) -> None:
    p = load(root, key).get(platform, {})
    p.update(state=state, finished=_now())
    if url:
        p["url"] = url
    if error:
        p["error"] = error[:500]
    _save_platform(root, key, platform, p)


def recover(root: Path) -> list[tuple[str, str]]:
    """Mark jobs interrupted mid-upload as needs_check; return them (alert once)."""
    found = []
    for f in sorted(_pub(root).glob("*.json")):
        if f.name.startswith("_"):
            continue
        key = f.name[:-len(".x.json")] if f.name.endswith(".x.json") else f.stem
        for platform, p in json.loads(f.read_text()).items():
            if isinstance(p, dict) and p.get("state") == "uploading":
                p["state"] = "needs_check"
                _save_platform(root, key, platform, p)
                found.append((key, platform))
    return found


def _status(root: Path) -> dict:
    p = _pub(root) / "_status.json"
    return json.loads(p.read_text()) if p.exists() else {}


def blocked(root: Path) -> dict:
    return _status(root).get("blocked", {})


def block(root: Path, platform: str, reason: str) -> bool:
    """Stop a platform until the owner replies 'resume <platform>'. True if newly blocked."""
    st = _status(root)
    b = st.setdefault("blocked", {})
    if platform in b:
        return False
    b[platform] = f"{reason} ({_now()})"
    (_pub(root) / "_status.json").write_text(json.dumps(st) + "\n")
    return True


def _csv_slugs(root: Path) -> set[str]:
    p = Path(root) / "uploads.csv"
    if not p.exists():
        return set()
    with p.open() as f:
        return {row[1] for row in csv.reader(f) if len(row) > 1}


def log_csv(root: Path, video: dict, date: str, url: str) -> None:
    with (Path(root) / "uploads.csv").open("a", newline="") as f:
        csv.writer(f).writerow([date, video["slug"], video.get("format", ""), video.get("title", ""), url])


def _can_try(p: dict) -> bool:
    if not p:
        return True
    return p.get("state") == "failed" and p.get("attempts", 0) < MAX_ATTEMPTS


def pending(root: Path, today: str) -> list[dict]:
    root = Path(root)
    stop = blocked(root)
    first = (dt.date.fromisoformat(today) - dt.timedelta(days=WINDOW_DAYS - 1)).isoformat()
    csv_done = _csv_slugs(root)
    jobs = []
    for plan_path in sorted(root.glob("daily/*/*/plan.json")):
        date = plan_path.parent.parent.name
        if not (first <= date <= today):
            continue
        for v in json.loads(plan_path.read_text()).get("videos", []):
            if v.get("status") != "rendered" or v.get("hold"):
                continue
            if not valid_key(v.get("slug", "")) or not valid_asset(v.get("asset_url", "")):
                continue
            rec = load(root, v["slug"])
            yt = rec.get("youtube", {})
            if yt.get("state") == "done":
                if "x" not in stop and _can_try(rec.get("x", {})):
                    jobs.append({"kind": "x_video", "key": v["slug"], "video": v, "plan": str(plan_path),
                                 "date": date, "youtube_url": yt.get("url")})
            elif "youtube" not in stop and v["slug"] not in csv_done and _can_try(yt):
                jobs.append({"kind": "youtube", "key": v["slug"], "video": v, "plan": str(plan_path), "date": date})
    posted_today: dict[str, int] = {}
    for f in sorted(root.glob("company/published/xpost-*.x.json")):
        if json.loads(f.read_text()).get("x", {}).get("state") == "done":
            d = f.stem[len("xpost-"):len("xpost-") + 10]
            posted_today[d] = posted_today.get(d, 0) + 1
    for f in sorted(root.glob("company/xposts/*.json")):
        date = f.stem[:10]
        if not (first <= date <= today) or "x" in stop:
            continue
        post = json.loads(f.read_text())
        key = f"xpost-{f.stem}"
        if not valid_key(key):
            continue
        if post.get("status") != "ready" or post.get("hold") or not _can_try(load(root, key).get("x", {})):
            continue
        if posted_today.get(date, 0) >= MAX_X_POSTS_PER_DAY:
            continue
        posted_today[date] = posted_today.get(date, 0) + 1
        jobs.append({"kind": "x_post", "key": key, "post": post, "date": date})
    return jobs
