# Platform Agent Skills

A modular collection of portable, reusable AI agent skills following the open Agent Skills structure (`<skill-name>/SKILL.md`), complete with automated QA validation, evaluation suites, and a multi-skill installer.

---

## Available Skills

| Skill | Status | Description |
| --- | --- | --- |
| [`skill-creator`](./skill-creator/SKILL.md) | Ready | Creates complete, reusable `SKILL.md` files from completed sessions, existing workflows, or guided interviews with 10-point automated QA and secret scanning. |
| [`terraform-module-creator`](./terraform-module-creator/SKILL.md) | Ready | Scaffolds combined GCP Terraform module repositories (`modules/<submodule>/`, `examples/`, `tests/`, CI workflows) with per-variable & `validations.tf` checks and group/SA-only `iam.tf` role translation. |

---

## Installation

`install.sh` automatically discovers every skill directory containing a `SKILL.md`.

```bash
# List available skills in this repository
./install.sh --list

# Install ALL skills (default target: ~/.agents/skills/)
./install.sh

# Install a specific skill
./install.sh --skill skill-creator
./install.sh --skill terraform-module-creator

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

1. Create a new kebab-case directory at the repository root (e.g., `my-new-skill/`).
2. Add a `SKILL.md` (you can copy [`skill-creator/assets/SKILL.template.md`](./skill-creator/assets/SKILL.template.md) or invoke `skill-creator` to generate it).
3. Optionally add `references/`, `scripts/`, `assets/`, and `evals/` inside the new skill directory.
4. Validate your new skill with the bundled QA validator:

```bash
./skill-creator/scripts/validate-skill.sh ./my-new-skill/SKILL.md
```

5. Add a row to the **Available Skills** table above. `install.sh` will discover it automatically.

---

## Repository Structure

```text
.
├── README.md                          # Repository catalog & quickstart
├── install.sh                         # Multi-skill auto-discovering installer
├── .gitignore
├── skill-creator/
│   ├── SKILL.md
│   ├── assets/SKILL.template.md
│   ├── references/
│   ├── scripts/validate-skill.sh
│   └── evals/
└── terraform-module-creator/
    ├── SKILL.md
    ├── assets/
    │   ├── README.md
    │   └── skeleton/                  # Reusable tf-module-template skeleton files
    ├── references/
    │   ├── module-standards.md
    │   ├── validation-patterns.md
    │   └── iam-patterns.md
    └── evals/evals.json
```
