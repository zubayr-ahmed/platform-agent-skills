#!/usr/bin/env bash
set -euo pipefail

# install.sh — Install one or all skills from this repository into an agent's skills directory.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="${SCRIPT_DIR}/skills"

PLATFORM="agents"
CUSTOM_TARGET=""
DRY_RUN=false
UNINSTALL=false
LIST_ONLY=false
SELECTED_SKILLS=()

discover_skills() {
  local dir
  for dir in "${SKILLS_DIR}"/*/; do
    [[ -d "$dir" ]] || continue
    if [[ -f "${dir}SKILL.md" ]]; then
      basename "$dir"
    fi
  done | sort
}

usage() {
  cat <<EOF
Usage: ./install.sh [OPTIONS]

Install (or uninstall) skills from this repository into your AI agent's skills directory.
Any subdirectory under skills/ containing a SKILL.md is automatically discovered.

Options:
  -s, --skill <name>      Install/uninstall a specific skill (repeatable).
                          If omitted, all discovered skills are selected.
  -a, --all               Install/uninstall all discovered skills (default).
  -l, --list              List all available skills in this repository and exit.
  -p, --platform <name>   Target platform preset (default: agents)
                          Choices:
                            agents      -> ~/.agents/skills/<skill>
                            antigravity -> ~/.gemini/antigravity/skills/<skill>
                            claude      -> ~/.claude/skills/<skill>
                            codex       -> ~/.codex/skills/<skill>
                            cursor      -> ~/.cursor/skills/<skill>
                            local       -> ./.agents/skills/<skill>
  -t, --target <dir>      Install into a custom skills parent directory
                          (installs to <dir>/<skill>)
  -n, --dry-run           Show what would be done without modifying files
  -u, --uninstall         Remove the selected skill(s) from the target directory
  -h, --help              Show this help message

Examples:
  ./install.sh --list
  ./install.sh                                          # Install all skills (default: agents)
  ./install.sh --skill skill-creator --platform claude  # Install one skill to Claude Code
  ./install.sh --skill skill-creator --skill terraform-module-creator
  ./install.sh --skill changelog
  ./install.sh --target ./my-project/skills --all
  ./install.sh --skill terraform-module-creator --uninstall
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -s|--skill)
      [[ $# -lt 2 ]] && { echo "Error: --skill requires an argument." >&2; exit 2; }
      SELECTED_SKILLS+=("$2")
      shift 2
      ;;
    -a|--all)
      SELECTED_SKILLS=()
      shift
      ;;
    -l|--list)
      LIST_ONLY=true
      shift
      ;;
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

AVAILABLE_SKILLS=()
while IFS= read -r s; do
  [[ -n "$s" ]] && AVAILABLE_SKILLS+=("$s")
done < <(discover_skills)

if [[ "$LIST_ONLY" == true ]]; then
  if [[ ${#AVAILABLE_SKILLS[@]} -eq 0 ]]; then
    echo "No skills found in ${SKILLS_DIR}."
    exit 0
  fi
  echo "Available skills (${#AVAILABLE_SKILLS[@]}):"
  for s in "${AVAILABLE_SKILLS[@]}"; do
    echo "  - ${s}"
  done
  exit 0
fi

if [[ ${#SELECTED_SKILLS[@]} -eq 0 ]]; then
  SELECTED_SKILLS=("${AVAILABLE_SKILLS[@]}")
fi

if [[ ${#SELECTED_SKILLS[@]} -eq 0 ]]; then
  echo "Error: No skills found to process." >&2
  exit 1
fi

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
ITEMS=("SKILL.md" "references" "scripts" "assets")

for skill_name in "${SELECTED_SKILLS[@]}"; do
  src_dir="${SKILLS_DIR}/${skill_name}"
  dest_dir="${BASE_DIR}/${skill_name}"

  if [[ "$UNINSTALL" == true ]]; then
    if [[ ! -d "$dest_dir" ]]; then
      echo "Nothing to remove: ${dest_dir} does not exist."
      continue
    fi
    if [[ "$DRY_RUN" == true ]]; then
      echo "[dry-run] Would remove: ${dest_dir}"
    else
      rm -rf "$dest_dir"
      echo "Uninstalled ${skill_name} from ${dest_dir}"
    fi
    continue
  fi

  if [[ ! -f "${src_dir}/SKILL.md" ]]; then
    echo "Error: Skill '${skill_name}' not found (missing ${src_dir}/SKILL.md)." >&2
    exit 1
  fi

  if [[ "$DRY_RUN" == true ]]; then
    echo "[dry-run] Would create directory: ${dest_dir}"
    for item in "${ITEMS[@]}"; do
      if [[ -e "${src_dir}/${item}" ]]; then
        echo "[dry-run] Would copy ${src_dir}/${item} -> ${dest_dir}/${item}"
      fi
    done
    continue
  fi

  mkdir -p "$dest_dir"
  for item in "${ITEMS[@]}"; do
    if [[ -e "${src_dir}/${item}" ]]; then
      rm -rf "${dest_dir:?}/${item}"
      cp -R "${src_dir}/${item}" "${dest_dir}/${item}"
    fi
  done

  if [[ -d "${dest_dir}/scripts" ]]; then
    chmod +x "${dest_dir}/scripts/"*.sh 2>/dev/null || true
  fi

  echo "Installed ${skill_name} -> ${dest_dir}"
done
