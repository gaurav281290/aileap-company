"""scripts/export_repo.sh must copy the project into a clean folder with nothing secret or heavy."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_PARTS = {".chrome-aileap", ".venv", "node_modules", "kids", "mapstory", "archive", "jobs", "cache", "logs"}


def test_export_excludes_secrets(tmp_path):
    dest = tmp_path / "out"
    subprocess.run(["bash", str(ROOT / "scripts/export_repo.sh"), str(dest)], check=True)
    files = [p.relative_to(dest) for p in dest.rglob("*") if p.is_file()]
    assert files, "export produced nothing"
    for rel in files:
        parts = set(rel.parts)
        assert not parts & FORBIDDEN_PARTS, rel
        assert rel.suffix != ".mp4", rel
        assert rel.name != "config.json" or rel.parts[0] != "studio", rel
        assert not rel.name.startswith(".chrome"), rel
    assert (dest / "studio/scripts/make_videos.mjs").is_file()
    assert (dest / "pipeline/upload.py").is_file()
    assert (dest / "uploads.csv").is_file()
    plans = list(dest.glob("daily/**/plan.json"))
    assert plans, "plan history should be kept"


PRIVATE_FILE = ROOT / "tests/private_strings.local"  # local only, never exported


def test_export_has_no_private_details(tmp_path):
    import pytest
    if not PRIVATE_FILE.exists():
        pytest.skip("no local private_strings.local (only checked on the owner's Mac)")
    PRIVATE_STRINGS = [l.strip() for l in PRIVATE_FILE.read_text().splitlines() if l.strip()]
    dest = tmp_path / "out"
    subprocess.run(["bash", str(ROOT / "scripts/export_repo.sh"), str(dest)], check=True)
    for p in dest.rglob("*"):
        if p.is_file():
            text = p.read_text(errors="ignore").lower()
            for s in PRIVATE_STRINGS:
                assert s.lower() not in text, f"{s} in {p.relative_to(dest)}"
