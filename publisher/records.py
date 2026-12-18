"""Publish bookkeeping: the guard against ever uploading or posting anything twice.

Writers (one per file, so pushes never conflict):
- company/published/<key>.json, _status.youtube.json, uploads.csv  -> the YouTube publisher (VPS)
- company/published/<key>.x.json, _status.x.json                     -> the X publisher (owner's Mac)
- company/state.json ("released", "resumes", "telegram_offset")      -> GitHub runs only (agents denied)

A video or native post publishes only if its key is in state.json "released" (written by the
workflow's Finish step after a successful, non-dry run), its asset is a real run-* release
MP4, and it is not held.

Record states: uploading -> done | failed | waiting | needs_check.
- failed: before hand-off; retried up to MAX_ATTEMPTS.
- waiting: stopped by a platform block before hand-off; retried after the owner resumes,
  without using an attempt.
- needs_check: the platform may already have it (interrupted, or failed after hand-off);
  never retried automatically.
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
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,100}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
ASSET_RE = re.compile(r"^https://github\.com/gaurav281290/aileap-company/releases/download/"
                      r"run-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}/[a-z0-9][a-z0-9-]{0,80}\.mp4$")
TZ = dt.timezone(dt.timedelta(hours=7))


def valid_key(key: str) -> bool:
    return bool(KEY_RE.match(key or ""))


def valid_asset(url: str) -> bool:
    return bool(ASSET_RE.match(url or ""))


BOOKKEEPING = {"status", "hold", "error", "url", "file", "sheet", "checked", "warning", "x_status", "x_url", "x_error"}


def fingerprint(item: dict) -> str:
    """What a release approves: everything about a video or post except bookkeeping fields,
    so any field added later is covered by default."""
    import hashlib
    data = {k: val for k, val in item.items() if k not in BOOKKEEPING and not k.startswith("_")}
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _released(root: Path) -> dict:
    rel = _state(root).get("released", {})
    return rel if isinstance(rel, dict) else {}


def video_key(date: str, hour: str, slug: str) -> str:
    return f"{date}-{hour}-{slug}"


def _pub(root: Path) -> Path:
    return Path(root) / "company/published"


def _path(root: Path, key: str, platform: str = "youtube") -> Path:
    if not valid_key(key):
        raise ValueError(f"bad record key {key!r}")
    return _pub(root) / (f"{key}.x.json" if platform == "x" else f"{key}.json")


def _now() -> str:
    return dt.datetime.now(TZ).isoformat(timespec="seconds")


def _state(root: Path) -> dict:
    p = Path(root) / "company/state.json"
    return json.loads(p.read_text()) if p.exists() else {}


def load(root: Path, key: str) -> dict:
    rec = {}
    for platform in ("youtube", "x"):
        p = _path(root, key, platform)
        if p.exists():
            data = json.loads(p.read_text()).get(platform)
            if data:
                rec[platform] = data
    return rec


def _save(root: Path, key: str, platform: str, data: dict) -> None:
    _pub(root).mkdir(parents=True, exist_ok=True)
    _path(root, key, platform).write_text(json.dumps({platform: data}, indent=1) + "\n")


def start(root: Path, key: str, platform: str) -> None:
    _path(root, key, platform)
    p = load(root, key).get(platform, {})
    p.update(state="uploading", started=_now(), attempts=p.get("attempts", 0) + 1)
    _save(root, key, platform, p)


def finish(root: Path, key: str, platform: str, state: str, url: str | None = None, error: str | None = None) -> None:
    p = load(root, key).get(platform, {})
    p.update(state=state, finished=_now())
    if state == "waiting":  # a platform block is not the job's fault: give the attempt back
        p["attempts"] = max(0, p.get("attempts", 1) - 1)
    if url:
        p["url"] = url
    if error:
        p["error"] = error[:500]
    _save(root, key, platform, p)


def recover(root: Path, platforms: set[str]) -> list[tuple[str, str]]:
    """Jobs this machine left in 'uploading' (it was killed): mark needs_check, return them."""
    found = []
    for f in sorted(_pub(root).glob("*.json")):
        if f.name.startswith("_"):
            continue
        platform = "x" if f.name.endswith(".x.json") else "youtube"
        if platform not in platforms:
            continue
        key = f.name[: -len(".x.json")] if platform == "x" else f.stem
        p = json.loads(f.read_text()).get(platform, {})
        if p.get("state") == "uploading":
            p["state"] = "needs_check"
            _save(root, key, platform, p)
            found.append((key, platform))
    return found


def _status_path(root: Path, platform: str) -> Path:
    return _pub(root) / f"_status.{platform}.json"


def block(root: Path, platform: str, reason: str) -> bool:
    """Stop a platform until the owner replies 'resume <platform>'. True if newly blocked."""
    p = _status_path(root, platform)
    if p.exists():
        return False
    _pub(root).mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"blocked": reason[:300], "at": _now()}) + "\n")
    return True


def is_blocked(root: Path, platform: str) -> bool:
    """Blocked unless the owner's resume (recorded by the GitHub run) is newer than the block.
    A cleared block's file is removed (only by the platform's own machine)."""
    p = _status_path(root, platform)
    if not p.exists():
        return False
    at = json.loads(p.read_text()).get("at", "")
    resumed = _state(root).get("resumes", {}).get(platform, "")
    if resumed and resumed > at:
        p.unlink()
        return False
    return True


def _csv_keys(root: Path) -> set[str]:
    p = Path(root) / "uploads.csv"
    if not p.exists():
        return set()
    with p.open() as f:
        return {row[1] for row in csv.reader(f) if len(row) > 1}


def log_csv(root: Path, key: str, video: dict, date: str, url: str) -> None:
    with (Path(root) / "uploads.csv").open("a", newline="") as f:
        csv.writer(f).writerow([date, key, video.get("format", ""), video.get("title", ""), url])


def _can_try(p: dict) -> bool:
    if not p or p.get("state") == "waiting":
        return True
    return p.get("state") == "failed" and p.get("attempts", 0) < MAX_ATTEMPTS


def pending(root: Path, today: str, platforms=frozenset({"youtube", "x"})) -> list[dict]:
    root = Path(root)
    released = _released(root)
    yt_ok = "youtube" in platforms and not is_blocked(root, "youtube")
    x_ok = "x" in platforms and not is_blocked(root, "x")
    first = (dt.date.fromisoformat(today) - dt.timedelta(days=WINDOW_DAYS - 1)).isoformat()
    done_csv = _csv_keys(root)
    jobs = []
    for plan_path in sorted(root.glob("daily/*/*/plan.json")):
        date, hour = plan_path.parent.parent.name, plan_path.parent.name
        if not (first <= date <= today):
            continue
        for v in json.loads(plan_path.read_text()).get("videos", []):
            slug = v.get("slug", "")
            if v.get("status") != "rendered" or v.get("hold") or not SLUG_RE.match(slug):
                continue
            key = video_key(date, hour, slug)
            if (released.get(key) != fingerprint(v) or not valid_asset(v.get("asset_url", ""))
                    or not re.fullmatch(r"[0-9a-f]{64}", v.get("sha256", ""))):
                continue
            rec = load(root, key)
            yt = rec.get("youtube", {})
            if yt.get("state") == "done":
                if x_ok and _can_try(rec.get("x", {})):
                    jobs.append({"kind": "x_video", "key": key, "video": v, "plan": str(plan_path),
                                 "date": date, "youtube_url": yt.get("url")})
            elif yt_ok and key not in done_csv and _can_try(yt):
                jobs.append({"kind": "youtube", "key": key, "video": v, "plan": str(plan_path), "date": date})
    if not x_ok:
        return jobs
    posted: dict[str, int] = {}
    for f in sorted(_pub(root).glob("xpost-*.x.json")):
        if json.loads(f.read_text()).get("x", {}).get("state") in ("done", "uploading", "needs_check"):
            d = f.name[len("xpost-"):len("xpost-") + 10]
            posted[d] = posted.get(d, 0) + 1
    for f in sorted(root.glob("company/xposts/*.json")):
        date, key = f.stem[:10], f"xpost-{f.stem}"
        if not (first <= date <= today) or not valid_key(key) or key not in released:
            continue
        post = json.loads(f.read_text())
        if released.get(key) != fingerprint(post):
            continue
        if post.get("status") != "ready" or post.get("hold") or not _can_try(load(root, key).get("x", {})):
            continue
        if posted.get(date, 0) >= MAX_X_POSTS_PER_DAY:
            continue
        posted[date] = posted.get(date, 0) + 1
        jobs.append({"kind": "x_post", "key": key, "post": post, "date": date})
    return jobs
