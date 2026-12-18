#!/usr/bin/env python3
"""Cross-post uploaded AiLeap videos to the X profile @AiLeapPro, through the
AiLeap Chrome profile (pipeline/yt_chrome.sh, port 9333; signed in to X once).

Usage:
    .venv/bin/python pipeline/post_x.py daily/<date>/<HH>/plan.json

For each video with status "uploaded" (YouTube done) and no "x_status": "posted",
it posts the video file natively on X with a short caption + the YouTube link,
then records x_status / x_url in plan.json. Failures are recorded as x_status
"failed" with a screenshot path, and never touch the YouTube status.
"""
import asyncio
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from playwright.async_api import async_playwright, Page

import os
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline.paths import ROOT  # noqa: E402
from pipeline import chrome  # noqa: E402
PORT = int(os.environ.get("AILEAP_X_PORT", "9333"))
CDP = f"http://127.0.0.1:{PORT}"
HANDLE = "AiLeapPro"
SHOTS = ROOT / "logs" / "x-shots"


def caption(v: dict) -> str:
    """Title + YouTube link + up to 3 hashtags, within X's 280-char limit (links count as 23)."""
    tags = re.findall(r"#\w+", v.get("description", ""))
    tags = [t for t in tags if t.lower() != "#shorts"][:3] or ["#AI", "#Tech"]
    url = v.get("url", "")
    head = v["title"].strip()
    tail = " ".join(tags)
    budget = 280 - 23 - len(tail) - 4
    if len(head) > budget:
        head = head[: budget - 1].rstrip() + "…"
    return f"{head}\n\n{url}\n{tail}" if url else f"{head}\n\n{tail}"


async def post_one(page: Page, v: dict) -> str:
    await page.goto("https://x.com/compose/post")
    await page.wait_for_timeout(4000)
    if "login" in page.url or "i/flow" in page.url:
        raise RuntimeError("NOT_SIGNED_IN: sign in to X in the AiLeap Chrome window")
    box = page.locator("[data-testid='tweetTextarea_0']").first
    await box.wait_for(timeout=30000)
    await page.locator("input[data-testid='fileInput']").first.set_input_files(v["file"])
    await box.click()
    for i, line in enumerate(caption(v).split("\n")):
        if i:
            await page.keyboard.press("Enter")
        if line:
            await page.keyboard.insert_text(line)
    # wait for the video to finish uploading/processing: the Post button becomes enabled
    btn = page.locator("[data-testid='tweetButton']").first
    for _ in range(120):  # up to 10 min
        if await btn.is_enabled() and await btn.get_attribute("aria-disabled") != "true":
            break
        await page.wait_for_timeout(5000)
    else:
        raise RuntimeError("video never finished processing on X")
    await page.wait_for_timeout(1500)
    v["_handed_off"] = True  # from here on X may have posted it: never retry blindly
    await btn.click()
    # confirmation toast with a "View" link to the new post
    view = page.locator("[data-testid='toast'] a[href*='/status/']").first
    try:
        await view.wait_for(timeout=60000)
        href = await view.get_attribute("href")
        return "https://x.com" + href if href.startswith("/") else href
    except Exception:
        body = (await page.locator("body").inner_text()).lower()
        if "limit" in body or "something went wrong" in body:
            raise RuntimeError("X refused the post (limit or error)")
        return f"https://x.com/{HANDLE}"  # posted, but link not captured


async def run(plan_path: Path) -> None:
    plan = json.loads(plan_path.read_text())
    todo = [v for v in plan["videos"]
            if v.get("status") == "uploaded" and v.get("file") and v.get("x_status") != "posted"]
    if not todo:
        print("nothing to post on X")
        return
    chrome.ensure_chrome("x", PORT)
    SHOTS.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP)
        page = await browser.contexts[0].new_page()
        await page.set_viewport_size({"width": 1300, "height": 900})
        try:
            for v in todo:
                try:
                    v["x_url"] = await post_one(page, v)
                    v["x_status"] = "posted"
                    v.pop("x_error", None)
                except Exception as e:
                    shot = SHOTS / f"{v.get('slug', 'video')}-{dt.datetime.now():%H%M%S}.png"
                    await page.screenshot(path=str(shot))
                    v["x_status"] = "failed"
                    v["x_error"] = f"{e!s:.300} (screenshot {shot})"
                    if str(e).startswith("NOT_SIGNED_IN"):
                        plan_path.write_text(json.dumps(plan, indent=2))
                        break
                plan_path.write_text(json.dumps(plan, indent=2))
                await page.wait_for_timeout(5000)
        finally:
            await page.close()
    for v in plan["videos"]:
        print(f"{v.get('slug')}: X {v.get('x_status', '-')} {v.get('x_url', v.get('x_error', ''))}")


if __name__ == "__main__":
    asyncio.run(run(Path(sys.argv[1]).resolve()))
