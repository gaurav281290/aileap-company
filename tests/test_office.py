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
    for rule in ["Edit(company/tools/**)", "Edit(studio/**)", "Edit(.claude/**)", "Edit(.github/**)",
                 "Edit(publisher/**)", "Edit(pipeline/**)", "Edit(scripts/**)", "Read(//proc/**)", "Read(.git/**)",
                 "Edit(company/decisions.json)", "Edit(company/state.json)", "Edit(company/published/**)"]:
        assert rule in perms["deny"], rule
    # Claude Code only checks Edit(...) for file writes; Write(...) path rules are silently ignored.
    assert not any(r.startswith("Write(") for r in perms["allow"] + perms["deny"])
    assert not any(r.startswith("Bash(cd ") or r.startswith("Bash(tail") for r in perms["allow"])


def test_ci_marks_the_workspace_trusted():
    assert "hasTrustDialogAccepted" in (REPO / "scripts/ci_setup.sh").read_text()


def test_state_files_are_well_formed():
    state = json.loads((REPO / "company/state.json").read_text())
    assert isinstance(state["telegram_offset"], int)
    assert set(state) <= {"telegram_offset", "released", "resumes"}
    assert isinstance(state.get("released", {}), dict)
    dec = json.loads((REPO / "company/decisions.json").read_text())
    assert isinstance(dec["next"], int) and isinstance(dec["items"], dict)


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


def test_run_details_are_written_into_the_prompt():
    for rhythm in ["production", "scouts", "weekly"]:
        wf = (REPO / f".github/workflows/{rhythm}.yml").read_text()
        assert "envsubst '$RUN_DATE $RUN_HOUR $DRY_RUN'" in wf, rhythm
        assert "RUN RESULT: complete" in wf, rhythm  # outcome comes from the Manager's own verdict
    assert "Environment:" not in (REPO / ".claude/prompts/production.md").read_text()


def test_finish_step_guards():
    sh = (REPO / "scripts/ci_finish.sh").read_text()
    assert "gitleaks protect --staged" in sh
    assert "finish_run.py" in sh
    assert 'OUTCOME="failure (push)"' in sh
    import yaml
    wf = yaml.safe_load((REPO / ".github/workflows/production.yml").read_text())
    manager = next(s for s in wf["jobs"]["run"]["steps"] if s.get("id") == "manager")
    assert manager["timeout-minutes"] <= 55


def test_producer_marks_checked_and_manager_resumes_unfinished_runs():
    assert '"checked": true' in (REPO / ".claude/agents/producer.md").read_text()
    assert "last 24 hours" in (REPO / ".claude/prompts/production.md").read_text()


def test_one_weak_video_does_not_fail_the_run():
    prompt = " ".join((REPO / ".claude/prompts/production.md").read_text().split())
    assert "at least one video passed" in prompt
    producer = (REPO / ".claude/agents/producer.md").read_text()
    assert '"weak_frames": []' in producer
    assert "you accept its remaining" not in producer
