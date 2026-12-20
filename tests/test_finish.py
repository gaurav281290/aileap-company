import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import finish_run  # noqa: E402

DATE, HOUR = "2026-12-18", "08"


@pytest.fixture
def root(tmp_path):
    (tmp_path / "company/xposts").mkdir(parents=True)
    (tmp_path / "company/state.json").write_text(json.dumps({"telegram_offset": 3}))
    d = tmp_path / f"daily/{DATE}/{HOUR}/videos"
    d.mkdir(parents=True)
    vids = []
    for slug, checked in [("short-08-a", True), ("long-08-b", False)]:
        (d / f"{slug}.mp4").write_bytes(b"x")
        vids.append({"slug": slug, "status": "rendered", "file": f"daily/{DATE}/{HOUR}/videos/{slug}.mp4", "checked": checked,
                     "weak_frames": [] if checked else [3]})
    (tmp_path / f"daily/{DATE}/{HOUR}/plan.json").write_text(json.dumps({"date": DATE, "videos": vids}))
    (tmp_path / f"company/xposts/{DATE}-{HOUR}.json").write_text(json.dumps({"text": "hi", "status": "ready"}))
    return tmp_path


def run(root, dry, ok, uploads):
    return finish_run.finish(root, DATE, HOUR, repo="o/r", dry=dry, success=ok,
                             upload=lambda tag, files: uploads.append((tag, [Path(f).name for f in files])))


def state(root):
    return json.loads((root / "company/state.json").read_text())


def plan(root):
    return json.loads((root / f"daily/{DATE}/{HOUR}/plan.json").read_text())


def xpost(root):
    return json.loads((root / f"company/xposts/{DATE}-{HOUR}.json").read_text())


def test_successful_live_run_releases_only_checked_videos_and_the_post(root):
    ups = []
    run(root, dry=False, ok=True, uploads=ups)
    assert ups == [(f"run-{DATE}-{HOUR}", ["short-08-a.mp4"])]
    assert set(state(root)["released"]) == {f"{DATE}-{HOUR}-short-08-a", f"xpost-{DATE}-{HOUR}"}
    v = {x["slug"]: x for x in plan(root)["videos"]}
    assert v["short-08-a"]["asset_url"].endswith(f"run-{DATE}-{HOUR}/short-08-a.mp4")
    assert v["long-08-b"].get("hold") is True and "asset_url" not in v["long-08-b"]
    assert state(root)["telegram_offset"] == 3


def test_dry_run_uses_a_dryrun_tag_and_releases_nothing(root):
    ups = []
    run(root, dry=True, ok=True, uploads=ups)
    assert ups[0][0] == f"dryrun-{DATE}-{HOUR}"
    assert state(root).get("released", {}) == {}
    assert xpost(root)["hold"] is True
    assert all(v.get("hold") for v in plan(root)["videos"])


def test_failed_run_holds_everything_even_without_a_plan(root):
    (root / f"daily/{DATE}/{HOUR}/plan.json").unlink()
    run(root, dry=False, ok=False, uploads=[])
    assert xpost(root)["hold"] is True
    assert state(root).get("released", {}) == {}


def test_released_list_keeps_only_recent_days(root):
    st = state(root)
    st["released"] = {"2026-12-01-08-short-08-old": "h", "xpost-2026-12-01-08": "h", "2026-12-17-08-short-08-x": "h"}
    (root / "company/state.json").write_text(json.dumps(st))
    run(root, dry=False, ok=True, uploads=[])
    rel = state(root)["released"]
    assert "2026-12-01-08-short-08-old" not in rel and "xpost-2026-12-01-08" not in rel
    assert "2026-12-17-08-short-08-x" in rel


def test_bad_slug_is_never_attached(root):
    p = root / f"daily/{DATE}/{HOUR}/plan.json"
    d = json.loads(p.read_text())
    d["videos"][0]["slug"] = "../../evil"
    p.write_text(json.dumps(d))
    ups = []
    run(root, dry=False, ok=True, uploads=ups)
    assert ups == [] or ups == [(f"run-{DATE}-{HOUR}", [])]
    assert list(state(root).get("released", {})) == [f"xpost-{DATE}-{HOUR}"]


def test_existing_asset_url_must_be_this_runs_exact_link(root):
    p = root / f"daily/{DATE}/{HOUR}/plan.json"
    d = json.loads(p.read_text())
    d["videos"][0]["asset_url"] = "https://github.com/o/r/releases/download/run-2026-12-01-08/other.mp4"
    p.write_text(json.dumps(d))
    run(root, dry=False, ok=True, uploads=[])
    v = json.loads(p.read_text())["videos"][0]
    assert v["asset_url"] == f"https://github.com/o/r/releases/download/run-{DATE}-{HOUR}/short-08-a.mp4"


def test_release_records_a_fingerprint_of_the_content(root):
    run(root, dry=False, ok=True, uploads=[])
    rel = state(root)["released"]
    assert isinstance(rel, dict) and len(rel[f"{DATE}-{HOUR}-short-08-a"]) == 64


def test_live_run_always_uploads_its_own_checked_file(root):
    p = root / f"daily/{DATE}/{HOUR}/plan.json"
    d = json.loads(p.read_text())
    d["videos"][0]["asset_url"] = f"https://github.com/o/r/releases/download/run-{DATE}-{HOUR}/short-08-a.mp4"
    p.write_text(json.dumps(d))
    ups = []
    run(root, dry=False, ok=True, uploads=ups)
    assert ups == [(f"run-{DATE}-{HOUR}", ["short-08-a.mp4"])]


def test_video_gets_a_file_checksum_before_approval(root):
    import hashlib
    run(root, dry=False, ok=True, uploads=[])
    v = plan(root)["videos"][0]
    assert v["sha256"] == hashlib.sha256(b"x").hexdigest()


def test_already_released_video_is_not_uploaded_again(root):
    run(root, dry=False, ok=True, uploads=[])
    ups = []
    run(root, dry=False, ok=True, uploads=ups)
    assert ups == [] or all(files == [] for _, files in ups)


@pytest.mark.parametrize("weak", [[7], None, "none", "missing"])
def test_checked_video_is_held_unless_its_weak_frame_list_is_empty(root, weak):
    """Run 2026-12-20-06: the Producer marked videos checked while listing weak frames."""
    p = root / f"daily/{DATE}/{HOUR}/plan.json"
    d = json.loads(p.read_text())
    d["videos"][0]["weak_frames"] = weak
    if weak == "missing":
        del d["videos"][0]["weak_frames"]
    p.write_text(json.dumps(d))
    ups = []
    run(root, dry=False, ok=True, uploads=ups)
    assert all(files == [] for _, files in ups)
    assert plan(root)["videos"][0]["hold"] is True
    assert f"{DATE}-{HOUR}-short-08-a" not in state(root)["released"]
