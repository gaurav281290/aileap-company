import importlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))


def load(monkeypatch, root=None):
    if root is None:
        monkeypatch.delenv("AILEAP_ROOT", raising=False)
    else:
        monkeypatch.setenv("AILEAP_ROOT", root)
    import pipeline.paths as paths
    return importlib.reload(paths)


def test_root_from_env(monkeypatch):
    assert load(monkeypatch, "/tmp/x").ROOT == Path("/tmp/x")


def test_root_defaults_to_repo(monkeypatch):
    assert load(monkeypatch).ROOT == REPO


def test_no_hardcoded_home_paths():
    for f in list((REPO / "pipeline").glob("*.py")) + list((REPO / "pipeline").glob("*.sh")):
        assert "/Users/" not in f.read_text(), f.name
