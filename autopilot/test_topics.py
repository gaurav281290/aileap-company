"""Tests for the fresh-topic fetcher (python3 -m pytest autopilot -q)."""
import datetime as dt
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import topics  # noqa: E402

NOW = dt.datetime(2027, 1, 2, 12, tzinfo=dt.timezone.utc)
RSS = b"""<?xml version="1.0"?><rss><channel>
<item><title>New iPhone scam steals passwords from users</title><link>https://a.example/1</link><pubDate>Sat, 02 Jan 2027 08:00:00 GMT</pubDate></item>
<item><title>Senate votes on AI bill</title><link>https://a.example/2</link><pubDate>Sat, 02 Jan 2027 09:00:00 GMT</pubDate></item>
<item><title>Old AI story</title><link>https://a.example/3</link><pubDate>Mon, 28 Dec 2026 09:00:00 GMT</pubDate></item>
<item><title>Gardening tips for winter</title><link>https://a.example/4</link><pubDate>Sat, 02 Jan 2027 10:00:00 GMT</pubDate></item>
</channel></rss>"""
ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>iPhone scam steals passwords, warns Apple users</title><link rel="alternate" href="https://b.example/1"/><published>2027-01-02T10:00:00Z</published></entry>
</feed>"""


def cfg():
    return topics.load_config()


def test_parses_rss_and_atom():
    assert [s["link"] for s in topics.parse(RSS, "A")] == [f"https://a.example/{i}" for i in range(1, 5)]
    a = topics.parse(ATOM, "B")[0]
    assert a["link"] == "https://b.example/1" and a["date"].year == 2027


def test_rank_keeps_fresh_on_topic_and_merges_same_story():
    stories = topics.parse(RSS, "A") + topics.parse(ATOM, "B")
    ranked = topics.rank(stories, cfg(), NOW)
    assert len(ranked) == 1  # politics, old and off-topic dropped; two sources merged
    assert ranked[0]["also"] and set(ranked[0]["subjects"]) >= {"phones", "scams & security"}


def test_already_sent_links_are_skipped(tmp_path):
    (tmp_path / "company/ideas").mkdir(parents=True)
    (tmp_path / "company/ideas/2027-01-01.md").write_text("1. x\n   <https://a.example/1>\n   <https://b.example/1>\n")
    seen = topics.already_sent(tmp_path, "2027-01-02")
    assert topics.rank(topics.parse(RSS, "A") + topics.parse(ATOM, "B"), cfg(), NOW, seen) == []
    assert topics.already_sent(tmp_path, "2027-01-01") == set()  # same-day re-run lists again


def test_broken_feed_does_not_stop_the_rest(tmp_path, monkeypatch):
    monkeypatch.setenv("AILEAP_ROOT", str(tmp_path))
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    def fetcher(url):
        if "techcrunch" in url:
            return RSS
        raise OSError("down")
    assert topics.main(["2027-01-02"], fetcher=fetcher, now=NOW) == 0
    md = (tmp_path / "company/ideas/2027-01-02.md").read_text()
    assert "iPhone scam" in md and "Feeds that failed" in md


def test_telegram_text_is_short_and_has_links():
    ranked = topics.rank(topics.parse(RSS, "A"), cfg(), NOW)
    msg = topics.render_telegram("2027-01-02", ranked)
    assert "https://a.example/1" in msg and len(msg) < 4000


def test_hostile_feed_content_is_dropped_or_cleaned():
    assert topics.clean_link("https://x.example/a?utm=1#f") == "https://x.example/a"
    assert topics.clean_link("https://news.ycombinator.com/item?id=123&x=1") == "https://news.ycombinator.com/item?id=123"
    assert topics.clean_link("https://x.example/a\n::set-env name=X::1") is None
    assert topics.clean_link("javascript:alert(1)") is None
    assert topics.clean_link("https://x.example/" + "A" * 40) is None
    assert topics.clean_title("AI scam\n::warning::boom") is None
    assert topics.clean_title("iPhone api_key=abc leak") is None
    assert topics.clean_title("New  iPhone\tscam") == "New iPhone scam"


def test_userinfo_links_markdown_and_token_prefixes_are_rejected(tmp_path):
    assert topics.clean_link("https://trusted.example@evil.example/a") is None
    assert topics.clean_link("https://user:pw@x.example/a") is None
    assert topics.clean_link("https://X.example:8443/a") == "https://x.example:8443/a"
    assert topics.clean_title("Leak of ghp_abc123 token") is None
    assert topics.clean_title("New key AKIAIOSFODNN7EXAMPLE found") is None
    t = topics.clean_title("Click [here](https://evil.example) <b>now</b> `x`")
    assert t and not any(c in t for c in "[]()<>`") and "evil" not in t
    f = tmp_path / "company/ideas/2027-01-01.md"
    f.parent.mkdir(parents=True)
    f.write_text("1. **title <https://inline.example/x>** — A\n   <https://real.example/1>\n")
    assert topics.already_sent(tmp_path, "2027-01-02") == {"https://real.example/1"}


def test_secret_scan_drops_the_list_not_the_run(tmp_path, monkeypatch):
    monkeypatch.setenv("AILEAP_ROOT", str(tmp_path))
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setattr(topics, "secret_scan_ok", lambda p: False)
    assert topics.main(["2027-01-02"], fetcher=lambda u: RSS, now=NOW) == 0
    assert "dropped" in (tmp_path / "company/ideas/2027-01-02.md").read_text()


def test_ideas_are_made_once_a_day(tmp_path, monkeypatch):
    monkeypatch.setenv("AILEAP_ROOT", str(tmp_path))
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    calls = []
    fetcher = lambda url: calls.append(url) or RSS
    assert topics.main(["2027-01-02"], fetcher=fetcher, now=NOW) == 0
    n = len(calls)
    assert topics.main(["2027-01-02"], fetcher=fetcher, now=NOW) == 0
    assert len(calls) == n  # second run the same day fetches and sends nothing
    assert topics.main(["2027-01-02", "--force"], fetcher=fetcher, now=NOW) == 0 and len(calls) > n
