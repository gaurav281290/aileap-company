"""The office: charter, agents, prompts and permissions must say what the approved design says."""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EMPLOYEES = ["research", "writer", "producer", "growth"]
OWNER_DECISIONS = ["platform", "posting limits", "money", "identity", "permissions", "monetization", "strike"]


def frontmatter(p: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", p.read_text(), re.S)
    assert m, f"{p.name} has no frontmatter"
    return dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)


def test_each_employee_agent_is_defined():
    for name in EMPLOYEES:
        fm = frontmatter(REPO / ".claude/agents" / f"{name}.md")
        assert fm["name"].strip() == name
        assert fm["description"].strip()


def test_each_agent_keeps_a_playbook():
    for name in EMPLOYEES:
        assert f"company/playbooks/{name}.md" in (REPO / ".claude/agents" / f"{name}.md").read_text()
    for name in EMPLOYEES + ["manager", "publisher"]:
        assert (REPO / "company/playbooks" / f"{name}.md").is_file()


def test_charter_states_limits_and_owner_decisions():
    text = (REPO / "company/CHARTER.md").read_text().lower()
    assert "at most 5 native x posts" in text
    assert "1 short" in text and "1 long" in text
    for item in OWNER_DECISIONS:
        assert item in text, item


def test_every_rhythm_has_a_manager_prompt():
    for rhythm in ["production", "scouts", "weekly"]:
        text = (REPO / ".claude/prompts" / f"{rhythm}.md").read_text()
        assert "company/CHARTER.md" in text
        assert "company/LOG.md" in text


def test_permissions_are_narrow():
    allow = json.loads((REPO / ".claude/settings.json").read_text())["permissions"]["allow"]
    assert "Bash(node studio/scripts/make_videos.mjs:*)" in allow
    for rule in allow:
        assert rule not in ("Bash", "Bash(*)", "Bash(*:*)"), rule
        assert not rule.startswith(("Bash(rm", "Bash(curl", "Bash(sudo", "Bash(git push")), rule


def test_agents_cannot_edit_what_they_can_run():
    perms = json.loads((REPO / ".claude/settings.json").read_text())["permissions"]
    for rule in ["Edit(company/tools/**)", "Write(company/tools/**)", "Edit(studio/**)", "Write(studio/**)",
                 "Edit(.claude/**)", "Write(.claude/**)", "Read(//proc/**)", "Read(.git/**)",
                 "Edit(company/decisions.json)", "Write(company/decisions.json)", "Edit(company/state.json)",
                 "Write(company/state.json)", "Edit(company/published/**)", "Write(company/published/**)"]:
        assert rule in perms["deny"], rule
    assert not any(r.startswith("Bash(cd ") or r.startswith("Bash(tail") for r in perms["allow"])


def test_state_file_starts_clean():
    assert json.loads((REPO / "company/state.json").read_text()) == {"telegram_offset": 0}
    assert json.loads((REPO / "company/decisions.json").read_text()) == {"next": 1, "items": {}}


def test_manager_step_gets_no_github_or_telegram_secrets():
    import yaml
    for rhythm in ["production", "scouts", "weekly"]:
        wf = yaml.safe_load((REPO / f".github/workflows/{rhythm}.yml").read_text())
        job = wf["jobs"]["run"]
        assert not any(k in str(job.get("env", {})) for k in ["TELEGRAM", "GH_TOKEN", "secrets."]), rhythm
        manager = next(s for s in job["steps"] if s.get("id") == "manager")
        assert set(manager["env"]) <= {"CLAUDE_CODE_OAUTH_TOKEN", "PIXABAY_KEY", "COVERR_KEY", "PEXELS_KEY"}
        checkout = job["steps"][0]
        assert checkout["with"]["persist-credentials"] is False
