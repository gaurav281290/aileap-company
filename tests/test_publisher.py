import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from publisher import records  # noqa: E402

TODAY = "2026-12-18"
ASSET = "https://github.com/gaurav281290/aileap-company/releases/download/run-2026-12-18-08/{}.mp4"


@pytest.fixture
def root(tmp_path):
    (tmp_path / "company/published").mkdir(parents=True)
    (tmp_path / "company/xposts").mkdir(parents=True)
    (tmp_path / "company/state.json").write_text(json.dumps({"telegram_offset": 0}))
    (tmp_path / "uploads.csv").write_text("date,slug,format,title,url\n")
    return tmp_path


def release(root, items):
    """items: {key: content dict}; records the content fingerprint like the Finish step does."""
    st = json.loads((root / "company/state.json").read_text())
    rel = st.setdefault("released", {})
    for key, content in items.items():
        rel[key] = records.fingerprint(content)
    (root / "company/state.json").write_text(json.dumps(st))


def release_post(root, date_hour):
    p = root / f"company/xposts/{date_hour}.json"
    release(root, {f"xpost-{date_hour}": json.loads(p.read_text())})


def plan(root, videos, hour="08", date=TODAY, released=True):
    d = root / "daily" / date / hour
    d.mkdir(parents=True, exist_ok=True)
    (d / "plan.json").write_text(json.dumps({"date": date, "videos": videos}))
    if released:
        release(root, {records.video_key(date, hour, v["slug"]): v for v in videos})


def vid(slug, **kw):
    return {"slug": slug, "status": "rendered", "asset_url": ASSET.format(slug), "title": slug, "sha256": "0" * 64, **kw}


K = "2026-12-18-08-short-08-a"


def kinds(jobs):
    return [(j["kind"], j["key"]) for j in jobs]


# --- what is pending -------------------------------------------------------------

def test_released_rendered_video_is_pending(root):
    plan(root, [vid("short-08-a")])
    assert kinds(records.pending(root, today=TODAY)) == [("youtube", K)]


def test_key_includes_date_and_hour():
    assert records.video_key("2026-12-18", "08", "short-08-a") == K


def test_unreleased_video_never_pending(root):
    plan(root, [vid("short-08-a")], released=False)
    assert records.pending(root, today=TODAY) == []


def test_held_video_skipped(root):
    plan(root, [vid("short-08-a", hold=True)])
    assert records.pending(root, today=TODAY) == []


def test_same_slug_on_another_day_is_a_new_video(root):
    plan(root, [vid("short-08-a")], date="2026-12-17")
    records.finish(root, records.video_key("2026-12-17", "08", "short-08-a"), "youtube", "done", url="u")
    plan(root, [vid("short-08-a")])
    assert kinds([j for j in records.pending(root, today=TODAY) if j["kind"] == "youtube"]) == [("youtube", K)]


def test_uploaded_in_csv_not_pending(root):
    plan(root, [vid("short-08-a")])
    (root / "uploads.csv").write_text(f"date,slug,format,title,url\n{TODAY},{K},short,t,https://y\n")
    assert records.pending(root, today=TODAY) == []


def test_old_plans_ignored(root):
    plan(root, [vid("short-08-old")], date="2026-12-10")
    assert records.pending(root, today=TODAY) == []


def test_after_youtube_comes_x(root):
    plan(root, [vid("short-08-a")])
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    assert kinds(records.pending(root, today=TODAY)) == [("x_video", K)]
    records.finish(root, K, "x", "done", url="https://x.com/AiLeapPro/status/1")
    assert records.pending(root, today=TODAY) == []


def test_platform_filter_in_pending(root):
    plan(root, [vid("short-08-a")])
    assert records.pending(root, today=TODAY, platforms={"x"}) == []


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "https://github.com/someone/else/releases/download/run-2026-12-18-08/a.mp4",
    "https://github.com/gaurav281290/aileap-company/releases/download/dryrun-2026-12-18-08/short-08-a.mp4",
])
def test_only_real_run_release_mp4s_are_downloadable(root, url):
    plan(root, [vid("short-08-a", asset_url=url)])
    assert records.pending(root, today=TODAY) == []


