#!/usr/bin/env bash
# Install Froggy Bottom Line as a Claude Code skill.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/froggy-bottom-line"

echo "Installing Froggy Bottom Line"
echo "  from: $SRC"
echo "  to:   $DEST"

if ! command -v python3 >/dev/null 2>&1; then
  echo "error: python3 is required but not on PATH." >&2
  exit 1
fi
if ! python3 -c "import openpyxl" >/dev/null 2>&1; then
  echo "note: openpyxl is missing. Install it with:  python3 -m pip install openpyxl" >&2
fi

mkdir -p "$(dirname "$DEST")"
rm -rf "$DEST"
mkdir -p "$DEST"
for item in SKILL.md README.md LICENSE scripts references config examples; do
  [ -e "$SRC/$item" ] && cp -R "$SRC/$item" "$DEST/"
done
chmod +x "$DEST"/scripts/*.py 2>/dev/null || true

echo
echo "Done. In Claude Code, try:"
echo "  \"prepare this Screaming Frog export for the client\""
