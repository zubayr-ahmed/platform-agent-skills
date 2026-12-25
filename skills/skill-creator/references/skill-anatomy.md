# Skill Anatomy Reference (Agent Skills Specification)

This guide aligns with the open **Agent Skills Specification** ([https://agentskills.io/specification](https://agentskills.io/specification)) so every generated `SKILL.md` is portable across compliant AI coding agents (Antigravity, Claude Code, Codex, Cursor, etc.).

---

## 1. Directory Layout

Every skill is a self-contained directory whose name matches the `name` field in frontmatter:

```text
<skill-name>/
├── SKILL.md              # Required: YAML frontmatter + Markdown instructions (< 500 lines)
├── scripts/              # Optional: executable helper/validation scripts
├── references/           # Optional: detailed docs, rubrics, schemas loaded on demand
├── assets/               # Optional: templates, boilerplate, static files
└── evals/                # Optional (custom): evaluation test cases & grading rubrics
```

---

## 2. `SKILL.md` Frontmatter Fields (`agentskills.io/specification`)

```yaml
---
name: my-skill-name
description: >
  Third-person summary of what the skill accomplishes and when the agent should
  load it. Include at least 5 natural trigger phrases users actually say.
  End with explicit negative boundaries: DO NOT use this for X, Y, or Z.
license: MIT
compatibility: Requires git and python3 (optional, max 500 chars)
metadata:
  author: platform-team
  version: "1.0.0"
# allowed-tools: Read Grep Bash  # Optional (experimental), space-separated tool names
---
```

### Field Constraints

| Field | Required | Spec Constraints |
| --- | --- | --- |
| `name` | **Yes** | 1–64 chars; lowercase ASCII `a-z`, `0-9`, and single hyphens `-` only (`^[a-z0-9]+(-[a-z0-9]+)*$`); no leading, trailing, or consecutive hyphens; **must match the parent directory name**. |
| `description` | **Yes** | Non-empty, **<= 1024 characters** (our QA rubric also requires **>= 50 words**, third-person voice, 5+ trigger phrases, and explicit negative boundaries). |
| `license` | No | SPDX license identifier (e.g., `MIT`, `Apache-2.0`) or reference to a bundled license file. |
| `compatibility` | No | **<= 500 characters**; declares environment requirements (intended agent/product, required CLIs, system packages, or network access). |
| `metadata` | No | Arbitrary key-value mapping (string keys to string values) such as `author`, `version`, or `spec`. |
| `allowed-tools` | No *(Experimental)* | Space-separated list of pre-approved tools the skill is authorized to invoke. |

---

## 3. Core Markdown Sections

### Title & Overview
- `# Skill: <name>` followed by 1–2 sentences summarizing what goes in, what comes out, and any safety/QA guarantees.

### Before You Begin
- List required CLIs, APIs, permissions, files, or environment variables.
- Clearly distinguish required items from `**Optional:**` items.

### Workflow
- Numbered sequential steps.
- **One atomic action per step.** Avoid packing 3–4 operations into a single bullet.
- **Explicit decision points:** Use `IF <condition> -> <action>` so branches are unambiguous.
- **Parameterization:** Never hardcode user-specific paths, repo names, or IDs; use `<placeholder>` tokens.

### Quality Standard (or Output Format)
- Define what a "good" output looks like (format, required fields, tone, constraints).
- List explicit anti-patterns to avoid.

### Edge Cases
- Document at least 3 realistic failure modes:
  1. Missing, empty, or malformed input.
  2. Missing prerequisite or external tool failure.
  3. Ambiguous or out-of-scope user request.

---

## 4. Progressive Disclosure

Keep `SKILL.md` lean and scannable (**under 500 lines**):
- **Metadata (~100 tokens):** `name` and `description` are loaded at startup for all installed skills.
- **Instructions (< 500 lines):** `SKILL.md` body is loaded only when the skill is triggered.
- **Resources (on demand):** Move long reference tables, schemas, or templates into `references/` or `assets/`, and deterministic automation into `scripts/`.