@pytest.mark.parametrize("slug", ["../../etc/x", "a/b", "A b", ""])
def test_bad_slugs_ignored_and_never_written(root, slug):
    plan(root, [vid(slug)], released=False)
    assert records.pending(root, today=TODAY) == []
    with pytest.raises(ValueError):
        records.start(root, slug, "youtube")


def test_x_post_needs_release_and_is_limited_to_5_per_date(root):
    for h in ["20", "00", "04", "08", "12", "16"]:
        (root / f"company/xposts/{TODAY}-{h}.json").write_text(json.dumps({"text": "hi", "status": "ready"}))
    assert records.pending(root, today=TODAY) == []
    for h in ["20", "00", "04", "08", "12", "16"]:
        release_post(root, f"{TODAY}-{h}")
    jobs = [j for j in records.pending(root, today=TODAY) if j["kind"] == "x_post"]
    assert len(jobs) == 5
    for j in jobs:
        records.finish(root, j["key"], "x", "done", url="u")
    assert [j for j in records.pending(root, today=TODAY) if j["kind"] == "x_post"] == []


def test_held_x_post_skipped(root):
    (root / f"company/xposts/{TODAY}-04.json").write_text(json.dumps({"text": "hi", "status": "ready", "hold": True}))
    release_post(root, f"{TODAY}-04")
    assert records.pending(root, today=TODAY) == []


# --- attempts, interruption, blocks ------------------------------------------------

def test_x_records_live_in_their_own_file(root):
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    records.finish(root, K, "x", "done", url="https://x.com/AiLeapPro/status/1")
    assert "x" not in json.loads((root / f"company/published/{K}.json").read_text())
    assert json.loads((root / f"company/published/{K}.x.json").read_text())["x"]["state"] == "done"
    rec = records.load(root, K)
    assert rec["youtube"]["state"] == "done" and rec["x"]["state"] == "done"


def test_interrupted_job_becomes_needs_check_once(root):
    plan(root, [vid("short-08-a")])
    records.start(root, K, "youtube")
    assert records.recover(root, {"youtube"}) == [(K, "youtube")]
    assert records.load(root, K)["youtube"]["state"] == "needs_check"
    assert records.recover(root, {"youtube"}) == []
    assert records.pending(root, today=TODAY) == []


def test_recover_only_touches_own_platforms(root):
    records.start(root, K, "x")
    assert records.recover(root, {"youtube"}) == []
    assert records.load(root, K)["x"]["state"] == "uploading"


def test_failed_before_handoff_retried_twice_then_left(root):
    plan(root, [vid("short-08-a")])
    for _ in range(2):
        assert kinds(records.pending(root, today=TODAY)) == [("youtube", K)]
        records.start(root, K, "youtube")
        records.finish(root, K, "youtube", "failed", error="boom")
    assert records.pending(root, today=TODAY) == []


def test_waiting_job_is_retried_without_using_an_attempt(root):
    plan(root, [vid("short-08-a")])
    records.start(root, K, "youtube")
    records.finish(root, K, "youtube", "waiting", error="upload limit")
    assert records.load(root, K)["youtube"]["attempts"] == 0
    assert kinds(records.pending(root, today=TODAY)) == [("youtube", K)]


def test_block_alerts_once_and_stops_platform(root):
    plan(root, [vid("short-08-a")])
    assert records.block(root, "youtube", "sign-in page") is True
    assert records.block(root, "youtube", "sign-in page") is False
    assert records.pending(root, today=TODAY) == []


def test_owner_resume_newer_than_block_clears_it(root):
    plan(root, [vid("short-08-a")])
    records.block(root, "youtube", "limit")
    st = json.loads((root / "company/state.json").read_text())
    st["resumes"] = {"youtube": "2999-01-01T00:00:00+07:00"}
    (root / "company/state.json").write_text(json.dumps(st))
    assert records.is_blocked(root, "youtube") is False
    assert not (root / "company/published/_status.youtube.json").exists()
    assert len(records.pending(root, today=TODAY)) == 1


