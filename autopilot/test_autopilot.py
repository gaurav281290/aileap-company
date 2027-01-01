"""Tests for the autopilot (python3 -m pytest autopilot -q)."""
import json
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import run as ap  # noqa: E402
from scripts.finish_run import finish  # noqa: E402


@pytest.fixture(autouse=True)
def both_formats(monkeypatch):
    """Most tests use the Short + long mode (AUTOPILOT_FORMATS=short,long); Shorts-only has its own test."""
    monkeypatch.setattr(ap, "MAKE", ("short", "long"))


@pytest.fixture
def root(tmp_path):
    (tmp_path / "company/reports").mkdir(parents=True)
    (tmp_path / "company/LOG.md").write_text("| time | run | job | employee | result | links |\n")
    (tmp_path / "company/state.json").write_text("{}")
    q = tmp_path / "queue"
    for fmt in ("short", "long"):
        src = sorted((ap.QUEUE / fmt).glob("*.json"))[:2]
        (q / fmt).mkdir(parents=True)
        for f in src:
            shutil.copy(f, q / fmt / f.name)
    return tmp_path


def fake_render(root, date, hour, clips=True, size=2_000_000):
    plan_path = root / "daily" / date / hour / "plan.json"
    plan = json.loads(plan_path.read_text())
    vids = plan_path.parent / "videos"
    vids.mkdir(exist_ok=True)
    for v in plan["videos"]:
        f = vids / f"{v['slug']}.mp4"
        f.write_bytes(b"x" * size)
        v["file"], v["status"] = str(f), "rendered"
        for s in v["scenes"]:
            s["clip"] = "pixabay-1" if clips else None
    plan_path.write_text(json.dumps(plan))


def good_probe(f):
    return (40.0 if "short-" in f.name else 70.0), True


def test_every_queued_script_is_valid():
    for fmt in ap.FORMATS:
        files = sorted((ap.QUEUE / fmt).glob("*.json"))
        assert files
        for f in files:
            assert ap.validate(json.loads(f.read_text()), fmt) == [], f.name


def test_picks_next_unused_and_marks_used(root):
    q = root / "queue"
    plan = ap.build_plan(root, "2027-01-01", "08", q)
    assert [v["format"] for v in plan["videos"]] == ["short", "long"]
    first = [v["queue_id"] for v in plan["videos"]]
    d = root / "daily/2027-01-01/08"
    d.mkdir(parents=True)
    (d / "plan.json").write_text(json.dumps(plan))
    # not rendered yet (a run that crashed): the scripts are still free
    assert [v["queue_id"] for v in ap.build_plan(root, "2027-01-02", "08", q)["videos"]] == first
    for v in plan["videos"]:
        v["status"] = "render_failed"
    (d / "plan.json").write_text(json.dumps(plan))
    nxt = [v["queue_id"] for v in ap.build_plan(root, "2027-01-02", "08", q)["videos"]]
    assert set(first).isdisjoint(nxt)
    assert ap.runs_left(root, q) == 1


def test_full_run_passes_and_finish_releases(root):
    q = root / "queue"
    # build, fake render, then run (it resumes from the plan on disk)
    plan = ap.build_plan(root, "2027-01-01", "08", q)
    d = root / "daily/2027-01-01/08"
    d.mkdir(parents=True)
    (d / "plan.json").write_text(json.dumps(plan))
    fake_render(root, "2027-01-01", "08")
    assert ap.run(root, "2027-01-01", "08", render=False, queue=q, probe=good_probe) == 0
    out = json.loads((d / "plan.json").read_text())
    assert all(v["checked"] is True and v["weak_frames"] == [] for v in out["videos"])
    assert "2 of 2 videos passed" in (root / "company/reports/2027-01-01-08.md").read_text()
    uploaded = []
    released = finish(root, "2027-01-01", "08", "o/r", dry=False, success=True, upload=lambda t, f: uploaded.extend(f))
    assert len(released) == 2 and len(uploaded) == 2
    # a dry run (the default until the owner approves) releases nothing
    held = finish(root, "2027-01-01", "08", "o/r", dry=True, success=True, upload=lambda t, f: None)
    assert held == []


