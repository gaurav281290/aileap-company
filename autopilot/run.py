#!/usr/bin/env python3
"""AiLeap autopilot: one production run with no AI agent.

queue -> plan.json -> render (studio/scripts/make_videos.mjs) -> rule checks -> LOG + report.
The workflow's existing Finish step (scripts/ci_finish.sh -> scripts/finish_run.py) then
attaches the passing videos, releases them (or holds them on a dry run), commits and reports
on Telegram. The publisher machine uploads only what was released.

    python3 autopilot/run.py <date> <HH>                  # normal run (AILEAP_ROOT or repo root)
    python3 autopilot/run.py <date> <HH> --no-render      # plan + checks only (tests)
    python3 autopilot/run.py --status                     # how many scripts are left

Each run takes the next unused Short and the next unused long video from
autopilot/queue/short/ and autopilot/queue/long/ (alphabetical). A script counts as used
once a daily/*/*/plan.json names it in "queue_id" and it was rendered (or failed to render),
so the queue needs no state file.
Exit code 0 when at least one video passed its checks, 1 otherwise (queue empty included).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import clipfilter  # noqa: E402
QUEUE = Path(__file__).resolve().parent / "queue"
FORMATS = ("short", "long")  # every format a queued script can have
# Formats each run makes, in order: AiLeap is Shorts only since 2027-01-02 (one Short per run,
# a run every 2 hours). Set AUTOPILOT_FORMATS=short,long to make a long video too.
MAKE = tuple(f for f in os.environ.get("AUTOPILOT_FORMATS", "short").split(",") if f in FORMATS) or ("short",)
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,50}$")
LIMIT_BYTES = 9_500_000
MIN_BYTES = 500_000
DURATION = {"short": (15.0, 59.0), "long": (30.0, 600.0)}  # seconds
SCENES = {"short": (5, 12), "long": (7, 20)}
LOW_WARNING = 12  # warn when fewer runs than this are left (12 runs = 1 day at one every 2 hours)
RECENT_DAYS = 7  # a stock clip used in any video this recently is not used again


# ---------------------------------------------------------------- queue
ICONS = {"lock", "shield", "phone", "warning", "money", "chat", "bell", "check", "cross", "clock", "wifi",
         "card", "spark", "cloud", "user", "qr", "key", "eye", "home"}  # studio/src/Visuals.tsx


def check_visual(v) -> list[str]:
    """Problems with a scene's animated "visual" (see AUTONOMY.md for the templates)."""
    if not isinstance(v, dict):
        return ["visual must be an object"]
    t = v.get("type")
    strs = lambda x, lo, hi: isinstance(x, list) and lo <= len(x) <= hi and all(isinstance(i, str) and 0 < len(i) <= 40 for i in x)
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    ok = {
        "number": lambda: num(v.get("value")) and 0 <= v["value"] < 1e9,
        "steps": lambda: strs(v.get("items"), 2, 5),
        "checklist": lambda: strs(v.get("items"), 2, 5),
        "growth": lambda: num(v.get("start")) and v["start"] > 0 and num(v.get("rate")) and 0 < v["rate"] <= 50
                          and isinstance(v.get("years"), int) and 1 <= v["years"] <= 50,
        "bars": lambda: isinstance(v.get("items"), list) and 2 <= len(v["items"]) <= 5
                        and all(isinstance(i, dict) and isinstance(i.get("label"), str) and num(i.get("value")) and i["value"] >= 0 for i in v["items"]),
        "compare": lambda: all(isinstance(v.get(k), dict) and isinstance(v[k].get("title"), str) for k in ("left", "right"))
                           and v.get("good") in (None, "left", "right"),
        "icon": lambda: v.get("name") in ICONS and v.get("tone") in (None, "good", "bad", "neutral"),
    }
    if t not in ok:
        return [f"unknown visual type {t!r}"]
    return [] if ok[t]() else [f"visual {t!r} is missing or has wrong fields"]