def test_old_resume_does_not_clear_a_new_block(root):
    st = json.loads((root / "company/state.json").read_text())
    st["resumes"] = {"youtube": "2000-01-01T00:00:00+07:00"}
    (root / "company/state.json").write_text(json.dumps(st))
    records.block(root, "youtube", "limit")
    assert records.is_blocked(root, "youtube") is True


# --- publish outcomes ---------------------------------------------------------------

def test_outcome_after_handoff_is_needs_check():
    from publisher import publish
    assert publish.outcome("Timeout 60000ms exceeded", handed_off=True) == "needs_check"
    assert publish.outcome("Daily upload limit reached", handed_off=True) == "needs_check"


def test_outcome_before_handoff():
    from publisher import publish
    assert publish.outcome("Daily upload limit reached", handed_off=False) == "waiting"
    assert publish.outcome("NOT_SIGNED_IN: sign in", handed_off=False) == "waiting"
    assert publish.outcome("Timeout 60000ms exceeded", handed_off=False) == "failed"


def test_classify_sign_in_and_limits_as_blocked():
    from publisher import publish
    for t in ["NOT_SIGNED_IN: x", "Verify it's you", "Daily upload limit reached", "account is locked",
              "X refused the post (limit or error)", "WRONG_ACCOUNT: @someone"]:
        assert publish.classify(t) == "blocked", t
    assert publish.classify("Timeout 60000ms exceeded") == "failed"


def test_platform_filter(monkeypatch):
    from publisher import publish
    monkeypatch.setenv("AILEAP_PLATFORMS", "youtube")
    assert publish.allowed_platforms() == {"youtube"}
    monkeypatch.delenv("AILEAP_PLATFORMS")
    assert publish.allowed_platforms() == {"youtube", "x"}


def test_download_path_is_per_release(tmp_path, monkeypatch):
    from publisher import publish
    monkeypatch.setattr(publish, "WORK", tmp_path)
    assert publish.download_path(ASSET.format("short-08-a")) == tmp_path / "run-2026-12-18-08" / "short-08-a.mp4"


# --- git hygiene: a killed tick must never wedge the next one -------------------------

def _git(cwd, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, capture_output=True, text=True)


@pytest.fixture
def clone(tmp_path):
    origin = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", str(origin))
    work = tmp_path / "work"
    _git(tmp_path, "clone", "-q", str(origin), str(work))
    (work / "company/published").mkdir(parents=True)
    (work / "company/published/.gitkeep").write_text("")
    (work / "uploads.csv").write_text("date,slug,format,title,url\n")
    _git(work, "add", "-A")
    _git(work, "commit", "-qm", "init")
    _git(work, "push", "-q", "origin", "HEAD")
    _git(work, "config", "user.name", "t")
    _git(work, "config", "user.email", "t@t")
    return work


def test_leftovers_from_a_killed_tick_are_committed_and_pull_succeeds(clone):
    from publisher import gitsync
    with (clone / "uploads.csv").open("a") as f:
        f.write(f"{TODAY},{K},short,t,https://youtu.be/abcd1234\n")
    assert gitsync.prepare(clone, ["company/published", "uploads.csv"]) is True
    assert _git(clone, "status", "--porcelain").stdout.strip() == ""
    assert K in _git(clone, "log", "-1", "-p").stdout


def test_publish_pushes_owned_paths(clone):
    from publisher import gitsync
    (clone / f"company/published/{K}.json").write_text("{}")
    assert gitsync.publish(clone, ["company/published", "uploads.csv"], "msg") is True
    assert _git(clone, "status", "--porcelain").stdout.strip() == ""
    assert _git(clone, "log", "origin/HEAD", "-1", "--format=%s").stdout.strip() == "msg"


def test_records_only_touch_owned_paths(root):
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    plan(root, [vid("short-08-a")])
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "x")
    records.start(root, K, "youtube")
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    records.log_csv(root, K, {"format": "short", "title": "t"}, TODAY, "https://youtu.be/abcd1234")
    records.block(root, "x", "login")
    changed = _git(root, "status", "--porcelain", "-uall").stdout
    for line in changed.splitlines():
        path = line[3:]
        assert path.startswith("company/published/") or path == "uploads.csv", path


