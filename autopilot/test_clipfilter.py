"""Tests for the unsuitable-clip filter (python3 -m pytest autopilot -q)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clipfilter  # noqa: E402


def test_bad_tags_match_whole_words_only():
    assert clipfilter.looks_bad("phone, green screen, hand")
    assert clipfilter.looks_bad("Woman wearing face mask covid-19")
    assert clipfilter.looks_bad("chroma key smartphone")
    assert not clipfilter.looks_bad("greenhouse, screen, masked ball")  # no false hits on parts of words
    assert not clipfilter.looks_bad("woman using phone in cafe")


def test_bad_clips_uses_every_query_once_and_skips_without_keys():
    calls = []

    def fake(q, portrait, keys):
        calls.append((q, portrait))
        return [("pixabay-1", "green screen phone"), ("coverr-2", "woman phone cafe")]
    v = {"format": "short", "scenes": [{"queries": ["a", "b"]}, {"queries": ["a"]}]}
    assert clipfilter.bad_clips(v, {"pixabay": "k"}, searcher=fake) == {"pixabay-1"}
    assert [c[0] for c in calls] == ["a", "b", *clipfilter.RENDERER_FALLBACKS] and calls[0][1] is True
    assert clipfilter.bad_clips(v, {"pixabay": ""}, searcher=fake) == set()


def test_owner_list_is_read_and_validated(tmp_path):
    f = tmp_path / "b.json"
    f.write_text(json.dumps({"clips": {"pixabay-88686": "green", "bad id!": "x"}}))
    assert clipfilter.blocked_by_owner(f) == {"pixabay-88686"}
    f.write_text("not json")
    assert clipfilter.blocked_by_owner(f) == set()
    assert "pixabay-88686" in clipfilter.blocked_by_owner()  # the shipped list


def test_render_puts_filtered_and_blocked_clips_in_avoid(tmp_path, monkeypatch):
    import run as ap
    plan = {"videos": [{"slug": "short-08-x", "format": "short", "scenes": [{"text": "t", "queries": ["q"]}]}]}
    d = tmp_path / "daily/2027-01-06/08"
    d.mkdir(parents=True)
    pp = d / "plan.json"
    pp.write_text(json.dumps(plan))
    monkeypatch.setenv("PIXABAY_KEY", "k")
    monkeypatch.setattr(clipfilter, "search", lambda q, p, k: [("pixabay-9", "chroma key")])
    seen = {}

    def fake_node(cmd, **kw):
        seen["avoid"] = set(json.loads(pp.read_text())["videos"][0]["scenes"][0]["avoid"])
        return type("R", (), {"returncode": 0})()
    monkeypatch.setattr(ap.subprocess, "run", fake_node)
    ap.render_videos(pp, tmp_path, "2027-01-06")
    assert {"pixabay-9", "pixabay-88686"} <= seen["avoid"]


def test_relevance_matches_the_renderer():
    assert clipfilter.relevance("woman phone cafe", "woman using phones in a cafe") == 0.75  # using misses
    assert clipfilter.relevance("x", "the of") == 0.0


def test_recent_clip_is_reused_only_where_nothing_fresh_matches():
    results = {
        "piggy bank on desk": [("pixabay-old", "piggy bank desk coins")],              # only a recent match
        "coins in jar": [("pixabay-old2", "coins jar"), ("pixabay-new", "coins jar money")],  # fresh exists
        "snowball rolling": [("pixabay-snow", "snowball flower bush")],               # weak -> never allowed
    }
    v = {"format": "long", "scenes": [{"queries": ["piggy bank on desk"]}, {"queries": ["coins in jar"]},
                                      {"queries": ["snowball rolling", "piggy bank on desk"]}]}
    fake = lambda q, p, k: results.get(q, [])
    recent = {"pixabay-old", "pixabay-old2", "pixabay-snow"}
    allow = clipfilter.recent_to_allow(v, {"pixabay": "k"}, set(), recent, searcher=fake)
    assert allow == {"pixabay-old"}
    assert clipfilter.recent_to_allow(v, {"pixabay": "k"}, {"pixabay-old"}, recent, searcher=fake) == set()  # banned stays out
    assert clipfilter.recent_to_allow(v, {"pixabay": ""}, set(), recent, searcher=fake) == set()  # no keys


def test_render_lets_a_good_recent_clip_back_in(tmp_path, monkeypatch):
    import run as ap
    old = tmp_path / "daily/2027-01-05/08"
    old.mkdir(parents=True)
    (old / "plan.json").write_text(json.dumps({"videos": [{"slug": "a", "scenes": [{"clip": "pixabay-old"}, {"clip": "pixabay-other"}]}]}))
    d = tmp_path / "daily/2027-01-06/08"
    d.mkdir(parents=True)
    pp = d / "plan.json"
    pp.write_text(json.dumps({"videos": [{"slug": "long-08-x", "format": "long",
                                          "scenes": [{"text": "t", "queries": ["piggy bank"]}]}]}))
    monkeypatch.setenv("PIXABAY_KEY", "k")
    monkeypatch.setattr(clipfilter, "search", lambda q, p, k: [("pixabay-old", "piggy bank")])
    seen = {}

    def fake_node(cmd, **kw):
        seen["avoid"] = set(json.loads(pp.read_text())["videos"][0]["scenes"][0].get("avoid", []))
        return type("R", (), {"returncode": 0})()
    monkeypatch.setattr(ap.subprocess, "run", fake_node)
    ap.render_videos(pp, tmp_path, "2027-01-06")
    assert "pixabay-old" not in seen["avoid"] and "pixabay-other" in seen["avoid"]


def test_animated_scenes_are_not_searched():
    calls = []
    v = {"format": "long", "scenes": [{"queries": ["a"]}, {"queries": ["b"], "visual": {"type": "number", "value": 1}}]}
    clipfilter.bad_clips(v, {"pixabay": "k"}, searcher=lambda q, p, k: calls.append(q) or [])
    assert "b" not in calls and "a" in calls
