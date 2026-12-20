#!/usr/bin/env python3
"""The workflow's Finish step for a production run (agents cannot edit what this writes).

- Videos are attached only if rendered, checked by the Producer ("checked": true with
  "weak_frames": []), and named safely. Each video is judged on its own.
- Live runs use the release tag run-<date>-<HH>; dry runs use dryrun-<date>-<HH>, which
  the publishers never download.
- Anything from a dry or unsuccessful run is held, including the run's native X post, even
  when no plan exists.
- Only a successful live run adds its videos and X post to company/state.json "released";
  the publishers publish nothing that is not released.

    python3 scripts/finish_run.py <date> <HH> --dry|--live --success|--failure
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from publisher.records import fingerprint  # noqa: E402

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
KEEP_DAYS = 4


def gh_upload(tag: str, files: list[str]) -> None:
    if not files:
        return
    if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "--title", tag, "--notes", "AiLeap run videos", *files], check=True)
    else:
        subprocess.run(["gh", "release", "upload", tag, "--clobber", *files], check=True)


def _write(p: Path, data: dict) -> None:
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def finish(root: Path, date: str, hour: str, repo: str, dry: bool, success: bool, upload=gh_upload) -> list[str]:
    root = Path(root)
    live_ok = success and not dry
    released: dict[str, str] = {}

    xp = root / "company/xposts" / f"{date}-{hour}.json"
    if xp.exists():
        post = json.loads(xp.read_text())
        if live_ok and not post.get("hold"):
            released[f"xpost-{date}-{hour}"] = fingerprint(post)
        else:
            post["hold"] = True
            _write(xp, post)

    old_rel = json.loads((root / "company/state.json").read_text()).get("released", {}) if (root / "company/state.json").exists() else {}
    plan_path = root / "daily" / date / hour / "plan.json"
    if plan_path.exists():
        plan = json.loads(plan_path.read_text())
        videos_dir = (plan_path.parent / "videos").resolve()
        tag = f"{'run' if not dry else 'dryrun'}-{date}-{hour}"
        todo, files = [], []
        for v in plan["videos"]:
            slug = v.get("slug", "")
            f = (root / v.get("file", "")) if v.get("file") else None
            ok = (v.get("status") == "rendered" and v.get("checked") is True
                  and v.get("weak_frames") == [] and SLUG_RE.match(slug)
                  and f is not None and not f.is_symlink() and f.suffix == ".mp4" and f.is_file()
                  and f.resolve().parent == videos_dir and f.name == f"{slug}.mp4")
            if ok and f"{date}-{hour}-{slug}" in old_rel:
                continue  # already approved: never replace a released file
            if ok:  # always upload this run's own checked file; never trust a link from the plan
                v.pop("asset_url", None)
                v["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
                todo.append(v)
                files.append(str(f.resolve()))
            elif not ok:
                v["hold"] = True
        upload(tag, files)
        for v, f in zip(todo, files):
            v["asset_url"] = f"https://github.com/{repo}/releases/download/{tag}/{Path(f).name}"
        for v in plan["videos"]:
            if not live_ok:
                v["hold"] = True
            elif (not v.get("hold") and v.get("sha256") and f"{date}-{hour}-{v['slug']}" not in old_rel
                  and v.get("asset_url", "").split("/download/")[-1].startswith("run-")):
                released[f"{date}-{hour}-{v['slug']}"] = fingerprint(v)
        _write(plan_path, plan)

    state_path = root / "company/state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    cutoff = (dt.date.fromisoformat(date) - dt.timedelta(days=KEEP_DAYS)).isoformat()
    old = state.get("released", {})
    old = old if isinstance(old, dict) else {}
    keep = {k: h for k, h in old.items() if k.removeprefix("xpost-")[:10] >= cutoff}
    keep.update(released)
    state["released"] = keep
    _write(state_path, state)
    return list(released)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    out = finish(Path(os.environ.get("AILEAP_ROOT", ".")), args[0], args[1], os.environ["GITHUB_REPOSITORY"],
                 dry="--dry" in sys.argv, success="--success" in sys.argv)
    print("released:", ", ".join(out) or "nothing")