def test_missing_clip_or_bad_length_holds_video(root):
    q = root / "queue"
    plan = ap.build_plan(root, "2027-01-01", "09", q)
    d = root / "daily/2027-01-01/09"
    d.mkdir(parents=True)
    (d / "plan.json").write_text(json.dumps(plan))
    fake_render(root, "2027-01-01", "09", clips=False)
    assert ap.run(root, "2027-01-01", "09", render=False, queue=q, probe=lambda f: (90.0, True)) == 1
    out = json.loads((d / "plan.json").read_text())
    short = out["videos"][0]
    assert short["checked"] is False and short["weak_frames"]
    assert any("length" in p for p in short["check_problems"])


def test_render_failure_and_oversize_are_held(root):
    v = {"format": "long", "status": "render_failed", "error": "boom", "scenes": [{"clip": "a"}]}
    assert ap.check(v, root, good_probe) and v["checked"] is False
    big = root / "big.mp4"
    big.write_bytes(b"x" * (ap.LIMIT_BYTES + 1))
    v = {"format": "long", "status": "rendered", "file": str(big), "scenes": [{"clip": "a"}]}
    assert any("size" in p for p in ap.check(v, root, lambda f: (70.0, True)))


def test_empty_queue_fails_cleanly(root):
    empty = root / "emptyq"
    (empty / "short").mkdir(parents=True)
    (empty / "long").mkdir(parents=True)
    assert ap.run(root, "2027-01-01", "10", render=False, queue=empty) == 1
    assert "queue empty" in (root / "company/LOG.md").read_text()
    assert not (root / "daily/2027-01-01/10/plan.json").exists()


def test_invalid_script_is_skipped(root):
    q = root / "queue"
    (q / "short" / "000-bad.json").write_text(json.dumps({"format": "short", "title": "x", "scenes": []}))
    plan = ap.build_plan(root, "2027-01-01", "11", q)
    assert plan["videos"][0]["queue_id"] != "short/000-bad"


def test_workflow_holds_by_default_and_keeps_secrets_out_of_job_env():
    yaml = pytest.importorskip("yaml")
    wf = yaml.safe_load((HERE / "autopilot.yml").read_text())
    job = wf["jobs"]["run"]
    assert "secrets." not in str(job["env"])
    assert job["env"]["DRY_RUN"] == "${{ vars.AUTOPILOT_LIVE == 'true' && 'false' || 'true' }}"
    assert job["steps"][0]["with"]["persist-credentials"] is False
    assert not any("claude -p" in s.get("run", "") for s in job["steps"])  # no AI agent
    step = next(s for s in job["steps"] if s.get("id") == "autopilot")
    assert "GH_TOKEN" not in step["env"]


def _plan(root, date, hour, clips):
    d = root / "daily" / date / hour
    d.mkdir(parents=True)
    (d / "plan.json").write_text(json.dumps({"videos": [{"slug": "s", "scenes": [{"clip": c} for c in clips]}]}))
    return d / "plan.json"


def test_recent_clips_covers_last_7_days_only(root):
    _plan(root, "2027-01-08", "08", ["a", None])
    _plan(root, "2027-01-02", "08", ["b"])
    _plan(root, "2026-12-31", "08", ["old"])
    own = _plan(root, "2027-01-09", "08", ["mine"])
    assert ap.recent_clips(root, "2027-01-09", skip=own) == {"a", "b"}


