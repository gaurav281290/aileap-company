#!/usr/bin/env python3
"""AiLeap Publisher (runs on the publisher machine every 10 minutes via systemd).

prepare git (commit leftovers, pull) -> recover interrupted jobs -> publish what is ready
-> write records -> commit + push. One Chrome profile at a time, stopped afterwards.

    python3 -m publisher.publish            # one tick
    python3 -m publisher.publish --check    # list pending jobs + check sign-ins, publish nothing
"""
from __future__ import annotations

import asyncio
import datetime as dt
import fcntl
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "company/tools"))
from pipeline import chrome, post_x, upload  # noqa: E402
from publisher import gitsync, records  # noqa: E402
import telegram  # noqa: E402

ROOT = Path(os.environ.get("AILEAP_ROOT") or REPO)
WORK = Path(os.environ.get("AILEAP_WORK", "/opt/aileap-publisher/work"))
YT_PORT = int(os.environ.get("AILEAP_YT_PORT", "9333"))
X_PORT = int(os.environ.get("AILEAP_X_PORT", "9335"))
HANDLE = "AiLeapPro"
OWNED = ["company/published", "uploads.csv"]
BLOCK_WORDS = ["not_signed_in", "sign in", "verify it's you", "verify it’s you", "upload limit", "limit reached",
               "locked", "suspended", "unusual activity", "strike", "refused the post", "wrong_account"]


def allowed_platforms() -> set[str]:
    """AILEAP_PLATFORMS=youtube on the VPS (X logins from it are refused); default both."""
    raw = os.environ.get("AILEAP_PLATFORMS", "youtube,x")
    return {p.strip() for p in raw.split(",") if p.strip() in ("youtube", "x")}


def classify(error_text: str) -> str:
    t = error_text.lower()
    return "blocked" if any(w in t for w in BLOCK_WORDS) else "failed"


def outcome(error_text: str, handed_off: bool) -> str:
    """Record state for a failed job. Once the file was handed to the platform it may exist
    there already, so it is never retried automatically."""
    if handed_off:
        return "needs_check"
    return "waiting" if classify(error_text) == "blocked" else "failed"


def today() -> str:
    return dt.datetime.now(records.TZ).strftime("%Y-%m-%d")


def alert(text: str) -> None:
    try:
        telegram.send(f"⚠ AiLeap publisher: {text}")
    except Exception as e:  # never let an alert failure stop publishing
        print(f"alert failed: {e}", file=sys.stderr)


def download_path(url: str) -> Path:
    tag, name = url.rsplit("/", 2)[-2:]
    return WORK / tag / name


