#!/usr/bin/env bash
set -euo pipefail

# install.sh — Install the `skill-creator` skill into an agent's skills directory.

SKILL_NAME="skill-creator"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PLATFORM="agents"
CUSTOM_TARGET=""
DRY_RUN=false
UNINSTALL=false

usage() {
  cat <<EOF
Usage: ./install.sh [OPTIONS]

Install (or uninstall) the '${SKILL_NAME}' skill into your AI agent's skills directory.

Options:
  -p, --platform <name>   Target platform preset (default: agents)
                          Choices:
                            agents      -> ~/.agents/skills/${SKILL_NAME}
                            antigravity -> ~/.gemini/antigravity/skills/${SKILL_NAME}
                            claude      -> ~/.claude/skills/${SKILL_NAME}
                            codex       -> ~/.codex/skills/${SKILL_NAME}
                            cursor      -> ~/.cursor/skills/${SKILL_NAME}
                            local       -> ./.agents/skills/${SKILL_NAME}
  -t, --target <dir>      Install into a custom skills parent directory
                          (installs to <dir>/${SKILL_NAME})
  -n, --dry-run           Show what would be done without modifying files
  -u, --uninstall         Remove the installed '${SKILL_NAME}' directory
  -h, --help              Show this help message

Examples:
  ./install.sh
  ./install.sh --platform claude
  ./install.sh --platform antigravity
  ./install.sh --target ./my-project/skills
  ./install.sh --platform agents --uninstall
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -p|--platform)
      [[ $# -lt 2 ]] && { echo "Error: --platform requires an argument." >&2; exit 2; }
      PLATFORM="$2"
      shift 2
      ;;
    -t|--target)
      [[ $# -lt 2 ]] && { echo "Error: --target requires an argument." >&2; exit 2; }
      CUSTOM_TARGET="$2"
      shift 2
      ;;
    -n|--dry-run)
      DRY_RUN=true
      shift
      ;;
    -u|--uninstall)
      UNINSTALL=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

resolve_base_dir() {
  if [[ -n "$CUSTOM_TARGET" ]]; then
    echo "${CUSTOM_TARGET%/}"
    return
  fi

  case "$PLATFORM" in
    agents)      echo "${HOME}/.agents/skills" ;;
    antigravity) echo "${HOME}/.gemini/antigravity/skills" ;;
    claude)      echo "${HOME}/.claude/skills" ;;
    codex)       echo "${HOME}/.codex/skills" ;;
    cursor)      echo "${HOME}/.cursor/skills" ;;
    local)       echo "${PWD}/.agents/skills" ;;
    *)
      echo "Error: Unsupported platform '${PLATFORM}'." >&2
      echo "Valid choices: agents, antigravity, claude, codex, cursor, local" >&2
      exit 2
      ;;
  esac
}

BASE_DIR="$(resolve_base_dir)"
DEST_DIR="${BASE_DIR}/${SKILL_NAME}"

if [[ "$UNINSTALL" == true ]]; then
  if [[ ! -d "$DEST_DIR" ]]; then
    echo "Nothing to remove: ${DEST_DIR} does not exist."
    exit 0
  fi
  if [[ "$DRY_RUN" == true ]]; then
    echo "[dry-run] Would remove: ${DEST_DIR}"
  else
    rm -rf "$DEST_DIR"
    echo "Uninstalled ${SKILL_NAME} from ${DEST_DIR}"
  fi
  exit 0
fi

# Verify required source files exist
if [[ ! -f "${SCRIPT_DIR}/SKILL.md" ]]; then
  echo "Error: SKILL.md not found in ${SCRIPT_DIR}" >&2
  exit 1
fi

ITEMS=("SKILL.md" "references" "scripts" "assets")

if [[ "$DRY_RUN" == true ]]; then
  echo "[dry-run] Would create directory: ${DEST_DIR}"
  for item in "${ITEMS[@]}"; do
    if [[ -e "${SCRIPT_DIR}/${item}" ]]; then
      echo "[dry-run] Would copy ${SCRIPT_DIR}/${item} -> ${DEST_DIR}/${item}"
    fi
  done
  exit 0
fi

mkdir -p "$DEST_DIR"

for item in "${ITEMS[@]}"; do
  if [[ -e "${SCRIPT_DIR}/${item}" ]]; then
    rm -rf "${DEST_DIR:?}/${item}"
    cp -R "${SCRIPT_DIR}/${item}" "${DEST_DIR}/${item}"
  fi
done

if [[ -d "${DEST_DIR}/scripts" ]]; then
  chmod +x "${DEST_DIR}/scripts/"*.sh 2>/dev/null || true
fi

echo "Installed ${SKILL_NAME} to: ${DEST_DIR}"
echo ""
echo "Verify with:"
echo "  \"${DEST_DIR}/scripts/validate-skill.sh\" \"${DEST_DIR}/SKILL.md\""