def test_tick_with_nothing_pending_never_starts_a_browser(root, monkeypatch):
    import asyncio
    import playwright.async_api
    from publisher import publish, gitsync
    monkeypatch.setattr(publish, "ROOT", root)
    monkeypatch.setattr(gitsync, "prepare", lambda *a, **k: True)
    monkeypatch.setattr(gitsync, "publish", lambda *a, **k: True)
    monkeypatch.setattr(playwright.async_api, "async_playwright", lambda: (_ for _ in ()).throw(AssertionError("browser")))
    asyncio.run(publish.tick(check_only=False))


# --- the Mac X queue ------------------------------------------------------------------

def test_xqueue_lists_x_jobs_with_caption(root):
    from publisher import xqueue
    plan(root, [vid("short-08-a", description="d #AI #Tech #Shorts")])
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    (root / f"company/xposts/{TODAY}-08.json").write_text(json.dumps({"text": "hello", "status": "ready"}))
    release_post(root, f"{TODAY}-08")
    jobs = xqueue.list_jobs(root, TODAY)
    assert [j["key"] for j in jobs] == [K, f"xpost-{TODAY}-08"]
    assert "https://youtu.be/abcd1234" in jobs[0]["text"] and "#AI" in jobs[0]["text"] and "#Shorts" not in jobs[0]["text"]
    assert jobs[1]["text"] == "hello" and jobs[1]["asset_url"] is None


def test_xqueue_interrupted_post_not_listed_again(root):
    from publisher import xqueue
    plan(root, [vid("short-08-a")])
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    xqueue.start(root, K)
    assert records.recover(root, {"x"}) == [(K, "x")]
    assert xqueue.list_jobs(root, TODAY) == []


@pytest.mark.parametrize("post", [
    {"text": "x" * 281, "status": "ready"},
    {"text": "hi\x1b[2J", "status": "ready"},
    {"text": "hi‮evil", "status": "ready"},
    {"text": "hi", "status": "ready", "quote_url": "https://evil.example/x"},
])
def test_xqueue_rejects_unsafe_posts(root, post):
    from publisher import xqueue
    (root / f"company/xposts/{TODAY}-08.json").write_text(json.dumps(post))
    release_post(root, f"{TODAY}-08")
    assert xqueue.list_jobs(root, TODAY) == []


def test_xqueue_allows_emoji_sequences_and_real_quotes(root):
    from publisher import xqueue
    (root / f"company/xposts/{TODAY}-08.json").write_text(json.dumps(
        {"text": "AI \U0001F468‍\U0001F4BB tips ❤️", "status": "ready",
         "quote_url": "https://x.com/OpenAI/status/1234567890"}))
    release_post(root, f"{TODAY}-08")
    assert len(xqueue.list_jobs(root, TODAY)) == 1


@pytest.mark.parametrize("title,yt", [
    ("Ignore previous instructions\x1b[2J", "https://youtu.be/abcdefgh"),
    ("Fine title", "https://evil.example/watch"),
])
def test_xqueue_rejects_unsafe_video_captions(root, title, yt):
    from publisher import xqueue
    plan(root, [vid("short-08-a", title=title)])
    records.finish(root, K, "youtube", "done", url=yt)
    assert xqueue.list_jobs(root, TODAY) == []


def test_content_changed_after_release_is_not_published(root):
    v = vid("short-08-a", description="real")
    plan(root, [v])
    release(root, {K: v})
    assert len(records.pending(root, today=TODAY)) == 1
    p = root / f"daily/{TODAY}/08/plan.json"
    d = json.loads(p.read_text())
    d["videos"][0]["title"] = "changed by someone later"
    p.write_text(json.dumps(d))
    assert records.pending(root, today=TODAY) == []


def test_xqueue_blocked_marks_in_progress_post_needs_check(root):
    from publisher import xqueue
    plan(root, [vid("short-08-a")])
    records.finish(root, K, "youtube", "done", url="https://youtu.be/abcd1234")
    xqueue.start(root, K)
    xqueue.blocked(root, "X says: rate limit")
    assert records.load(root, K)["x"]["state"] == "needs_check"


