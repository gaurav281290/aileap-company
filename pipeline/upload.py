#!/usr/bin/env python3
"""Upload rendered AiLeap videos to YouTube Studio through the dedicated
AiLeap Chrome profile (pipeline/yt_chrome.sh, debugging port 9333).

Usage:
    .venv/bin/python pipeline/upload.py daily/2026-12-06/plan.json
    .venv/bin/python pipeline/upload.py --file x.mp4 --title "..." --description "..." --tags "a,b"

For each video in plan.json with status "rendered" it uploads, fills title,
description, tags, "not made for kids", AI-use = No, sets visibility Public
(or schedules it when the video has "publish_at": "YYYY-MM-DDTHH:MM"), records
the video URL, sets status "uploaded" and appends to uploads.csv.
"""
import argparse
import asyncio
import csv
import datetime as dt
import json
import subprocess
import urllib.request
from pathlib import Path

from playwright.async_api import async_playwright, Page

import os
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline.paths import ROOT  # noqa: E402
from pipeline import chrome  # noqa: E402
CHANNEL = "UCYNwv3j8-jzAhFNqMPh6IZg"
PORT = int(os.environ.get("AILEAP_YT_PORT", "9333"))
CDP = f"http://127.0.0.1:{PORT}"
SHOTS = ROOT / "logs" / "upload-shots"


async def type_into(page: Page, box, text: str):
    await box.click()
    await page.keyboard.press("ControlOrMeta+A")
    await page.keyboard.press("Backspace")
    for i, line in enumerate(text.split("\n")):
        if i:
            await page.keyboard.press("Shift+Enter")
        if line:
            await page.keyboard.insert_text(line)


BLOCKING_SCREENS = ["Verify it's you", "Verify it’s you", "Daily upload limit reached", "Sign in"]


def blocking_screen(text: str):
    """A Google/YouTube screen that stops uploads (needs the owner), or None."""
    return next((s for s in BLOCKING_SCREENS if s.lower() in text.lower()), None)


CONFIRMATIONS = ["Video published", "Video processing", "Video scheduled"]


def publish_confirmed(text: str) -> bool:
    return any(c.lower() in text.lower() for c in CONFIRMATIONS)


def video_id(url: str) -> str:
    return url.rstrip("/").split("/")[-1].split("?v=")[-1].split("&")[0]


