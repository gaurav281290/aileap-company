import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import chrome  # noqa: E402


def test_linux_starts_profile_on_port_when_not_listening(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(chrome, "is_listening", lambda port: len(calls) > 0)
    monkeypatch.setattr(chrome, "_spawn", lambda cmd, env: calls.append((cmd, env)))
    monkeypatch.setenv("AILEAP_PROFILES", str(tmp_path))
    chrome.ensure_chrome("x", 9335, platform="linux")
    cmd, env = calls[0]
    assert cmd[0] == "google-chrome"
    assert f"--user-data-dir={tmp_path / 'x'}" in cmd
    assert "--remote-debugging-port=9335" in cmd
    assert "--remote-debugging-address=127.0.0.1" in cmd
    assert env["DISPLAY"] == ":99"


def test_already_listening_does_nothing(monkeypatch):
    monkeypatch.setattr(chrome, "is_listening", lambda port: True)
    monkeypatch.setattr(chrome, "_spawn", lambda cmd, env: (_ for _ in ()).throw(AssertionError("spawned")))
    chrome.ensure_chrome("youtube", 9333, platform="linux")


def test_mac_uses_yt_chrome_script(monkeypatch):
    ran = []
    monkeypatch.setattr(chrome.subprocess, "run", lambda cmd, check: ran.append(cmd))
    chrome.ensure_chrome("youtube", 9333, platform="darwin")
    assert ran and ran[0][0].endswith("pipeline/yt_chrome.sh")


def test_stop_uses_end_of_options_before_the_pattern(monkeypatch):
    ran = []
    monkeypatch.setattr(chrome.subprocess, "run", lambda cmd, **k: ran.append(cmd) or _Done(1))
    chrome.stop_chrome(9333, platform="linux")
    assert ran[0][:3] == ["pkill", "-f", "--"] and ran[0][3] == "--remote-debugging-port=9333"


class _Done:
    def __init__(self, returncode):
        self.returncode = returncode


def test_stop_waits_until_chrome_is_gone(monkeypatch):
    alive = [0, 0, 1]  # pgrep: found, found, gone
    ran = []
    monkeypatch.setattr(chrome.time, "sleep", lambda s: None)
    monkeypatch.setattr(chrome.subprocess, "run",
                        lambda cmd, **k: ran.append(cmd) or _Done(alive.pop(0) if cmd[0] == "pgrep" else 0))
    chrome.stop_chrome(9333, platform="linux")
    assert alive == [] and not any("-9" in c for c in ran)
