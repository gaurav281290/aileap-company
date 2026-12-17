#!/usr/bin/env bash
# Copy the AiLeap project into <dest> for the public GitHub repo.
# Only code, docs, branding and plan history go out: never browser profiles, keys,
# virtualenvs, node_modules, caches, rendered videos, or the other channels' folders.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?usage: export_repo.sh <dest>}"
mkdir -p "$DEST"

rsync -a --prune-empty-dirs \
  --exclude='.git/' --exclude='.chrome-*' --exclude='.venv/' --exclude='node_modules/' \
  --exclude='__pycache__/' --exclude='.pytest_cache/' --exclude='.DS_Store' \
  --exclude='studio/cache/' --exclude='studio/whisper.cpp/' --exclude='studio/config.json' \
  --exclude='jobs/' --exclude='*.mp4' --exclude='*.wav' --exclude='.superpowers/' --exclude='*.local' \
  --exclude='/pipeline/HOURLY_TASK.md' --exclude='/docs/2026-12-18-aileap-company-design.md' \
  --exclude='/docs/superpowers/' \
  --include='/branding/***' --include='/docs/***' --include='/pipeline/***' \
  --include='/studio/***' --include='/tests/***' --include='/scripts/***' \
  --include='/company/***' --include='/publisher/***' --include='/.github/***' \
  --include='/.claude/' --include='/.claude/agents/***' --include='/.claude/prompts/***' \
  --include='/.claude/settings.json' \
  --include='/daily/' --include='/daily/**/' --include='/daily/**/plan.json' --include='/daily/**/topics.md' \
  --include='/uploads.csv' --include='/niches.md' --include='/README.md' \
  --include='/.gitignore' --include='/.gitleaks.toml' \
  --exclude='*' \
  "$SRC/" "$DEST/"

# Plans and task docs store absolute Mac paths: make them relative to the repo root.
find "$DEST/daily" "$DEST/pipeline" -type f \( -name 'plan.json' -o -name '*.md' \) -print0 |
  xargs -0 perl -pi -e "s#\Q$SRC/\E##g; s#\Q$SRC\E#.#g"

# Drop internal run notes (they can name the owner's other accounts).
python3 - "$DEST" <<'PY'
import json, sys, pathlib
for p in pathlib.Path(sys.argv[1], "daily").rglob("plan.json"):
    d = json.loads(p.read_text())
    for v in d.get("videos", []):
        for k in [k for k in v if k.endswith("_note")]:
            del v[k]
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
PY
