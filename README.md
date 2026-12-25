# Platform Agent Skills

A modular collection of portable, reusable AI agent skills built to the open **[Agent Skills Specification](https://agentskills.io/specification)** (`<skill-name>/SKILL.md`), complete with automated QA validation, evaluation suites, and a multi-skill installer.

---

## Specification Compliance

All skills in this repository conform to **[agentskills.io/specification](https://agentskills.io/specification)**:

- **Self-contained directories:** Each skill lives in a directory whose name matches its frontmatter `name` (`1–64` lowercase alphanumeric/hyphen characters).
- **Standard YAML frontmatter:** Required `name` and `description` (`<= 1024` chars), plus optional `license`, `compatibility` (`<= 500` chars), `metadata`, and `allowed-tools`.
- **Standard resource folders:** `scripts/`, `references/`, and `assets/` (plus `evals/` for test suites).
- **Progressive disclosure:** `SKILL.md` stays concise (`<= 500` lines); detailed rubrics, patterns, and templates are loaded on demand from `references/` and `assets/`.
- **Automated enforcement:** Verified by [`skills/skill-creator/scripts/validate-skill.sh`](./skills/skill-creator/scripts/validate-skill.sh).

---

## Available Skills

| Skill | Status | Description |
| --- | --- | --- |
| [`changelog`](./skills/changelog/SKILL.md) | Ready | Generates user-focused release notes from commits and updates changelog entries. |
| [`skill-creator`](./skills/skill-creator/SKILL.md) | Ready | Creates complete, reusable `SKILL.md` files from completed sessions, existing workflows, or guided interviews with 10-point automated QA and secret scanning. |
| [`terraform-module-creator`](./skills/terraform-module-creator/SKILL.md) | Ready | Scaffolds combined GCP Terraform module repositories (`modules/<submodule>/`, `examples/`, `tests/`, CI workflows) with per-variable & `validations.tf` checks and group/SA-only `iam.tf` role translation. |
| [`terraform-module-consumer`](./skills/terraform-module-consumer/SKILL.md) | Ready | Drives the `tf-module-scaffolder` MCP server to create a GitHub repo that consumes a pinned core Terraform module (e.g. tf-bigquery-module). |

---

## Installation

`install.sh` automatically discovers every skill directory under `skills/` containing a `SKILL.md`.

```bash
# List available skills in this repository
./install.sh --list

# Install ALL skills (default target: ~/.agents/skills/)
./install.sh

# Install a specific skill
./install.sh --skill skill-creator
./install.sh --skill terraform-module-creator
./install.sh --skill changelog

# Target a specific agent platform
./install.sh --platform antigravity   # ~/.gemini/antigravity/skills/<skill>
./install.sh --platform claude        # ~/.claude/skills/<skill>
./install.sh --platform codex         # ~/.codex/skills/<skill>
./install.sh --platform cursor        # ~/.cursor/skills/<skill>
./install.sh --platform local         # ./.agents/skills/<skill>

# Install to a custom directory
./install.sh --target ./my-project/skills

# Preview or uninstall
./install.sh --dry-run
./install.sh --skill terraform-module-creator --uninstall
```

---

## Adding a New Skill

1. Create a new kebab-case directory under `skills/` (e.g., `skills/my-new-skill/`).
2. Add a `SKILL.md` (you can copy [`skills/skill-creator/assets/SKILL.template.md`](./skills/skill-creator/assets/SKILL.template.md) or invoke `skill-creator` to generate it).
3. Optionally add `references/`, `scripts/`, `assets/`, and `evals/` inside the new skill directory.
4. Validate your new skill with the bundled QA validator:

```bash
./skills/skill-creator/scripts/validate-skill.sh ./skills/my-new-skill/SKILL.md
```

5. Add a row to the **Available Skills** table above. `install.sh` will discover it automatically.

---

## Repository Structure

```text
.
├── README.md                          # Repository catalog & quickstart
├── install.sh                         # Multi-skill auto-discovering installer
├── .gitignore
└── skills/
    ├── skill-creator/
    │   ├── SKILL.md
    │   ├── assets/SKILL.template.md
    │   ├── references/
    │   ├── scripts/validate-skill.sh
    │   └── evals/
    ├── changelog/
    │   └── SKILL.md
    └── terraform-module-creator/
        ├── SKILL.md
        ├── assets/
        │   ├── README.md
        │   └── skeleton/              # Reusable tf-module-template skeleton files
        ├── references/
        │   ├── module-standards.md
        │   ├── validation-patterns.md
        │   └── iam-patterns.md
        └── evals/evals.json
```
