#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="draw-uml-visual-paradigm"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$SCRIPT_DIR/skills/$SKILL_NAME"

TARGET="all"
DRY_RUN=0
HOME_ROOT="${HOME}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target|-t)
      TARGET="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --home-root)
      HOME_ROOT="${2:-}"
      shift 2
      ;;
    -h|--help)
      cat <<EOF
Usage: ./install.sh [--target all|claude|codex|antigravity|gemini|cursor|windsurf|copilot|agents] [--dry-run] [--home-root PATH]
EOF
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 2
      ;;
  esac
done

if [[ ! -f "$SOURCE_DIR/SKILL.md" ]]; then
  echo "Skill source not found at: $SOURCE_DIR" >&2
  exit 1
fi

declare -a DESTS=()
add_dest() {
  local d="$1"
  local existing
  for existing in "${DESTS[@]:-}"; do
    [[ "$existing" == "$d" ]] && return 0
  done
  DESTS+=("$d")
}

add_for_target() {
  case "$1" in
    claude)      add_dest "$HOME_ROOT/.claude/skills/$SKILL_NAME" ;;
    codex)
      add_dest "$HOME_ROOT/.codex/skills/$SKILL_NAME"
      add_dest "$HOME_ROOT/.agents/skills/$SKILL_NAME"
      ;;
    antigravity) add_dest "$HOME_ROOT/.gemini/config/skills/$SKILL_NAME" ;;
    gemini)      add_dest "$HOME_ROOT/.gemini/skills/$SKILL_NAME" ;;
    cursor)      add_dest "$HOME_ROOT/.cursor/skills/$SKILL_NAME" ;;
    windsurf)    add_dest "$HOME_ROOT/.codeium/windsurf/skills/$SKILL_NAME" ;;
    copilot)     add_dest "$HOME_ROOT/.copilot/skills/$SKILL_NAME" ;;
    agents)      add_dest "$HOME_ROOT/.agents/skills/$SKILL_NAME" ;;
    all)
      for t in claude codex antigravity gemini cursor windsurf copilot; do
        add_for_target "$t"
      done
      ;;
    *)
      echo "Invalid target: $1" >&2
      exit 2
      ;;
  esac
}

add_for_target "$TARGET"

for dest in "${DESTS[@]}"; do
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DRY-RUN] Would install $SKILL_NAME -> $dest"
    continue
  fi
  mkdir -p "$(dirname "$dest")"
  rm -rf "$dest"
  cp -R "$SOURCE_DIR" "$dest"
  echo "[INSTALLED] $dest"
done

if [[ "$DRY_RUN" -eq 0 ]]; then
  echo ""
  echo "Done. Ensure Pillow is installed in Python: pip install pillow"
fi
