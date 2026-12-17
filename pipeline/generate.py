#!/usr/bin/env python3
"""Render AiLeap videos with MoneyPrinterTurbo's CLI.

Usage:
    python3 generate.py daily/2026-12-06/plan.json

plan.json is written by the daily Claude task. Shape:
{
  "videos": [
    {
      "slug": "ai-agents-short",
      "format": "short" | "long",          # short = 9:16 Short, long = 16:9 ~1-min video
      "script": "Full narration text...",
      "terms": ["robot", "laptop coding", "city night"],   # stock footage search terms
      "title": "...", "description": "...", "tags": ["..."]
    }
  ]
}

For each video it runs cli.py, copies the final mp4 to
daily/<date>/videos/<slug>.mp4 and writes the result back into plan.json
("file" and "status" fields), so the upload step knows what to post.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

MPT = Path.home() / "MONEY PRINTER TURBO"
PY = MPT / ".venv/bin/python"
VOICE = "en-US-AndrewNeural-Male"


def render(video: dict, out_dir: Path, log) -> Path:
    aspect = "9:16" if video["format"] == "short" else "16:9"
    cmd = [
        str(PY), "cli.py",
        "--video-script", video["script"],
        "--video-language", "en-US",
        "--video-source", "pixabay",
        "--video-aspect", aspect,
        "--voice-name", VOICE,
        "--voice-rate", "1.05",
        "--bgm-type", "none",  # bundled songs get Content ID claims
        "--subtitle-position", "two_thirds_bottom" if aspect == "9:16" else "bottom",
        "--video-count", "1",
    ]
    if video.get("terms"):
        cmd += ["--video-terms", ",".join(video["terms"])]
    proc = subprocess.run(cmd, cwd=MPT, capture_output=True, text=True, timeout=1800)
    log.write(f"\n===== {video['slug']} =====\n{proc.stderr[-6000:]}\n{proc.stdout[-3000:]}\n")
    if proc.returncode != 0:
        raise RuntimeError(f"cli.py exited {proc.returncode}")
    out = proc.stdout.strip()
    result = json.loads(out[out.index("{"):])
    finals = result.get("result", {}).get("videos") or []
    if not finals:
        raise RuntimeError(f"no video in result: {out[:500]}")
    dest = out_dir / f"{video['slug']}.mp4"
    fit_under_limit(Path(finals[0]), dest, log)
    return dest


LIMIT_BYTES = 9_500_000  # browser upload tool accepts < 10 MB per file


def fit_under_limit(src: Path, dest: Path, log) -> None:
    """Copy src to dest, re-encoding at a bitrate that keeps it under LIMIT_BYTES."""
    if src.stat().st_size <= LIMIT_BYTES:
        shutil.copy2(src, dest)
        return
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
        capture_output=True, text=True, check=True).stdout.strip())
    audio_k = 96
    video_k = int(LIMIT_BYTES * 8 / 1000 / dur * 0.93) - audio_k
    w, h = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout.strip().split(",")
    portrait = int(h) > int(w)
    scale = "scale=720:1280" if portrait else "scale=1280:720"
    passlog = str(dest.with_suffix(""))
    base = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", scale,
            "-c:v", "libx264", "-preset", "slow", "-b:v", f"{video_k}k", "-passlogfile", passlog]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
    subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{audio_k}k",
                           "-movflags", "+faststart", str(dest)], check=True)
    for f in dest.parent.glob(Path(passlog).name + "*.log*"):
        f.unlink()
    log.write(f"compressed {src.name}: {src.stat().st_size} -> {dest.stat().st_size} bytes, {video_k}k\n")


def main():
    plan_path = Path(sys.argv[1]).resolve()
    plan = json.loads(plan_path.read_text())
    out_dir = plan_path.parent / "videos"
    out_dir.mkdir(exist_ok=True)
    with open(plan_path.parent / "render.log", "a") as log:
        for v in plan["videos"]:
            if v.get("status") in ("rendered", "uploaded"):
                continue
            try:
                v["file"] = str(render(v, out_dir, log))
                v["status"] = "rendered"
            except Exception as e:  # keep going with the other videos
                v["status"] = "render_failed"
                v["error"] = str(e)
            plan_path.write_text(json.dumps(plan, indent=2))
    for v in plan["videos"]:
        print(f"{v['slug']}: {v['status']} {v.get('file', v.get('error', ''))}")


if __name__ == "__main__":
    main()