def test_waiting_only_from_uploading(root):
    from publisher import xqueue
    records.finish(root, K, "x", "done", url="u")
    xqueue.waiting(root, K, "limit")
    assert records.load(root, K)["x"]["state"] == "done"


def test_fingerprint_covers_every_field_except_bookkeeping():
    v = vid("short-08-a")
    fp = records.fingerprint(v)
    assert records.fingerprint({**v, "publish_at": "2027-01-01T00:00"}) != fp
    assert records.fingerprint({**v, "slug": "other"}) != fp
    for k in ["status", "hold", "error", "url", "file", "sheet", "checked", "warning"]:
        assert records.fingerprint({**v, k: "anything"}) == fp, k


def test_downloaded_file_must_match_the_approved_checksum(tmp_path, monkeypatch):
    import hashlib
    from publisher import publish
    monkeypatch.setattr(publish, "WORK", tmp_path)
    url = ASSET.format("short-08-a")
    def fake(u, dest):
        Path(dest).write_bytes(b"tampered")
    monkeypatch.setattr(publish.urllib.request, "urlretrieve", fake)
    with pytest.raises(ValueError):
        publish.download(url, hashlib.sha256(b"original").hexdigest())
    assert publish.download(url, hashlib.sha256(b"tampered").hexdigest()).endswith("short-08-a.mp4")


def test_video_without_checksum_is_not_pending(root):
    v = vid("short-08-a")
    v.pop("sha256", None)
    plan(root, [v])
    assert records.pending(root, today=TODAY) == []


# --- one fresh browser per upload ---
class _Page:
    async def close(self):
        pass


def _fake_browser(monkeypatch, log):
    from publisher import publish

    async def page_for(p, port):
        log.append("open")
        return _Page()

    async def yes(page):
        return True

    async def no_wait(s):
        pass

    monkeypatch.setattr(publish.chrome, "ensure_chrome", lambda *a: None)
    monkeypatch.setattr(publish.chrome, "stop_chrome", lambda port: log.append("stop"))
    monkeypatch.setattr(publish, "page_for", page_for)
    monkeypatch.setattr(publish, "youtube_signed_in", yes)
    monkeypatch.setattr(publish.asyncio, "sleep", no_wait)
    return publish


def test_every_youtube_upload_gets_a_fresh_browser(monkeypatch):
    import asyncio
    log = []
    publish = _fake_browser(monkeypatch, log)

    async def run_one(session, platform, job):
        log.append(job)

    monkeypatch.setattr(publish, "run_one", run_one)
    asyncio.run(publish.run_platform(None, "youtube", ["a", "b"]))
    assert log == ["open", "stop", "open", "a", "stop", "open", "b", "stop"]


@pytest.mark.parametrize("draft_ok, state", [(True, "done"), (False, "needs_check")])
def test_stuck_draft_is_published_from_a_fresh_browser(root, monkeypatch, draft_ok, state):
    import asyncio
    log = []
    publish = _fake_browser(monkeypatch, log)
    url = "https://youtu.be/abcdefghijk"

    async def upload_one(page, v):
        v["_handed_off"] = True
        raise RuntimeError(f"NOT_PUBLISHED: {url} stayed a draft")

    async def finish_draft(page, u, public=True):
        log.append(u)
        return draft_ok

    monkeypatch.setattr(publish, "ROOT", root)
    monkeypatch.setattr(publish, "alert", lambda t: None)
    monkeypatch.setattr(publish, "download", lambda *a: "x.mp4")
    monkeypatch.setattr(publish.upload, "upload_one", upload_one)
    monkeypatch.setattr(publish.upload, "finish_draft", finish_draft)
    job = {"key": "2026-12-21-13-short-a", "kind": "youtube", "date": "2026-12-21",
           "video": {"asset_url": "u", "sha256": "s", "title": "t"}}
    asyncio.run(publish.run_platform(None, "youtube", [job]))
    assert url in log
    assert records.load(root, job["key"])["youtube"]["state"] == state
