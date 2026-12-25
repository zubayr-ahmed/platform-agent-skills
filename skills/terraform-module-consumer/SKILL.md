---
name: terraform-module-consumer
description: Guides an agent through using the tf-module-scaffolder MCP server to create a new GitHub repository that consumes a pinned core Terraform module such as tf-bigquery-module. Use when a user asks to create a BigQuery dataset repo, scaffold a Terraform consumer repository, provision resources from the core module, generate a tf-<team>-bigquery-<env> repo, or reference the core Terraform module from a new repo. Covers gathering required inputs, validating them, previewing generated files, and creating the repo with explicit confirmation. DO NOT use this for applying Terraform, edit the core module itself, author new Terraform modules (use terraform-module-creator), or manage existing consumer repositories.
license: MIT
compatibility: Requires the tf-module-scaffolder MCP server (mcp/tf-module-scaffolder) and GITHUB_TOKEN in the server environment.
---

# Terraform Module Consumer

Creates a new GitHub repo whose Terraform references a core module at a pinned tag, using the `tf-module-scaffolder` MCP tools.

## Before You Begin

- MCP server `tf-module-scaffolder` is configured (see `mcp/tf-module-scaffolder/README.md`).
- `GITHUB_TOKEN` (repo-create scope) is set in the **server** environment. Never ask the user to paste it into chat.

## Workflow

1. Call `list_modules`. IF the requested module is missing -> tell the user which modules exist and stop.
2. Choose the version: ask the user, defaulting to the newest tag. IF no tags exist -> stop; the module must be tagged.
3. Call `get_module_spec(module, version)` and read every variable, its type, whether it is required, and its validation messages.
4. Collect from the user: `team`, `env`, `project_id`, GitHub `owner`, and each resource's required variables. Optionally `region`, `state_bucket`, `state_prefix`.
5. IF `state_bucket` is not given -> state that a placeholder will be written and must be replaced before `terraform init`.
6. Build the config: `{team, env, project_id, state_bucket?, resources: {"<submodule>": [{...}]}}`.
7. Call `validate_config_tool`. IF `valid` is false -> fix each error with the user and repeat this step.
8. Call `preview_repo`. Show the repo name, warnings, and `main.tf`; ask for explicit approval.
9. IF the user approves -> call `create_repo` with `confirm=true`. ELSE adjust the config and return to step 7.
10. Report the repo URL (or PR URL if `open_pr=true`) and remind the user that CI never runs `terraform apply`.

## Rules

- `access` members must be Google Groups or Service Accounts. Never accept `user:`, `domain:`, `allUsers`, or `allAuthenticatedUsers`.
- Never invent values for required variables; ask the user.
- Never call `create_repo` with `confirm=true` before the user approved the preview.

## Edge Cases

- **Repo already exists:** `create_repo` refuses to overwrite; propose a different `team`/`env` or ask the user to remove it.
- **`GITHUB_TOKEN` missing or lacks scope:** report the error, ask the user to fix the server environment, and do not retry in a loop.
- **Unknown or untagged ref:** `get_module_spec` fails; call `list_modules` and pick a listed tag.
- **Conflicting settings** (e.g. `delete_contents_on_destroy` with `deletion_policy=PREVENT`): surface the validator message and ask which to keep.
- **Several resources in one repo:** add multiple entries under `resources`; dataset IDs must be unique.

## Output

The repo `tf-<team>-<module>-<env>` containing `main.tf`, `backend.tf`, `providers.tf`, `versions.tf`, `variables.tf`, `terraform.tfvars`, `outputs.tf`, `README.md`, `.gitignore`, and `.github/workflows/terraform.yml`.
