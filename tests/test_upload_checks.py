import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import upload  # noqa: E402


def test_verify_and_limit_screens_are_recognised():
    assert upload.blocking_screen("Upload videos | Verify it's you | To continue, we need to confirm") == "Verify it's you"
    assert upload.blocking_screen("Daily upload limit reached") == "Daily upload limit reached"
    assert upload.blocking_screen("Upload videos | Select files") is None
