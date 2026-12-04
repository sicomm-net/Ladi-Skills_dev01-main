#!/bin/bash
# Install all skills in +skills/ to .agents/skills/ (or specified destination)
set -euo pipefail
root="$(git rev-parse --show-toplevel 2>/dev/null || dirname "$(dirname "$(dirname "$0")")")"
dest="${1:-$root/.agents/skills}"

if command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
    PY_BIN="python3"
else
    PY_BIN="python"
fi

"$PY_BIN" "$root/+skills/b00_install-scripts/install-skills.py" --target "$dest"
