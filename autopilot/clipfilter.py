"""Keep unsuitable stock clips out of autopilot videos (no AI).

Before a video is rendered, this runs the same stock searches the renderer will run
(studio/scripts/footage.mjs: Pexels, Coverr, Pixabay) and lists every clip whose tags contain
a word from BAD_TAGS (green screens, pandemic scenes, blurred footage, mockups). Those ids, plus
the owner's own list in autopilot/blocked_clips.json, go into the renderer's "avoid" list.

Without API keys (e.g. on a laptop) the searches are skipped and only blocked_clips.json applies.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLOCKED_FILE = HERE / "blocked_clips.json"
BAD_TAGS = ["green screen", "greenscreen", "chroma", "chromakey", "chroma key", "mockup", "mock up",
            "covid", "covid19", "covid-19", "coronavirus", "corona virus", "pandemic", "quarantine",
            "face mask", "facemask", "blurred", "blurry", "out of focus"]
RENDERER_FALLBACKS = ["person using laptop", "people walking city"]  # always tried by footage.mjs
ID_RE = re.compile(r"^(pexels|pixabay|coverr)-[A-Za-z0-9_-]{1,40}$")


def looks_bad(tags: str) -> bool:
    t = " " + re.sub(r"[^a-z0-9-]+", " ", (tags or "").lower()) + " "
    return any(f" {w} " in t for w in BAD_TAGS)


def blocked_by_owner(path: Path = BLOCKED_FILE) -> set[str]:
    if not path.exists():
        return set()
    try:
        data = json.loads(path.read_text())
    except ValueError:
        print(f"clipfilter: {path.name} is not valid JSON, ignored", file=sys.stderr)
        return set()
    return {c for c in data.get("clips", {}) if isinstance(c, str) and ID_RE.match(c)}


def _get(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "aileap-autopilot/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def search(query: str, portrait: bool, keys: dict) -> list[tuple[str, str]]:
    """[(clip id, tags)] from the same three searches the renderer makes. Errors -> fewer results."""
    q = urllib.parse.quote(query)
    out: list[tuple[str, str]] = []
    if keys.get("pexels"):
        try:
            d = _get(f"https://api.pexels.com/videos/search?query={q}&per_page=15&orientation={'portrait' if portrait else 'landscape'}",
                     {"Authorization": keys["pexels"]})
            for v in d.get("videos", []):
                slug = (v.get("url") or "").split("/video/")[-1]
                out.append((f"pexels-{v.get('id')}", re.sub(r"[-/\d]+", " ", slug)))
        except Exception:
            pass
    if keys.get("coverr"):
        try:
            d = _get(f"https://api.coverr.co/videos?query={q}&page_size=25&urls=true&api_key={keys['coverr']}")
            for h in d.get("hits", []):
                tags = h.get("tags")
                tags = " ".join(tags) if isinstance(tags, list) else str(tags or "")
                out.append((f"coverr-{h.get('id')}", f"{h.get('title', '')} {h.get('description', '')} {tags}"))
        except Exception:
            pass
    if keys.get("pixabay"):
        try:
            d = _get(f"https://pixabay.com/api/videos/?key={keys['pixabay']}&q={q}&per_page=40&safesearch=true&video_type=film")
            for h in d.get("hits", []):
                out.append((f"pixabay-{h.get('id')}", h.get("tags", "")))
        except Exception:
            pass
    return out


def bad_clips(video: dict, keys: dict, searcher=None, cache: dict | None = None) -> set[str]:
    """Ids of clips this video's searches could pick that have unsuitable tags."""
    searcher = searcher or search
    if not any(keys.values()):
        return set()
    cache = {} if cache is None else cache
    portrait = video.get("format") != "long"
    queries = []
    for s in video.get("scenes", []):
        queries += s.get("queries", [])
    queries += video.get("fallbackQueries", []) + RENDERER_FALLBACKS
    bad = set()
    for q in dict.fromkeys(queries):
        key = (q, portrait)
        if key not in cache:
            cache[key] = searcher(q, portrait, keys)
        bad.update(cid for cid, tags in cache[key] if looks_bad(tags))
    return bad
