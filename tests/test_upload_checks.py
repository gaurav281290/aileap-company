import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import upload  # noqa: E402


def test_verify_and_limit_screens_are_recognised():
    assert upload.blocking_screen("Upload videos | Verify it's you | To continue, we need to confirm") == "Verify it's you"
    assert upload.blocking_screen("Daily upload limit reached") == "Daily upload limit reached"
    assert upload.blocking_screen("Upload videos | Select files") is None


def test_publish_confirmation_is_recognised():
    assert upload.publish_confirmed("Video published | Share a link")
    assert upload.publish_confirmed("Video processing | will be public")
    assert upload.publish_confirmed("Video scheduled | Mar 5")
    assert not upload.publish_confirmed("Upload videos | Visibility | Publish")
    assert not upload.publish_confirmed("This video is in a draft state")


def test_video_id_from_links():
    assert upload.video_id("https://youtu.be/_cNvrBsozdg") == "_cNvrBsozdg"
    assert upload.video_id("https://youtube.com/shorts/yaSOf9u6de0") == "yaSOf9u6de0"
