#!/usr/bin/env python3
"""Attach a run's rendered MP4s to a GitHub Release and record where the publisher
can download them. Run by the workflow after the Manager finishes.

    python3 scripts/attach_videos.py daily/<date>/<HH>/plan.json run-<date>-<HH> [--hold]

For each video with status "rendered" and no asset_url: upload the MP4, set
"asset_url", make "file"/"sheet" repo-relative, and set "hold": true with --hold
(dry runs: the publisher skips held videos).
"""
import json
import os
import subprocess
import sys
from pathlib import Path


def gh_upload(tag: str, files: list[str]) -> None:
    if not files:
        return
    if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "--title", tag, "--notes", "AiLeap run videos", *files], check=True)
    else:
        subprocess.run(["gh", "release", "upload", tag, "--clobber", *files], check=True)


def _rel(path: str, root: Path) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(root.resolve()))
    except ValueError:
        return path


def attach(plan_path: Path, root: Path, repo: str, tag: str, hold: bool, upload=gh_upload) -> list[str]:
    plan = json.loads(Path(plan_path).read_text())
    todo = [v for v in plan["videos"] if v.get("status") == "rendered" and v.get("file") and not v.get("asset_url")]
    files = [str((root / v["file"]) if not Path(v["file"]).is_absolute() else Path(v["file"])) for v in todo]
    upload(tag, files)
    for v, f in zip(todo, files):
        v["asset_url"] = f"https://github.com/{repo}/releases/download/{tag}/{Path(f).name}"
    for v in plan["videos"]:
        for key in ("file", "sheet"):
            if v.get(key):
                v[key] = _rel(v[key], root)
        if hold and v.get("status") == "rendered":
            v["hold"] = True
    Path(plan_path).write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
    return files


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    root = Path(os.environ.get("AILEAP_ROOT", "."))
    done = attach(Path(args[0]), root, os.environ["GITHUB_REPOSITORY"], args[1], "--hold" in sys.argv)
    print(f"attached {len(done)} video(s)")
