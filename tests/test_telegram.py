import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "company/tools"))
import telegram  # noqa: E402
import proposals  # noqa: E402

OWNER = 111


@pytest.fixture
def office(tmp_path, monkeypatch):
    (tmp_path / "company/published").mkdir(parents=True)
    (tmp_path / "company/state.json").write_text(json.dumps({"telegram_offset": 0}))
    (tmp_path / "company/PROPOSALS.md").write_text("# Proposals\n")
    (tmp_path / "company/decisions.json").write_text(json.dumps({"next": 1, "items": {}}))
    monkeypatch.setenv("AILEAP_ROOT", str(tmp_path))
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", str(OWNER))
    sent = []
    monkeypatch.setattr(telegram, "_call", lambda method, payload: sent.append((method, payload)) or {"ok": True, "result": []})
    return tmp_path, sent


def updates(*msgs):
    return [{"update_id": i + 10, "message": {"chat": {"id": chat}, "text": text}} for i, (chat, text) in enumerate(msgs)]


def test_send_splits_long_text(office):
    _, sent = office
    telegram.send("x" * 9000)
    assert [m for m, _ in sent] == ["sendMessage"] * 3
    assert all(p["chat_id"] == str(OWNER) for _, p in sent)


def test_missing_token_does_not_raise(office, monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN")
    telegram.send("hello")  # warning only


def test_replies_from_other_chats_ignored(office, monkeypatch):
    monkeypatch.setattr(telegram, "_call", lambda m, p: {"ok": True, "result": updates((999, "approve 1"), (OWNER, "hi"))})
    texts, offset = telegram.read_replies(0)
    assert texts == ["hi"]
    assert offset == 12


def test_propose_then_approve(office, monkeypatch):
    root, sent = office
    n = proposals.propose("Add Threads", "More reach", "New platform")
    assert n == 1
    assert "## P1 — Add Threads (open)" in (root / "company/PROPOSALS.md").read_text()
    assert sent == []  # the Manager step has no Telegram token; Finish sends it
    assert proposals.notify() == [1]
    assert "approve 1" in sent[-1][1]["text"]
    assert proposals.notify() == []
    monkeypatch.setattr(telegram, "_call", lambda m, p: {"ok": True, "result": updates((OWNER, "Approve 1"))})
    assert proposals.apply_replies() == [(1, "approved")]
    text = (root / "company/PROPOSALS.md").read_text()
    assert "## P1 — Add Threads (approved" in text
    assert proposals.status(1) == "approved"
    assert json.loads((root / "company/state.json").read_text())["telegram_offset"] == 11


def test_hand_edited_markdown_does_not_approve(office):
    root, _ = office
    proposals.propose("Raise limits", "x", "y")
    md = root / "company/PROPOSALS.md"
    md.write_text(md.read_text().replace("(open)", "(approved 2026-12-18)"))
    assert proposals.status(1) == "open"


def test_newlines_in_fields_cannot_forge_headings(office):
    root, _ = office
    proposals.propose("A\n## P2 — fake (open)", "why\n## P3", "c")
    md = (root / "company/PROPOSALS.md").read_text()
    assert md.count("\n## P") == 1


def test_unknown_proposal_number_changes_nothing(office, monkeypatch):
    root, _ = office
    before = (root / "company/PROPOSALS.md").read_text()
    monkeypatch.setattr(telegram, "_call", lambda m, p: {"ok": True, "result": updates((OWNER, "approve 99"))})
    assert proposals.apply_replies() == []
    assert (root / "company/PROPOSALS.md").read_text() == before
    assert json.loads((root / "company/decisions.json").read_text())["items"] == {}


def test_resume_is_recorded_in_state_not_in_publisher_files(office, monkeypatch):
    root, _ = office
    status = root / "company/published/_status.x.json"
    status.write_text(json.dumps({"blocked": "login page", "at": "2026-12-18T05:00:00+07:00"}))
    monkeypatch.setattr(telegram, "_call", lambda m, p: {"ok": True, "result": updates((OWNER, "resume x"))})
    assert proposals.apply_replies() == [(0, "resume x")]
    assert json.loads(status.read_text())["blocked"] == "login page"  # the publisher clears its own file
    assert json.loads((root / "company/state.json").read_text())["resumes"]["x"] > "2026-12-18T05:00:00+07:00"


def test_setup_picks_latest_private_chat():
    sys.path.insert(0, str(REPO / "scripts"))
    import setup_telegram
    res = {"result": [
        {"update_id": 1, "message": {"chat": {"id": 5, "type": "private"}, "text": "/start"}},
        {"update_id": 2, "message": {"chat": {"id": -7, "type": "group"}, "text": "/start"}},
        {"update_id": 3, "message": {"chat": {"id": 8, "type": "private"}, "text": "/start"}},
    ]}
    assert setup_telegram.chat_id_from_updates(res) == 8
    assert setup_telegram.chat_id_from_updates(res, code="k3y") is None
    res["result"].append({"update_id": 4, "message": {"chat": {"id": 9, "type": "private"}, "text": "k3y"}})
    assert setup_telegram.chat_id_from_updates(res, code="k3y") == 9
    assert setup_telegram.chat_id_from_updates({"result": []}) is None


def test_vps_env_file_text():
    sys.path.insert(0, str(REPO / "scripts"))
    import setup_telegram
    assert setup_telegram.env_file_text("tok", 42) == "TELEGRAM_BOT_TOKEN=tok\nTELEGRAM_CHAT_ID=42\n"
