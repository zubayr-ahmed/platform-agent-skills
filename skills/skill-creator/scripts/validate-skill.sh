#!/usr/bin/env bash
set -euo pipefail

# validate-skill.sh — Automated QA validator for SKILL.md files.
# Usage: ./scripts/validate-skill.sh <path/to/SKILL.md>

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <path/to/SKILL.md>" >&2
  exit 2
fi

TARGET="$1"

if [[ -d "$TARGET" ]]; then
  TARGET="${TARGET%/}/SKILL.md"
fi

if [[ ! -f "$TARGET" ]]; then
  echo "FAIL: File not found: $TARGET" >&2
  exit 1
fi

python3 - "$TARGET" <<'PYEOF'
import os
import re
import sys

skill_path = os.path.abspath(sys.argv[1])
skill_dir = os.path.dirname(skill_path)

with open(skill_path, "r", encoding="utf-8") as f:
    content = f.read()

lines = content.splitlines()
errors = []
warnings = []

def ok(msg):
    print(f"  [PASS] {msg}")

def fail(msg):
    errors.append(msg)
    print(f"  [FAIL] {msg}")

def warn(msg):
    warnings.append(msg)
    print(f"  [WARN] {msg}")

print(f"Validating: {skill_path}")
print("-" * 60)

# 1. Parse YAML frontmatter
fm_match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", content, re.DOTALL)
if not fm_match:
    fail("Missing or malformed YAML frontmatter (must start and end with '---').")
    fm_text = ""
else:
    ok("YAML frontmatter delimiters present.")
    fm_text = fm_match.group(1)

# Extract name
parent_dir_name = os.path.basename(skill_dir)
name_match = re.search(r"^name:\s*(.+)$", fm_text, re.MULTILINE)
if not name_match:
    fail("Frontmatter missing required 'name' field.")
    skill_name = ""
else:
    skill_name = name_match.group(1).strip().strip('"').strip("'")
    if re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", skill_name) and len(skill_name) <= 64:
        ok(f"Check 1 — Name '{skill_name}' is valid kebab-case (<= 64 chars).")
    else:
        fail(f"Check 1 — Name '{skill_name}' must be kebab-case (a-z, 0-9, hyphens, <= 64 chars).")
    if parent_dir_name == skill_name:
        ok(f"Spec Check — Name '{skill_name}' matches parent directory name.")
    else:
        fail(f"Spec Check — Name '{skill_name}' does not match parent directory '{parent_dir_name}' (agentskills.io/specification).")

# Check recognized top-level frontmatter keys (agentskills.io/specification)
allowed_fm_keys = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
for fm_line in fm_text.splitlines():
    key_m = re.match(r"^([A-Za-z0-9_-]+):", fm_line)
    if key_m:
        k = key_m.group(1)
        if k not in allowed_fm_keys:
            warn(f"Spec Check — Unrecognized frontmatter field '{k}' (allowed: {', '.join(sorted(allowed_fm_keys))}).")

# Check optional compatibility field length (<= 500 chars)
compat_match = re.search(r"^compatibility:\s*(.+)$", fm_text, re.MULTILINE)
if compat_match:
    compat_val = compat_match.group(1).strip().strip('"').strip("'")
    if len(compat_val) <= 500:
        ok(f"Spec Check — 'compatibility' length is {len(compat_val)} (<= 500 chars).")
    else:
        fail(f"Spec Check — 'compatibility' length is {len(compat_val)} (exceeds 500-char spec limit).")

# Extract description (supports single-line and folded/literal multiline YAML)
desc = ""
desc_lines = []
fm_lines = fm_text.splitlines()
i = 0
while i < len(fm_lines):
    line = fm_lines[i]
    m = re.match(r"^description:\s*(.*)$", line)
    if m:
        val = m.group(1).strip()
        if val in (">", "|", ">-", "|-", ""):
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith(" ") or fm_lines[i].startswith("\t") or fm_lines[i].strip() == ""):
                desc_lines.append(fm_lines[i].strip())
                i += 1
            desc = " ".join(x for x in desc_lines if x)
        else:
            desc = val.strip('"').strip("'")
        break
    i += 1

