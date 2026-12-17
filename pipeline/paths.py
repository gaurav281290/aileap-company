"""Project root: AILEAP_ROOT if set (GitHub runner, VPS), else the folder this repo lives in."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("AILEAP_ROOT") or Path(__file__).resolve().parents[1])