def test_render_avoids_recent_and_same_run_clips(root, monkeypatch):
    _plan(root, "2027-01-05", "08", ["pixabay-1", "pixabay-2"])
    q = root / "queue"
    plan = ap.build_plan(root, "2027-01-06", "08", q)
    d = root / "daily/2027-01-06/08"
    d.mkdir(parents=True)
    pp = d / "plan.json"
    pp.write_text(json.dumps(plan))
    seen = []

    def fake_node(cmd, **kw):  # stands in for make_videos.mjs --only <slug>
        slug = cmd[cmd.index("--only") + 1]
        p = json.loads(pp.read_text())
        v = next(x for x in p["videos"] if x["slug"] == slug)
        seen.append((slug, set(v["scenes"][0].get("avoid", []))))
        for i, s in enumerate(v["scenes"]):
            s["clip"] = f"{slug}-{i}"
        v["status"] = "rendered"
        pp.write_text(json.dumps(p))
        return type("R", (), {"returncode": 0})()
    monkeypatch.setattr(ap.subprocess, "run", fake_node)
    ap.render_videos(pp, root, "2027-01-06")
    (first, a1), (second, a2) = seen
    assert {"pixabay-1", "pixabay-2"} <= a1 and f"{first}-0" not in a1
    assert {"pixabay-1", "pixabay-2"} <= a2 and f"{first}-0" in a2  # second video skips the first's clips
    assert all("avoid" not in s for s in json.loads(pp.read_text())["videos"][0]["scenes"][1:])


def test_queue_search_phrases_are_varied():
    from collections import Counter
    scripts = {f.read_text() for f in ap.QUEUE.glob("*/*.json")}  # a deliberate copy counts once
    firsts = Counter(s["queries"][0] for x in scripts for s in json.loads(x)["scenes"])
    assert max(firsts.values()) <= 3
    assert len(firsts) >= 0.9 * sum(firsts.values())


def test_real_run_path_calls_the_renderer(root, monkeypatch):
    """The path the workflow uses (render=True), with the renderer faked."""
    calls = []

    def fake_node(cmd, **kw):
        calls.append(cmd)
        pp = Path(cmd[cmd.index("--only") - 1])
        p = json.loads(pp.read_text())
        slug = cmd[cmd.index("--only") + 1]
        v = next(x for x in p["videos"] if x["slug"] == slug)
        f = pp.parent / "videos" / f"{slug}.mp4"
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(b"x" * 2_000_000)
        v["file"], v["status"] = str(f), "rendered"
        for i, s in enumerate(v["scenes"]):
            s["clip"] = f"{slug}-{i}"
        pp.write_text(json.dumps(p))
        return type("R", (), {"returncode": 0})()
    monkeypatch.setattr(ap.subprocess, "run", fake_node)
    assert ap.run(root, "2027-01-07", "08", render=True, queue=root / "queue", probe=good_probe) == 0
    assert len(calls) == 2


def test_slugs_never_contain_secret_scan_words(tmp_path):
    """A released slug sits next to a checksum in company/state.json; words like 'auth' made
    gitleaks block live run #4's commit."""
    for fmt in ap.FORMATS:
        for f in (ap.QUEUE / fmt).glob("*.json"):
            slug = f"{fmt}-23-{ap.safe_name(f.stem)}"
            assert not ap.SCAN_RE.search(slug), slug
    assert ap.safe_name("000-authenticator-app") == "000-login-app"
    assert ap.safe_name("003-password-manager") == "003-pw-manager"


def test_released_state_passes_the_real_secret_scan(tmp_path):
    import shutil
    import subprocess
    if not shutil.which("gitleaks"):
        pytest.skip("gitleaks not installed")
    state = {"released": {f"2027-01-01-23-{fmt}-23-{ap.safe_name(f.stem.split('-', 1)[1])}":
                          "9f2c4e7a1b8d3f6e0a5c2b9d4e7f1a3c6b8d0e2f4a6c8e0b2d4f6a8c0e2b4d6f"
                          for fmt in ap.FORMATS for f in (ap.QUEUE / fmt).glob("*.json")}}
    (tmp_path / "state.json").write_text(json.dumps(state, indent=1))
    r = subprocess.run(["gitleaks", "detect", "--no-git", "--source", str(tmp_path), "--exit-code", "1", "--no-banner"],
                       capture_output=True)
    assert r.returncode == 0, r.stdout.decode() + r.stderr.decode()


