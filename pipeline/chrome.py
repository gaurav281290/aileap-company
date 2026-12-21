"""Start or stop the signed-in Chrome profile that upload.py / post_x.py drive over CDP.

Mac: the existing AiLeap Chrome window (pipeline/yt_chrome.sh, port 9333).
Linux (VPS): google-chrome on the Xvfb display :99, one profile per platform under
AILEAP_PROFILES (default /opt/aileap-publisher/profiles), debugging on 127.0.0.1 only.
"""
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def is_listening(port: int) -> bool:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2)
        return True
    except OSError:
        return False


def _spawn(cmd: list[str], env: dict) -> None:
    subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def ensure_chrome(profile: str, port: int, platform: str = sys.platform) -> None:
    if platform == "darwin":
        subprocess.run([str(ROOT / "pipeline/yt_chrome.sh")], check=True)
        return
    if is_listening(port):
        return
    profiles = Path(os.environ.get("AILEAP_PROFILES", "/opt/aileap-publisher/profiles"))
    env = {**os.environ, "DISPLAY": os.environ.get("AILEAP_DISPLAY", ":99")}
    _spawn([
        "google-chrome", f"--user-data-dir={profiles / profile}", f"--remote-debugging-port={port}",
        "--remote-debugging-address=127.0.0.1", "--no-first-run", "--no-default-browser-check",
        "--disable-dev-shm-usage", "--window-size=1280,900",
        # less memory, so an upload stays inside the service's limit
        "--disable-extensions", "--disable-component-extensions-with-background-pages",
        "--disable-background-networking", "about:blank",
    ], env)
    for _ in range(30):
        if is_listening(port):
            return
        time.sleep(1)
    raise RuntimeError(f"Chrome profile {profile} did not start on port {port}")


def stop_chrome(port: int, platform: str = sys.platform) -> None:
    if platform == "darwin":
        return
    pattern = f"--remote-debugging-port={port}"
    subprocess.run(["pkill", "-f", "--", pattern], check=False)
    # Wait until it is really gone: a new Chrome on a profile still in use exits at once.
    for _ in range(20):
        if subprocess.run(["pgrep", "-f", "--", pattern], check=False, stdout=subprocess.DEVNULL).returncode:
            return
        time.sleep(1)
    subprocess.run(["pkill", "-9", "-f", "--", pattern], check=False)
    time.sleep(1)
