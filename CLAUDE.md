# Claude Instructions

## Repository overview

This is a catalog of portable Markdown-based AI agent skills, not a conventional application package. The main implementation surface is `skills/<skill-name>/`.

- `skills/skill-creator/` contains skill authoring instructions, a 10-point QA rubric, evaluation data, and `scripts/validate-skill.sh`.
- `skills/terraform-module-creator/` contains Terraform module authoring instructions, detailed references, evaluation data, and a reusable skeleton under `assets/skeleton/`.
- `skills/terraform-module-consumer/` is the agent workflow for the `mcp/tf-module-scaffolder/` MCP server (Python, stdio), which scaffolds GitHub repos consuming a pinned core Terraform module. Test it with `cd mcp/tf-module-scaffolder && .venv/bin/pytest -q` (create the venv with `pip install -e ".[dev]"`).
- `skills/changelog/` contains a single `SKILL.md` for generating release notes and changelog entries.
- `spec/agent-skills-spec.md` and `template/SKILL.md` hold the spec reference and the new-skill template.
- `install.sh` discovers directories under `skills/` containing `SKILL.md` and copies `SKILL.md`, `references/`, `scripts/`, and `assets/` to an agent-specific skills directory.

## Validation and installer commands

There is no package build or conventional test runner.

```bash
./install.sh --list
./install.sh --dry-run
./install.sh --dry-run --skill skill-creator --platform local
./install.sh
./install.sh --skill terraform-module-creator --platform claude
./install.sh --skill terraform-module-creator --uninstall
```

Validate one skill:

```bash
./skills/skill-creator/scripts/validate-skill.sh ./skills/skill-creator/SKILL.md
./skills/skill-creator/scripts/validate-skill.sh ./skills/terraform-module-creator/SKILL.md
```

A skill directory can also be passed to the validator:

```bash
./skills/skill-creator/scripts/validate-skill.sh ./skills/skill-creator
```

Validate all skills:

```bash
for skill in skills/*/SKILL.md; do
  ./skills/skill-creator/scripts/validate-skill.sh "$skill" || exit 1
done
```

Check shell syntax:

```bash
bash -n install.sh
bash -n skills/skill-creator/scripts/validate-skill.sh
```

Evaluation data is stored in `skills/*/evals/evals.json`. It currently has no executable harness, so review and update the relevant cases manually when changing skill behavior.

## Skill conventions

- A skill directory must be named `skills/<skill-name>/`, and the frontmatter `name` must use lowercase kebab-case and match that directory.
- Keep `SKILL.md` under 500 lines. Put detailed tables, patterns, schemas, and templates in `references/` or `assets/`; put executable automation in `scripts/`.
- Required frontmatter fields are `name` and `description`. Recognized optional fields are `license`, `compatibility`, `metadata`, and `allowed-tools`.
- Descriptions must be third-person, at least 50 words, include at least five trigger phrases, and state explicit negative boundaries.
- Workflows use atomic numbered steps and explicit `IF <condition> -> <action>` branches.
- Include prerequisites and at least three concrete edge cases.
- Do not expose credentials or PII. Use `<placeholder>` or `$ENV_VAR` values.
- Every relative `references/`, `scripts/`, or `assets/` link must exist or be scheduled for creation.
- Update the Available Skills table in `README.md` when adding or renaming a skill.
- Prefer `template/SKILL.md` or `skills/skill-creator/assets/SKILL.template.md` when creating a new skill.

## Installer behavior

`install.sh` supports repeated `--skill` selections, `--platform`, `--target`, `--dry-run`, `--uninstall`, and `--list`. Platform presets cover `agents`, `antigravity`, `claude`, `codex`, `cursor`, and `local`; custom targets receive `<target>/<skill-name>`.

Preserve `set -euo pipefail` and the existing discovery, platform resolution, and item-copy behavior when editing the installer.

## Terraform module conventions

- Use `skills/terraform-module-creator/assets/skeleton/` and `references/module-standards.md`.
- Generated repositories use `modules/<submodule>/`, `examples/`, `tests/`, and `.github/` workflow/documentation configuration.
- Put per-variable constraints in `variables.tf` and cross-variable or policy assertions in `validations.tf`, not in `main.tf`.
- Add `iam.tf` only when the resource supports GCP IAM.
- Keep `var.access` as `list(map(list(string)))`, allow only Google Groups and Service Accounts, translate logical keys through `local.role_map`/`custom_role_map`, and use non-authoritative `*_iam_member` resources.
- Keep documentation workflow working directories synchronized with all submodules.
