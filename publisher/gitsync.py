"""Git steps for the publisher machines that can never wedge: a tick killed halfway leaves
modified record files, and a plain `git pull --rebase` would then refuse forever."""
from __future__ import annotations

import subprocess
from pathlib import Path


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def _commit_owned(root: Path, owned: list[str], message: str) -> None:
    _git(root, "add", "--", *owned)
    if _git(root, "diff", "--cached", "--quiet").returncode != 0:
        _git(root, "commit", "-qm", message)


def _pull(root: Path) -> bool:
    if _git(root, "pull", "-q", "--rebase", "--autostash").returncode == 0:
        return True
    _git(root, "rebase", "--abort")
    return False


def prepare(root: Path, owned: list[str]) -> bool:
    """Commit any leftover owned files from an interrupted tick, then pull. True if up to date."""
    if (Path(root) / ".git" / "rebase-merge").exists() or (Path(root) / ".git" / "rebase-apply").exists():
        _git(root, "rebase", "--abort")
    _commit_owned(root, owned, "publisher: records from an interrupted tick")
    return _pull(root)


def publish(root: Path, owned: list[str], message: str) -> bool:
    """Commit owned files and push, rebasing on top of others' work. True if pushed."""
    _commit_owned(root, owned, message)
    for _ in range(3):
        if _pull(root) and _git(root, "push", "-q").returncode == 0:
            return True
    return False