def validate(item: dict, fmt: str) -> list[str]:
    """Problems with one queued script; empty list = usable."""
    p = []
    if item.get("format") != fmt:
        p.append(f"format is {item.get('format')!r}, folder is {fmt}")
    t = item.get("title", "")
    if not t or len(t) > 100:
        p.append("title missing or over 100 characters")
    if not item.get("hook") or len(item["hook"]) > 60:
        p.append("hook missing or over 60 characters")
    if not item.get("description"):
        p.append("description missing")
    scenes = item.get("scenes") or []
    lo, hi = SCENES[fmt]
    if not lo <= len(scenes) <= hi:
        p.append(f"{len(scenes)} scenes, need {lo}-{hi}")
    for i, s in enumerate(scenes, 1):
        if not (s.get("text") or "").strip():
            p.append(f"scene {i} has no text")
        if "visual" in s:
            p += [f"scene {i}: {x}" for x in check_visual(s["visual"])]
            continue  # animated scenes need no footage queries
        q = s.get("queries")
        if not isinstance(q, list) or not q or not all(isinstance(x, str) and x for x in q):
            p.append(f"scene {i} needs footage queries")
    if not isinstance(item.get("tags", []), list):
        p.append("tags must be a list")
    return p


def used_ids(root: Path) -> set[str]:
    used = set()
    for plan in (root / "daily").glob("*/*/plan.json"):
        try:
            for v in json.loads(plan.read_text()).get("videos", []):
                # used once a render was attempted (rendered, failed or uploaded); a plan that
                # crashed before rendering gives its scripts back to the queue
                if v.get("queue_id") and v.get("status"):
                    used.add(v["queue_id"])
        except (OSError, ValueError):
            continue
    return used


def not_yet(item: dict, now=None) -> bool:
    nb = item.get("not_before")
    if not nb:
        return False
    try:
        when = dt.datetime.fromisoformat(nb)
    except (TypeError, ValueError):
        return True  # unreadable: wait rather than publish early
    now = now or dt.datetime.now(dt.timezone.utc)
    return when > now if when.tzinfo else when > now.replace(tzinfo=None)


def available(root: Path, fmt: str, queue: Path = QUEUE) -> list[tuple[Path, dict]]:
    used = used_ids(root)
    out = []
    for f in sorted((queue / fmt).glob("*.json")):
        qid = f"{fmt}/{f.stem}"
        if qid in used or not ID_RE.match(f.stem):
            continue
        try:
            item = json.loads(f.read_text())
        except ValueError:
            print(f"autopilot: skipping {f.name}: not valid JSON", file=sys.stderr)
            continue
        problems = validate(item, fmt)
        if problems:
            print(f"autopilot: skipping {f.name}: {'; '.join(problems)}", file=sys.stderr)
            continue
        if not_yet(item):
            continue  # a bot-written Short still inside its removal window
        out.append((f, item))
    return out


# The commit's secret scan (gitleaks "generic-api-key") flags one of these words followed by a
# long code, e.g. "...-authenticator-app": "<checksum>" in company/state.json. Internal names
# (slugs) therefore never contain them; titles are unaffected.
SCAN_WORDS = {"authenticator": "login", "auth": "login", "passwords": "pw", "password": "pw",
              "passwd": "pw", "token": "tkn", "secret": "hidden", "credential": "cred", "creds": "cred",
              "access": "acc", "api": "ap", "key": "k"}
SCAN_RE = re.compile("|".join(sorted(SCAN_WORDS, key=len, reverse=True)), re.I)


def safe_name(name: str) -> str:
    return SCAN_RE.sub(lambda m: SCAN_WORDS[m.group(0).lower()], name)


def build_plan(root: Path, date: str, hour: str, queue: Path = QUEUE) -> dict:
    videos = []
    for fmt in MAKE:
        nxt = available(root, fmt, queue)
        if not nxt:
            continue
        f, item = nxt[0]
        short_id = re.sub(r"^\d+-", "", f.stem)[:40].strip("-") or f.stem
        v = {k: item[k] for k in ("title", "hook", "scenes", "description", "tags", "fallbackQueries") if k in item}
        v = {"slug": f"{fmt}-{hour}-{safe_name(short_id)}", "format": fmt, "queue_id": f"{fmt}/{f.stem}", **v}
        v["scenes"] = [{k: s[k] for k in ("text", "queries", "keyword", "visual") if k in s} for s in v["scenes"]]
        videos.append(v)
    return {"date": date, "made_by": "autopilot", "videos": videos}


def recent_clips(root: Path, date: str, skip: Path | None = None, days: int = RECENT_DAYS) -> set[str]:
    """Every stock clip used in daily/<d>/*/plan.json for the `days` days up to and including `date`."""
    day = dt.date.fromisoformat(date)
    keep = {(day - dt.timedelta(days=i)).isoformat() for i in range(days + 1)}
    clips = set()
    for plan in (root / "daily").glob("*/*/plan.json"):
        if plan.parent.parent.name not in keep or (skip and plan.resolve() == skip.resolve()):
            continue
        try:
            for v in json.loads(plan.read_text()).get("videos", []):
                clips.update(s["clip"] for s in v.get("scenes", []) if isinstance(s.get("clip"), str) and s["clip"])
        except (OSError, ValueError, AttributeError):
            continue
    return clips