def download(url: str, sha256: str) -> str:
    """Download a release MP4 and refuse it unless it is exactly the approved file."""
    import hashlib
    if not records.valid_asset(url):
        raise ValueError(f"refusing to download {url!r}")
    dest = download_path(url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != sha256:
        dest.unlink()
        raise ValueError("downloaded video does not match the approved file")
    return str(dest)


async def page_for(p, port: int):
    browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
    page = await browser.contexts[0].new_page()
    await page.set_viewport_size({"width": 1400, "height": 900})
    return page


async def youtube_signed_in(page) -> bool:
    await page.goto(f"https://studio.youtube.com/channel/{upload.CHANNEL}")
    await page.wait_for_timeout(5000)
    return "accounts.google.com" not in page.url and "Oops" not in await page.title()


async def x_account(page) -> str:
    await page.goto("https://x.com/home")
    await page.wait_for_timeout(5000)
    if "login" in page.url or "i/flow" in page.url:
        return ""
    try:
        return await page.locator("[data-testid='SideNav_AccountSwitcher_Button']").first.inner_text(timeout=15000)
    except Exception:
        return ""


async def post_text(page, text: str, job: dict) -> str:
    """A native X post (no media)."""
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
    await page.wait_for_timeout(1500)
    job["_handed_off"] = True
    await page.locator("[data-testid='tweetButton']").first.click()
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


class PlatformBlocked(Exception):
    pass


def stop_platform(platform: str, reason: str) -> None:
    if records.block(ROOT, platform, reason):
        alert(f"{platform} stopped: {reason}. Fix it, then reply 'resume {platform}'.")


class Session:
    """One platform's Chrome. restart() gives the next upload a fresh browser: YouTube Studio's
    memory builds up across uploads and would hit the service's memory limit."""

    def __init__(self, p, platform: str, port: int):
        self.p, self.platform, self.port, self.page = p, platform, port, None

    async def open(self):
        chrome.ensure_chrome(self.platform, self.port)
        self.page = await page_for(self.p, self.port)
        return self.page

    async def close(self) -> None:
        try:
            if self.page:
                await asyncio.wait_for(self.page.close(), 15)
        except Exception:  # the tab or Chrome may have crashed already
            pass
        finally:
            self.page = None
            chrome.stop_chrome(self.port)

    async def restart(self):
        await self.close()
        return await self.open()


async def publish_draft(session: Session, error_text: str) -> str:
    """The video uploaded but stayed a draft: publish it from a fresh browser. Its URL, or ''."""
    m = re.match(r"NOT_PUBLISHED: (https://\S+)", error_text)
    if not m:
        return ""
    try:
        return m[1] if await upload.finish_draft(await session.restart(), m[1]) else ""
    except Exception as e:
        print(f"draft retry failed: {e!s:.200}", file=sys.stderr)
        return ""


async def run_one(session: Session, platform: str, job: dict) -> None:
    page = session.page
    key = job["key"]
    v: dict = {}
    records.start(ROOT, key, platform)
    try:
        if job["kind"] == "youtube":
            v = {**job["video"], "file": download(job["video"]["asset_url"], job["video"]["sha256"])}
            try:
                url = await upload.upload_one(page, v)  # sets v["_handed_off"] once the file is given to YouTube
            except RuntimeError as e:
                url = await publish_draft(session, str(e))
                if not url:
                    raise
            records.finish(ROOT, key, platform, "done", url=url)
            records.log_csv(ROOT, key, v, job["date"], url)
            if v.get("warning"):
                alert(f"{key}: {v['warning']}")
        elif job["kind"] == "x_video":
            who = await x_account(page)
            if f"@{HANDLE}".lower() not in who.lower():
                raise RuntimeError(f"WRONG_ACCOUNT: {who.strip()[:40]}")
            v = {**job["video"], "file": download(job["video"]["asset_url"], job["video"]["sha256"]), "url": job["youtube_url"]}
            records.finish(ROOT, key, platform, "done", url=await post_x.post_one(page, v))
        else:
            text = job["post"]["text"] + (f"\n\n{job['post']['quote_url']}" if job["post"].get("quote_url") else "")
            records.finish(ROOT, key, platform, "done", url=await post_text(page, text, job))
    except Exception as e:
        msg = f"{e!s:.300}"
        state = outcome(msg, bool(job.get("_handed_off") or v.get("_handed_off")))
        records.finish(ROOT, key, platform, state, error=msg)
        if state == "needs_check":
            alert(f"{key} on {platform} failed after it was handed over ({msg[:120]}). Check the channel; it will not be retried.")
        if classify(msg) == "blocked":
            stop_platform(platform, msg)
            raise PlatformBlocked(msg) from None


async def run_platform(p, platform: str, jobs: list[dict]) -> None:
    port = YT_PORT if platform == "youtube" else X_PORT
    session = Session(p, platform, port)
    try:
        page = await session.open()
        if platform == "youtube" and not await youtube_signed_in(page):
            stop_platform(platform, "YouTube shows a Google sign-in page or the wrong channel")
            return
        if platform == "x":
            who = await x_account(page)
            if f"@{HANDLE}".lower() not in who.lower():
                stop_platform(platform, f"X is not signed in as @{HANDLE}")
                return
        for job in jobs:
            if platform == "youtube":
                await session.restart()
            try:
                await run_one(session, platform, job)
            except PlatformBlocked:
                return
            await asyncio.sleep(5)
    finally:
        await session.close()


async def tick(check_only: bool) -> None:
    allowed = allowed_platforms()
    for key, platform in records.recover(ROOT, allowed):
        alert(f"{key} on {platform} was interrupted mid-upload. Check the channel; it will not be retried.")
    if not gitsync.prepare(ROOT, OWNED):
        alert("git pull failed; will retry next tick")
        return
    jobs = records.pending(ROOT, today(), allowed)
    print(f"{len(jobs)} pending: " + ", ".join(f"{j['kind']}:{j['key']}" for j in jobs))
    if jobs or check_only:
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            if check_only:
                for platform, port in (("youtube", YT_PORT), ("x", X_PORT)):
                    if platform not in allowed:
                        continue
                    chrome.ensure_chrome(platform, port)
                    page = await page_for(p, port)
                    ok = await youtube_signed_in(page) if platform == "youtube" else await x_account(page)
                    print(f"{platform}: {ok!r}")
                    await page.close()
                    chrome.stop_chrome(port)
                return
            yt = [j for j in jobs if j["kind"] == "youtube"]
            if yt:
                await run_platform(p, "youtube", yt)
            x_jobs = [j for j in records.pending(ROOT, today(), allowed) if j["kind"] in ("x_video", "x_post")]
            if x_jobs:
                await run_platform(p, "x", x_jobs)
    if not gitsync.publish(ROOT, OWNED, f"publisher: {dt.datetime.now():%Y-%m-%d %H:%M}"):
        alert("could not push publish records; will retry next tick")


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
