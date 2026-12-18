import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import attach_videos  # noqa: E402


def make_plan(tmp_path, statuses):
    d = tmp_path / "daily/2026-12-18/08"
    (d / "videos").mkdir(parents=True)
    vids = []
    for i, st in enumerate(statuses):
        f = d / "videos" / f"v{i}.mp4"
        f.write_bytes(b"x")
        vids.append({"slug": f"v{i}", "status": st, "file": str(f)})
    p = d / "plan.json"
    p.write_text(json.dumps({"date": "2026-12-18", "videos": vids}))
    return p


def test_only_rendered_videos_get_assets(tmp_path):
    plan = make_plan(tmp_path, ["rendered", "render_failed"])
    uploaded = []
    attach_videos.attach(plan, root=tmp_path, repo="o/r", tag="run-2026-12-18-08", hold=False,
                         upload=lambda tag, files: uploaded.extend(files))
    d = json.loads(plan.read_text())
    assert [Path(f).name for f in uploaded] == ["v0.mp4"]
    assert d["videos"][0]["asset_url"] == "https://github.com/o/r/releases/download/run-2026-12-18-08/v0.mp4"
    assert d["videos"][0]["file"] == "daily/2026-12-18/08/videos/v0.mp4"
    assert "asset_url" not in d["videos"][1]
    assert "hold" not in d["videos"][0]


def test_dry_run_holds_videos(tmp_path):
    plan = make_plan(tmp_path, ["rendered"])
    attach_videos.attach(plan, root=tmp_path, repo="o/r", tag="t", hold=True, upload=lambda tag, files: None)
    assert json.loads(plan.read_text())["videos"][0]["hold"] is True


def test_already_attached_not_uploaded_again(tmp_path):
    plan = make_plan(tmp_path, ["rendered"])
    d = json.loads(plan.read_text())
    d["videos"][0]["asset_url"] = "https://x/v0.mp4"
    plan.write_text(json.dumps(d))
    calls = []
    attach_videos.attach(plan, root=tmp_path, repo="o/r", tag="t", hold=False, upload=lambda tag, files: calls.append(files))
    assert calls == [] or calls == [[]]


def test_files_outside_the_runs_videos_folder_are_never_uploaded(tmp_path):
    plan = make_plan(tmp_path, ["rendered", "rendered", "rendered"])
    secret = tmp_path / "secret.mp4"
    secret.write_bytes(b"x")
    notmp4 = tmp_path / "daily/2026-12-18/08/videos/notes.txt"
    notmp4.write_text("x")
    d = json.loads(plan.read_text())
    d["videos"][1]["file"] = str(secret)
    d["videos"][2]["file"] = "daily/2026-12-18/08/videos/../../../../secret.mp4"
    d["videos"].append({"slug": "t", "status": "rendered", "file": str(notmp4)})
    plan.write_text(json.dumps(d))
    uploaded = []
    attach_videos.attach(plan, root=tmp_path, repo="o/r", tag="t", hold=False, upload=lambda tag, files: uploaded.extend(files))
    assert [Path(f).name for f in uploaded] == ["v0.mp4"]


def test_dry_run_holds_the_runs_x_post(tmp_path):
    xp = tmp_path / "company/xposts"
    xp.mkdir(parents=True)
    (xp / "2026-12-18-04.json").write_text(json.dumps({"text": "hi", "status": "ready"}))
    (xp / "2026-12-18-00.json").write_text(json.dumps({"text": "old", "status": "ready"}))
    attach_videos.hold_xpost(tmp_path, "2026-12-18", "04")
    assert json.loads((xp / "2026-12-18-04.json").read_text())["hold"] is True
    assert "hold" not in json.loads((xp / "2026-12-18-00.json").read_text())
    attach_videos.hold_xpost(tmp_path, "2026-12-18", "08")  # no post this run: no error