def set_avoid(v: dict, clips: set[str]) -> None:
    """The renderer skips every clip id listed in any scene's "avoid" (studio/scripts/footage.mjs
    keepClips), so the list is stored once, on the first scene, and replaced each time."""
    for s in v["scenes"]:
        s.pop("avoid", None)
    if clips and v["scenes"]:
        v["scenes"][0]["avoid"] = sorted(clips)


def render_videos(plan_path: Path, root: Path, date: str) -> None:
    """Render the videos one at a time, so the second never reuses the first one's clips.
    Also skipped: clips on the owner's never-use list and clips with unsuitable tags."""
    keys = {k: os.environ.get(f"{k.upper()}_KEY", "") for k in ("pexels", "coverr", "pixabay")}
    cache: dict = {}
    plan = json.loads(plan_path.read_text())
    for v in plan["videos"]:
        if v.get("status") in ("rendered", "uploaded"):
            continue
        plan = json.loads(plan_path.read_text())
        now = next(x for x in plan["videos"] if x["slug"] == v["slug"])
        same_run = {s["clip"] for x in plan["videos"] if x is not now for s in x["scenes"] if s.get("clip")}
        bad = clipfilter.bad_clips(now, keys, cache=cache)
        if bad:
            print(f"autopilot: {now['slug']}: skipping {len(bad)} clips with unsuitable tags")
        banned = same_run | clipfilter.blocked_by_owner() | bad
        recent = recent_clips(root, date, skip=plan_path) - banned
        # fresh clips are preferred, but a scene with no good fresh match may reuse a good recent one
        allowed = clipfilter.recent_to_allow(now, keys, banned, recent, cache=cache)
        if allowed:
            print(f"autopilot: {now['slug']}: reusing {len(allowed)} recent clips where nothing fresh matched")
        set_avoid(now, banned | (recent - allowed))
        plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
        r = subprocess.run(["node", str(CODE / "studio/scripts/make_videos.mjs"), str(plan_path), "--only", v["slug"]])
        if r.returncode != 0:
            print(f"autopilot: renderer exited {r.returncode} for {v['slug']}", file=sys.stderr)


def runs_left(root: Path, queue: Path = QUEUE) -> int:
    return min(len(available(root, fmt, queue)) for fmt in MAKE)