async def _confirmation(page: Page, seconds: int = 30) -> bool:
    for _ in range(seconds // 3):
        if publish_confirmed(await page.locator("body").inner_text()):
            return True
        await page.wait_for_timeout(3000)
    return False


def is_live(url: str) -> bool:
    """True if anyone can open the video (YouTube's public oEmbed answers only for those)."""
    watch = f"https://www.youtube.com/watch?v={video_id(url)}"
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?format=json&url={watch}", timeout=20) as r:
            return r.status == 200
    except OSError:
        return False


async def finish_draft(page: Page, url: str, public: bool = True) -> bool:
    """Open a draft's upload dialog, go to Visibility, publish, and confirm."""
    await page.goto(f"https://studio.youtube.com/video/{video_id(url)}/edit")
    await page.wait_for_timeout(8000)
    draft = page.get_by_role("button", name="Edit draft")
    if not await draft.count():
        if public:  # no draft button: published already, or the page did not load
            return is_live(url)
        return "draft state" not in (await page.locator("body").inner_text()).lower()
    await draft.first.click()
    await page.wait_for_timeout(5000)
    for _ in range(3):
        nb = page.locator("#next-button")
        if await nb.is_visible():
            await nb.click()
            await page.wait_for_timeout(2000)
    if public:
        await page.locator("tp-yt-paper-radio-button[name='PUBLIC']").click()
        await page.wait_for_timeout(1500)
    await page.locator("#done-button").click()
    return await _confirmation(page)


async def upload_one(page: Page, v: dict) -> str:
    await page.goto(f"https://studio.youtube.com/channel/{CHANNEL}/videos/upload?d=ud")
    await page.wait_for_timeout(5000)
    for t in ("Continue", "Got it", "Dismiss"):
        b = page.get_by_role("button", name=t).filter(visible=True)
        if await b.count():
            await b.first.click()
            await page.wait_for_timeout(500)
    screen = blocking_screen(await page.locator("body").inner_text())
    if screen:  # stop before handing over the file
        raise RuntimeError(f"NOT_SIGNED_IN: YouTube shows '{screen}'")
    await page.locator("input[type=file]").first.set_input_files(v["file"])
    v["_handed_off"] = True  # from here on YouTube may have the video: never retry blindly

    title_box = page.locator("#title-textarea #textbox")
    try:
        await title_box.wait_for(timeout=60000)
    except Exception:
        body = (await page.locator("body").inner_text()).lower()
        if "limit" in body:
            raise RuntimeError("UPLOAD_LIMIT: YouTube says the upload limit is reached")
        raise
    await page.wait_for_timeout(2000)
    await type_into(page, title_box, v["title"][:100])
    await type_into(page, page.locator("#description-textarea #textbox"), v["description"][:4900])

    await page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK']").click()
    await page.locator("#toggle-button").filter(visible=True).first.click()  # Show more
    await page.wait_for_timeout(1000)

    # AI use question: answer "No" (stock footage + narration; no realistic altered people/events)
    ai_no = page.get_by_role("radio", name="No", exact=True)
    if await ai_no.count():
        await ai_no.first.scroll_into_view_if_needed()
        await ai_no.first.click()
    else:
        alt = page.get_by_role("radio", name="No, AI wasn’t used")
        if await alt.count():
            await alt.first.click()

    tags = v.get("tags") or []
    if tags:
        tag_input = page.get_by_role("textbox", name="Tags")
        await tag_input.scroll_into_view_if_needed()
        await tag_input.click()
        await page.keyboard.insert_text(",".join(t.replace(",", " ") for t in tags)[:480] + ",")

    for _ in range(3):
        await page.locator("#next-button").click()
        await page.wait_for_timeout(1500)

    if v.get("publish_at"):
        when = dt.datetime.fromisoformat(v["publish_at"])
        await page.locator("#second-container-expand-button, #schedule-radio-button").first.click()
        await page.wait_for_timeout(800)
        await page.locator("#datepicker-trigger").click()
        date_in = page.locator("ytcp-date-picker input").filter(visible=True).first
        await date_in.fill(when.strftime("%b %-d, %Y"))
        await page.keyboard.press("Enter")
        time_in = page.locator("#time-of-day-container input").first
        await time_in.fill(when.strftime("%-I:%M %p"))
        await page.keyboard.press("Enter")
    else:
        await page.locator("tp-yt-paper-radio-button[name='PUBLIC']").click()

    # the video's own link (not the help-center links, which also contain "youtube")
    link = page.locator(
        "ytcp-uploads-dialog a[href*='youtu.be/'], ytcp-uploads-dialog a[href*='/shorts/'], "
        "ytcp-uploads-dialog a[href*='watch?v=']").first
    await link.wait_for(state="attached", timeout=120000)
    url = (await link.get_attribute("href")) or (await link.inner_text())

    # report Content ID claims found by the checks step (e.g. music)
    status_text = await page.locator("ytcp-uploads-dialog").inner_text()
    if "Claimed content found" in status_text or "Copyright claim" in status_text:
        v["warning"] = "YouTube found claimed (copyrighted) content in this video"

    # wait until upload finished so Publish/Save is enabled, then click it
    done = page.locator("#done-button")
    for _ in range(180):  # up to 15 min
        if await done.get_attribute("aria-disabled") == "false":
            break
        await page.wait_for_timeout(5000)
    await done.click()
    if not await _confirmation(page):
        # The click did not publish (seen on the VPS): finish the draft the reliable way.
        if not await finish_draft(page, url.strip(), public=not v.get("publish_at")):
            raise RuntimeError(f"NOT_PUBLISHED: {url.strip()} stayed a draft")
    try:  # "Video processing" / "Video published" dialog
        await page.get_by_role("button", name="Close", exact=True).filter(visible=True).first.click(timeout=8000)
    except Exception:
        pass
    return url.strip()


async def run(videos: list[dict], on_done) -> None:
    chrome.ensure_chrome("youtube", PORT)
    SHOTS.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = await ctx.new_page()
        await page.set_viewport_size({"width": 1400, "height": 900})
        try:
            for v in videos:
                try:
                    v["url"] = await upload_one(page, v)
                    v["status"] = "uploaded"
                    v.pop("error", None)
                except Exception as e:
                    shot = SHOTS / f"{v.get('slug', 'video')}-{dt.datetime.now():%H%M%S}.png"
                    await page.screenshot(path=str(shot))
                    v["status"] = "upload_failed"
                    v["error"] = f"{e!s:.300} (screenshot {shot})"
                on_done(v)
        finally:
            await page.close()


def log_csv(date: str, v: dict) -> None:
    path = ROOT / "uploads.csv"
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "slug", "format", "title", "url"])
        w.writerow([date, v.get("slug", ""), v.get("format", ""), v["title"], v["url"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--file"); ap.add_argument("--title"); ap.add_argument("--description", default="")
    ap.add_argument("--tags", default=""); ap.add_argument("--publish-at")
    a = ap.parse_args()
    today = dt.date.today().isoformat()

    if a.plan:
        plan_path = Path(a.plan).resolve()
        plan = json.loads(plan_path.read_text())
        todo = [v for v in plan["videos"] if v.get("status") in ("rendered", "upload_failed") and v.get("file")]

        def save(v):
            plan_path.write_text(json.dumps(plan, indent=2))
            if v["status"] == "uploaded":
                log_csv(plan.get("date", today), v)
        asyncio.run(run(todo, save))
        for v in plan["videos"]:
            print(f"{v.get('slug')}: {v.get('status')} {v.get('url', v.get('error', ''))}")
    else:
        v = {"slug": Path(a.file).stem, "file": str(Path(a.file).resolve()), "title": a.title,
             "description": a.description, "tags": [t.strip() for t in a.tags.split(",") if t.strip()],
             "publish_at": a.publish_at}
        def save(v):
            if v["status"] == "uploaded":
                log_csv(today, v)
        asyncio.run(run([v], save))
        print(v.get("status"), v.get("url", v.get("error", "")))


if __name__ == "__main__":
    main()
