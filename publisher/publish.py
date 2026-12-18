#!/usr/bin/env python3
"""AiLeap Publisher (runs on the publisher machine every 10 minutes via systemd).

git pull -> recover interrupted jobs -> publish what is ready (YouTube first, then X)
-> write records -> commit + push. One Chrome profile at a time, stopped afterwards.

    python3 -m publisher.publish            # one tick
    python3 -m publisher.publish --check    # list pending jobs + check both sign-ins, publish nothing
"""
from __future__ import annotations

import asyncio
import datetime as dt
import fcntl
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "company/tools"))
from pipeline import chrome, post_x, upload  # noqa: E402
from publisher import records  # noqa: E402
import telegram  # noqa: E402

ROOT = Path(os.environ.get("AILEAP_ROOT") or REPO)
WORK = Path(os.environ.get("AILEAP_WORK", "/opt/aileap-publisher/work"))
YT_PORT = int(os.environ.get("AILEAP_YT_PORT", "9333"))
X_PORT = int(os.environ.get("AILEAP_X_PORT", "9335"))
HANDLE = "AiLeapPro"
BLOCK_WORDS = ["not_signed_in", "sign in", "verify it's you", "verify it’s you", "upload limit", "limit reached",
               "locked", "suspended", "unusual activity", "strike", "refused the post", "wrong_account"]


def allowed_platforms() -> set[str]:
    """AILEAP_PLATFORMS=youtube on the VPS (X logins from it are refused); default both."""
    raw = os.environ.get("AILEAP_PLATFORMS", "youtube,x")
    return {p.strip() for p in raw.split(",") if p.strip() in ("youtube", "x")}


def classify(error_text: str) -> str:
    t = error_text.lower()
    return "blocked" if any(w in t for w in BLOCK_WORDS) else "failed"


def today() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime("%Y-%m-%d")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def alert(text: str) -> None:
    try:
        telegram.send(f"⚠ AiLeap publisher: {text}")
    except Exception as e:  # never let an alert failure stop publishing
        print(f"alert failed: {e}", file=sys.stderr)


def download(url: str) -> str:
    if not records.valid_asset(url):
        raise ValueError(f"refusing to download {url!r}")
    WORK.mkdir(parents=True, exist_ok=True)
    dest = WORK / Path(url).name
    if not dest.exists():
        urllib.request.urlretrieve(url, dest)
    return str(dest)


async def page_for(p, port: int):
    browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
    page = await browser.contexts[0].new_page()
    await page.set_viewport_size({"width": 1400, "height": 900})
    return page


async def youtube_signed_in(page) -> bool:
    await page.goto(f"https://studio.youtube.com/channel/{upload.CHANNEL}")
    await page.wait_for_timeout(5000)
    return "accounts.google.com" not in page.url


async def x_account(page) -> str:
    await page.goto("https://x.com/home")
    await page.wait_for_timeout(5000)
    if "login" in page.url or "i/flow" in page.url:
        return ""
    btn = page.locator("[data-testid='SideNav_AccountSwitcher_Button']").first
    try:
        return await btn.inner_text(timeout=15000)
    except Exception:
        return ""


async def post_text(page, text: str) -> str:
    """A native X post (no media). Same flow as post_x.post_one without the file."""
    await page.goto("https://x.com/compose/post")
    await page.wait_for_timeout(4000)
    box = page.locator("[data-testid='tweetTextarea_0']").first
    await box.wait_for(timeout=30000)
    await box.click()
    for i, line in enumerate(text.split("\n")):
        if i:
            await page.keyboard.press("Enter")
        if line:
            await page.keyboard.insert_text(line)
    await page.keyboard.press("Escape")
    btn = page.locator("[data-testid='tweetButton']").first
    await page.wait_for_timeout(1500)
    await btn.click()
    view = page.locator("[data-testid='toast'] a[href*='/status/']").first
    try:
        await view.wait_for(timeout=60000)
        href = await view.get_attribute("href")
        return "https://x.com" + href if href.startswith("/") else href
    except Exception:
        body = (await page.locator("body").inner_text()).lower()
        if "limit" in body or "something went wrong" in body:
            raise RuntimeError("X refused the post (limit or error)")
        return f"https://x.com/{HANDLE}"