if not desc:
    fail("Check 2 — Frontmatter missing required 'description' field.")
else:
    words = re.findall(r"\b\w+\b", desc)
    word_count = len(words)
    if word_count >= 50:
        ok(f"Check 2a — Description word count is {word_count} (>= 50).")
    else:
        fail(f"Check 2a — Description has only {word_count} words (minimum 50 required).")

    if len(desc) <= 1024:
        ok(f"Spec Check — Description length is {len(desc)} chars (<= 1024 spec limit).")
    else:
        fail(f"Spec Check — Description length is {len(desc)} chars (exceeds 1024-char agentskills.io spec limit).")

    if re.search(r"\b(do not use|don't use|not for|never use)\b", desc, re.IGNORECASE):
        ok("Check 2b — Description includes explicit negative boundaries.")
    else:
        fail("Check 2b — Description missing explicit negative boundaries (e.g., 'DO NOT use this for...').")

    if re.match(r"^(I |We |My )", desc):
        fail("Check 2c — Description should be written in third person, not first person.")
    else:
        ok("Check 2c — Description uses third-person voice.")

# 3. Line budget (Progressive disclosure)
line_count = len(lines)
if line_count <= 500:
    ok(f"Check 9 — Line count is {line_count} (<= 500 lines).")
else:
    fail(f"Check 9 — Line count is {line_count} (exceeds 500-line progressive disclosure limit).")

# 4. Secret & PII scan
secret_patterns = [
    ("AWS Access Key", r"AKIA[0-9A-Z]{16}"),
    ("OpenAI / Anthropic Key", r"sk-(?:ant-)?[A-Za-z0-9_-]{20,}"),
    ("Google API Key", r"AIza[0-9A-Za-z_-]{35}"),
    ("GitHub Token", r"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})"),
    ("Slack Token", r"xox[baprs]-[0-9A-Za-z-]{10,}"),
    ("Stripe Secret Key", r"sk_(?:live|test)_[0-9A-Za-z]{24,}"),
    ("Private Key Block", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    ("Database URL with Credentials", r"(?:postgres|mysql|mongodb|redis)://[^:\s]+:[^@\s]+@"),
]

secret_hits = []
for label, pat in secret_patterns:
    for idx, line in enumerate(lines, start=1):
        if re.search(pat, line):
            secret_hits.append((idx, label))

if not secret_hits:
    ok("Check 6 — Zero exposed secret/credential patterns detected.")
else:
    for idx, label in secret_hits:
        fail(f"Check 6 — Potential {label} detected on line {idx}.")

# 5. Internal relative file references (references/, scripts/, assets/)
raw_refs = sorted(set(re.findall(r"`((?:references|scripts|assets)/[A-Za-z0-9._/-]+)`", content)))
ref_matches = [r for r in raw_refs if "..." not in r and not r.endswith("/")]
missing_refs = []
for rel_path in ref_matches:
    full_path = os.path.join(skill_dir, rel_path)
    if not os.path.exists(full_path):
        missing_refs.append(rel_path)

if not ref_matches:
    warn("Check 10 — No companion references/, scripts/, or assets/ links found.")
elif not missing_refs:
    ok(f"Check 10 — All {len(ref_matches)} referenced companion file(s) exist.")
else:
    for rel_path in missing_refs:
        fail(f"Check 10 — Referenced file does not exist: {rel_path}")

# 6. Structural section checks (advisory / required sections)
if re.search(r"^##\s+Before You Begin", content, re.MULTILINE):
    ok("Check 7 — 'Before You Begin' prerequisites section present.")
else:
    warn("Check 7 — Consider adding a '## Before You Begin' prerequisites section.")

if re.search(r"^##\s+Edge Cases", content, re.MULTILINE):
    ok("Check 5 — 'Edge Cases' section present.")
else:
    warn("Check 5 — Consider adding a '## Edge Cases' section with >= 3 recovery scenarios.")

print("-" * 60)
print(f"Summary: {len(errors)} failure(s), {len(warnings)} warning(s)")

sys.exit(1 if errors else 0)
PYEOF