# ---------------------------------------------------------------- checks
def probe(f: Path) -> tuple[float, bool]:
    """(duration seconds, has audio)."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", str(f)],
        capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    kinds = {s.get("codec_type") for s in d.get("streams", [])}
    return float(d["format"]["duration"]), "audio" in kinds and "video" in kinds


def check(v: dict, root: Path, probe=probe) -> list[str]:
    """Rule checks that replace the AI frame check. Sets checked / weak_frames on v."""
    problems: list[str] = []
    weak = [i for i, s in enumerate(v.get("scenes", []), 1) if not s.get("clip") and not s.get("visual")]
    if v.get("status") != "rendered":
        problems.append(f"not rendered ({v.get('error', v.get('status'))})")
    else:
        f = Path(v.get("file", ""))
        f = f if f.is_absolute() else root / f
        if not f.is_file():
            problems.append("video file missing")
        else:
            size = f.stat().st_size
            if not MIN_BYTES <= size <= LIMIT_BYTES:
                problems.append(f"file size {size / 1e6:.1f} MB outside {MIN_BYTES / 1e6}-{LIMIT_BYTES / 1e6} MB")
            try:
                dur, av = probe(f)
                lo, hi = DURATION[v["format"]]
                if not lo <= dur <= hi:
                    problems.append(f"length {dur:.1f}s outside {lo:.0f}-{hi:.0f}s")
                if not av:
                    problems.append("missing audio or video track")
                v["duration_sec"] = round(dur, 1)
            except (subprocess.CalledProcessError, ValueError, KeyError) as e:
                problems.append(f"could not read the video ({e})")
    if weak:
        problems.append(f"no stock clip for scene(s) {', '.join(map(str, weak))}")
    v["weak_frames"] = weak
    v["checked"] = not problems
    v["checked_by"] = "autopilot rules"
    v["check_problems"] = problems
    return problems


def removed_upstream(root: Path, plan: dict, git=subprocess.run) -> set[str]:
    """Bot-written Shorts whose queue file is no longer on GitHub (the owner tapped Remove while the
    run was making it). Checked just before the run finishes. If GitHub can't be checked, every
    bot-written Short is treated as removed: held is safer than published."""
    news = [v["queue_id"] for v in plan.get("videos", []) if "/000-news-" in v.get("queue_id", "")]
    if not news:
        return set()
    if git(["git", "fetch", "-q", "origin", "main"], cwd=root, capture_output=True).returncode != 0:
        return set(news)
    return {q for q in news if git(["git", "cat-file", "-e", f"FETCH_HEAD:autopilot/queue/{q}.json"],
                                   cwd=root, capture_output=True).returncode != 0}


# ---------------------------------------------------------------- run
def now_bkk() -> dt.datetime:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))


def log_row(root: Path, date: str, hour: str, job: str, result: str, links: str) -> None:
    log = root / "company/LOG.md"
    if log.exists():
        with log.open("a") as fh:
            fh.write(f"| {now_bkk():%H:%M} | {date} {hour} production | {job} | autopilot | {result} | {links} |\n")


def telegram(text: str) -> None:
    if os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"):
        subprocess.run([sys.executable, str(CODE / "company/tools/telegram.py"), "send", text], check=False)


def run(root: Path, date: str, hour: str, render: bool = True, queue: Path = QUEUE, probe=probe) -> int:
    run_dir = root / "daily" / date / hour
    plan_path = run_dir / "plan.json"
    if plan_path.exists():
        plan = json.loads(plan_path.read_text())  # resume a re-run of the same hour
        print(f"autopilot: resuming {plan_path}")
    else:
        plan = build_plan(root, date, hour, queue)
        if not plan["videos"]:
            msg = f"⚠ AiLeap autopilot {date} {hour}: the script queue is empty, no video made. Add scripts to autopilot/queue/."
            print(msg)
            log_row(root, date, hour, "pick scripts", "failed: queue empty", "autopilot/queue/")
            telegram(msg)
            return 1
        run_dir.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
    log_row(root, date, hour, "pick scripts", "done: " + ", ".join(v["queue_id"] for v in plan["videos"]),
            f"daily/{date}/{hour}/plan.json")

    if render:
        render_videos(plan_path, root, date)
        plan = json.loads(plan_path.read_text())

    gone = removed_upstream(root, plan)
    passed, held = [], []
    for v in plan["videos"]:
        problems = check(v, root, probe)
        if v.get("queue_id") in gone:
            problems.append("removed by the owner while it was being made")
            v["checked"], v["check_problems"] = False, problems
        (held if problems else passed).append((v, problems))
    plan_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")

    for v, problems in passed + held:
        res = f"passed ({v.get('duration_sec', '?')} s)" if not problems else "held: " + "; ".join(problems)
        log_row(root, date, hour, f"render + check {v['format']}", res, f"daily/{date}/{hour}/videos/")

    left = runs_left(root, queue)
    first = (f"Autopilot run {date} {hour}: {len(passed)} of {len(plan['videos'])} videos passed the checks"
             + (f"; held {', '.join(v['slug'] for v, _ in held)}" if held else "") + ".")
    lines = [first]
    if left < LOW_WARNING:
        lines.append(f"⚠ Script queue low: {left} run(s) left. Add scripts to autopilot/queue/short and /long.")
    else:
        lines.append(f"Script queue: {left} runs left.")
    lines.append("")
    for v, problems in passed + held:
        lines.append(f"- {v['format']}: {v['title']} — " + ("passed" if not problems else "HELD: " + "; ".join(problems)))
    lines += ["", "Made by the autopilot (no AI agent). Checks: rendered, 0.5-9.5 MB, length, audio+video, a stock clip or animation for every scene."]
    reports = root / "company/reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"{date}-{hour}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("RUN RESULT: " + ("complete" if passed else "incomplete — no video passed"))
    return 0 if passed else 1


def main(argv: list[str]) -> int:
    root = Path(os.environ.get("AILEAP_ROOT") or CODE)
    if "--status" in argv:
        for fmt in FORMATS:
            print(f"{fmt}: {len(available(root, fmt))} unused scripts")
        print(f"runs left: {runs_left(root)}")
        return 0
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[0]) or not re.fullmatch(r"\d{2}", args[1]):
        print(__doc__)
        return 2
    return run(root, args[0], args[1], render="--no-render" not in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