async def run_platform(p, platform: str, jobs: list[dict]) -> None:
    port = YT_PORT if platform == "youtube" else X_PORT
    chrome.ensure_chrome(platform, port)
    page = await page_for(p, port)
    try:
        if platform == "youtube":
            if not await youtube_signed_in(page):
                raise_block(platform, "YouTube shows a Google sign-in page")
                return
        else:
            who = await x_account(page)
            if f"@{HANDLE}".lower() not in who.lower():
                raise_block(platform, f"X is not signed in as @{HANDLE} ({who.strip()[:40] or 'login page'})")
                return
        for job in jobs:
            key = job["key"]
            records.start(ROOT, key, platform)
            try:
                if job["kind"] == "youtube":
                    v = {**job["video"], "file": download(job["video"]["asset_url"])}
                    url = await upload.upload_one(page, v)
                    records.finish(ROOT, key, platform, "done", url=url)
                    records.log_csv(ROOT, v, job["date"], url)
                    if v.get("warning"):
                        alert(f"{key}: {v['warning']}")
                elif job["kind"] == "x_video":
                    who = await x_account(page)
                    if f"@{HANDLE}".lower() not in who.lower():
                        raise RuntimeError(f"WRONG_ACCOUNT: {who.strip()[:40]}")
                    v = {**job["video"], "file": download(job["video"]["asset_url"]), "url": job["youtube_url"]}
                    records.finish(ROOT, key, platform, "done", url=await post_x.post_one(page, v))
                else:
                    text = job["post"]["text"]
                    if job["post"].get("quote_url"):
                        text = f"{text}\n\n{job['post']['quote_url']}"
                    records.finish(ROOT, key, platform, "done", url=await post_text(page, text))
                await page.wait_for_timeout(5000)
            except Exception as e:
                msg = f"{e!s:.300}"
                if classify(msg) == "blocked":
                    records.finish(ROOT, key, platform, "needs_check", error=msg)
                    raise_block(platform, msg)
                    return
                records.finish(ROOT, key, platform, "failed", error=msg)
    finally:
        await page.close()
        chrome.stop_chrome(port)


def raise_block(platform: str, reason: str) -> None:
    if records.block(ROOT, platform, reason):
        alert(f"{platform} stopped: {reason}. Fix it, then reply 'resume {platform}'.")


def commit_and_push() -> None:
    git("add", "company/published", "uploads.csv")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return
    git("commit", "-qm", f"publisher: {dt.datetime.now():%Y-%m-%d %H:%M}")
    for _ in range(3):
        if git("pull", "-q", "--rebase").returncode == 0 and git("push", "-q").returncode == 0:
            return
    alert("could not push publish records; will retry next tick")


async def tick(check_only: bool) -> None:
    from playwright.async_api import async_playwright
    pull = git("pull", "-q", "--rebase")
    if pull.returncode != 0:
        alert(f"git pull failed: {pull.stderr[:200]}")
        return
    for key, platform in records.recover(ROOT):
        alert(f"{key} on {platform} was interrupted mid-upload. Check the channel; it will not be retried.")
    allowed = allowed_platforms()
    jobs = [j for j in records.pending(ROOT, today()) if ("youtube" if j["kind"] == "youtube" else "x") in allowed]
    print(f"{len(jobs)} pending: " + ", ".join(f"{j['kind']}:{j['key']}" for j in jobs))
    if not jobs and not check_only:
        commit_and_push()
        return
    async with async_playwright() as p:
        if check_only:
            for platform, port in (("youtube", YT_PORT), ("x", X_PORT)):
                chrome.ensure_chrome(platform, port)
                page = await page_for(p, port)
                ok = await youtube_signed_in(page) if platform == "youtube" else await x_account(page)
                print(f"{platform}: {ok!r}")
                await page.close()
                chrome.stop_chrome(port)
            return
        allowed = allowed_platforms()
        yt = [j for j in jobs if j["kind"] == "youtube"]
        if yt and "youtube" in allowed:
            await run_platform(p, "youtube", yt)
        x_jobs = [j for j in records.pending(ROOT, today()) if j["kind"] in ("x_video", "x_post")]
        if x_jobs and "x" in allowed:
            await run_platform(p, "x", x_jobs)
    commit_and_push()


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    with open(WORK / ".lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another tick is running")
            return
        asyncio.run(tick("--check" in sys.argv))


if __name__ == "__main__":
    main()
