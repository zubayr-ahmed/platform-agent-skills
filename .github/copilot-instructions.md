# Copilot Instructions

## Repository overview

This repository is a catalog of portable Markdown-based AI agent skills, not a conventional application package. The primary implementation surface is `skills/<skill-name>/`, where each skill is a self-contained directory built for the open Agent Skills Specification.

The repository has two main code paths:

- `skills/skill-creator/` defines the workflow for drafting and QA-checking new skills. It contains the executable skill validator and a 10-point QA rubric.
- `skills/terraform-module-creator/` defines a workflow for scaffolding standardized combined GCP Terraform module repositories. Its detailed standards live in `references/`, and its reusable repository skeleton lives in `assets/skeleton/`.

`install.sh` discovers directories under `skills/` that contain `SKILL.md`, then copies the skill's `SKILL.md`, `references/`, `scripts/`, and `assets/` directories into an agent-specific skills directory. Evaluation suites under `evals/` are repository metadata and are not copied by the installer.

## Build, validation, and test commands

There is no package build, dependency manifest, or conventional test runner in this repository.

List discovered skills:

```bash
./install.sh --list
```

Preview an installation or one skill without changing files:

```bash
./install.sh --dry-run
./install.sh --dry-run --skill skill-creator --platform local
```

Install or uninstall through the repository installer:

```bash
./install.sh
./install.sh --skill terraform-module-creator --platform claude
./install.sh --skill terraform-module-creator --uninstall
```

Run the skill validator for one skill:

```bash
./skills/skill-creator/scripts/validate-skill.sh ./skills/skill-creator/SKILL.md
./skills/skill-creator/scripts/validate-skill.sh ./skills/terraform-module-creator/SKILL.md
```

The validator target may also be a skill directory:

```bash
./skills/skill-creator/scripts/validate-skill.sh ./skills/skill-creator
```

Validate all skills in one pass:

```bash
for skill in skills/*/SKILL.md; do
  ./skills/skill-creator/scripts/validate-skill.sh "$skill" || exit 1
done
```

Check shell syntax before changing installer or helper scripts:

```bash
bash -n install.sh
bash -n skills/skill-creator/scripts/validate-skill.sh
```

The JSON files in `skills/*/evals/evals.json` are evaluation datasets plus expected trigger and functional behavior. There is currently no executable eval harness in the repository; when changing a skill, review and update the relevant eval cases manually and run the mechanical `validate-skill.sh` check.

## Skill structure and conventions

- Create each skill as `skills/<skill-name>/SKILL.md`; `<skill-name>` must be lowercase kebab-case and must match the frontmatter `name` and parent directory.
- Keep `SKILL.md` at 500 lines or fewer. Put detailed tables, patterns, schemas, and templates in `references/` or `assets/`, and executable behavior in `scripts/`.
- The frontmatter requires `name` and `description`. Optional recognized fields are `license`, `compatibility`, `metadata`, and `allowed-tools`.
- Follow the repository QA rules in `skills/skill-creator/references/qa-rubric.md`:
  - descriptions should be third-person, at least 50 words, include at least five trigger phrases, and state explicit negative boundaries;
  - workflows use atomic numbered actions and explicit `IF <condition> -> <action>` branches;
  - include prerequisites and at least three actionable edge cases;
  - contain no credentials or PII, and use `<placeholder>` or `$ENV_VAR` substitutes.
- Use relative companion links in `SKILL.md` for `references/`, `scripts/`, and `assets/`; every referenced file must exist or be scheduled for creation.
- Update the Available Skills table in `README.md` when adding or renaming a skill.
- Copy existing `assets/SKILL.template.md` or `template/SKILL.md` when starting a new skill instead of inventing a separate layout.

## Installer behavior

- `install.sh` accepts repeated `--skill` selections, `--platform`, `--target`, `--dry-run`, `--uninstall`, and `--list`.
- Platform presets map to `~/.agents/skills`, `~/.gemini/antigravity/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.cursor/skills`, or the local `./.agents/skills` directory.
- Custom targets are skill parent directories; the installer adds the skill name beneath that target.
- Preserve `set -euo pipefail` and the existing discovery/target resolution flow when editing the installer.

## Terraform module skill conventions

When working on `skills/terraform-module-creator/` or content generated from it:

- Use the skeleton in `assets/skeleton/` and the standards in `references/module-standards.md`.
- Generated repositories use `modules/<submodule>/`, `examples/`, `tests/`, and `.github/` workflow/documentation configuration.
- Put every constrained variable check in `variables.tf`, and put cross-variable or policy assertions in `validations.tf`, not in `main.tf`.
- Add `iam.tf` only for resources that support GCP IAM. Keep the access shape `list(map(list(string)))`, restrict principals to Google Groups and Service Accounts, translate logical keys through `local.role_map`/`custom_role_map`, and use non-authoritative `*_iam_member` resources.
- Update documentation workflow working directories when submodules are added or removed.