def test_visual_scenes_are_validated_and_need_no_clip(root):
    assert ap.check_visual({"type": "number", "value": 72}) == []
    assert ap.check_visual({"type": "growth", "start": 100, "rate": 6, "years": 12}) == []
    assert ap.check_visual({"type": "icon", "name": "nope"})
    assert ap.check_visual({"type": "steps", "items": ["only one"]})
    assert ap.check_visual({"type": "video"})
    v = {"format": "short", "status": "rendered", "file": str(root / "x.mp4"),
         "scenes": [{"clip": "pixabay-1"}, {"clip": None, "visual": {"type": "number", "value": 3}}, {"clip": None}]}
    (root / "x.mp4").write_bytes(b"x" * 2_000_000)
    ap.check(v, root, lambda f: (30.0, True))
    assert v["weak_frames"] == [3]  # the animated scene 2 is fine without a clip


def test_queue_uses_only_known_icons_and_animations_off_scene_one():
    import re
    icons = set(re.findall(r"^  (\w+): \"M", (HERE / "studio_patch/Visuals.tsx").read_text(), re.M))
    assert icons == ap.ICONS  # the autopilot's list matches the studio's
    for f in ap.QUEUE.glob("*/*.json"):
        scenes = json.loads(f.read_text())["scenes"]
        assert "visual" not in scenes[0], f.name  # the opening title covers scene 1


def test_workflow_reads_telegram_resume_before_making_videos():
    yaml = pytest.importorskip("yaml")
    steps = yaml.safe_load((HERE / "autopilot.yml").read_text())["jobs"]["run"]["steps"]
    names = [s.get("name", "") for s in steps]
    i = next(n for n, s in enumerate(steps) if "proposals.py apply" in s.get("run", ""))
    assert i < next(n for n, x in enumerate(names) if x.startswith("Autopilot"))
    assert set(steps[i]["env"]) == {"TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"}


def test_recorded_resume_lifts_the_publisher_pause(tmp_path):
    from publisher import records
    (tmp_path / "company/published").mkdir(parents=True)
    (tmp_path / "company/published/_status.youtube.json").write_text(json.dumps({"blocked": "NOT_SIGNED_IN", "at": "2026-12-31T15:18:05+07:00"}))
    (tmp_path / "company/state.json").write_text(json.dumps({"resumes": {}}))
    assert records.is_blocked(tmp_path, "youtube")
    (tmp_path / "company/state.json").write_text(json.dumps({"resumes": {"youtube": "2027-01-02T08:00:00+07:00"}}))
    assert not records.is_blocked(tmp_path, "youtube")


def test_vnc_patch_accepts_unix_socket_viewers():
    unit = (HERE / "publisher_patch/aileap-vnc.service").read_text()
    start = next(l for l in unit.splitlines() if l.startswith("ExecStart="))
    assert "-localhost" not in start and "-rfbport 0" in start and "-unixsock" in start and "-rfbauth" in start


def test_default_is_one_short_per_run(root, monkeypatch):
    import importlib
    monkeypatch.delenv("AUTOPILOT_FORMATS", raising=False)
    assert importlib.reload(ap).MAKE == ("short",)
    plan = ap.build_plan(root, "2027-01-03", "07", root / "queue")
    assert [v["format"] for v in plan["videos"]] == ["short"]
    assert ap.runs_left(root, root / "queue") == 2  # two Shorts in the test queue, longs ignored
    monkeypatch.setenv("AUTOPILOT_FORMATS", "short,long")
    assert importlib.reload(ap).MAKE == ("short", "long")


def test_workflow_runs_every_two_hours():
    yaml = pytest.importorskip("yaml")
    wf = yaml.safe_load((HERE / "autopilot.yml").read_text())
    assert wf[True]["schedule"] == [{"cron": "0 */2 * * *"}]
