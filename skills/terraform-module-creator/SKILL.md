---
name: terraform-module-creator
description: >
  Creates reusable, production-ready Google Cloud Terraform module repositories following the standard multi-submodule skeleton (modules/<submodule>/, examples/, tests/, .github/ workflows, and terraform-docs config). Trigger this when the user asks to create, scaffold, build, generate, or design a Terraform module or combined GCP service module—including phrases like "create a terraform module," "build a tf module for BigQuery," "scaffold a terraform module," "create submodules for dataset and table," "turn this HCL into a reusable module," or "generate terraform module files." DO NOT use this for running terraform apply or destroy, managing remote state, troubleshooting live GCP deployments, or non-Terraform IaC tools such as Pulumi, Ansible, or CloudFormation.
license: MIT
compatibility: Optional terraform CLI (>= 1.5.0) and terraform-docs for local validation and doc generation.
metadata:
  version: "1.0.0"
  spec: "https://agentskills.io/specification"
---

# Skill: terraform-module-creator

Creates a complete, standardized GCP Terraform module repository (combining related submodules such as `modules/dataset` and `modules/table` under one service repository) based on the `tf-module-template` skeleton. Enforces strict per-variable validations, cross-variable checks in `validations.tf`, and group/service-account-only IAM bindings in `iam.tf` with logical-to-GCP role translation.

---

## Before You Begin

This skill requires:
- The target GCP service and submodules to include (e.g., BigQuery -> `dataset`, `table`)
- Resource configuration details and required/optional inputs
- Whether each submodule's resource supports IAM, and any custom IAM role IDs if overriding default GCP roles
- **Optional:** `terraform` CLI (`terraform fmt`, `terraform validate`) for local verification
- **Optional:** `terraform-docs` CLI for regenerating submodule `README.md` files

---

## Workflow

1. **Confirm Module Scope & Submodules:**
   - Identify the overarching service repository name (e.g., `terraform-google-bigquery`) and the list of submodules to create under `modules/` (e.g., `modules/dataset`, `modules/table`).
   - IF the user's requirements are missing the target resource(s), submodule breakdown, or whether custom IAM roles are needed -> ask up to 3 concise clarifying questions before scaffolding.
2. **Scaffold the Repository Skeleton:**
   - Initialize the repository layout matching `references/module-standards.md` and `assets/skeleton/`:
     - Root files: `README.md`, `CHANGELOG.md`, `version.txt` (`v0.0.0`), `.gitignore`.
     - CI & Docs: `.github/docs/.terraform-docs.yml`, `.github/workflows/check-terraform.yml`, `.github/workflows/documentation.yml`.
     - Directories: `modules/<submodule>/`, `examples/<example>/`, `tests/`.
3. **Create Each Submodule Structure:**
   - Inside each `modules/<submodule>/`, create:
     - `versions.tf` (pinning `hashicorp/google >= 5.2.0` or the user-specified constraint)
     - `main.tf` (core resource definitions and locals)
     - `variables.tf` (typed inputs with descriptions and per-variable `validation` blocks)
     - `validations.tf` (cross-variable and policy validations)
     - `output.tf` (exported resource IDs, self-links, and key attributes)
     - `.terraform-docs/HEADER.md`, `.terraform-docs/DETAILS.md`, `.terraform-docs/FOOTER.md`, and `README.md`
4. **Author Variables & Per-Variable Validations (`variables.tf`):**
   - Follow `references/validation-patterns.md` to add a `validation {}` block to every variable that accepts constrained values (regex patterns, allowed enums, non-empty strings, valid GCP project/location/resource IDs, numeric ranges).
5. **Author Cross-Variable & Policy Validations (`validations.tf`):**
   - Place all multi-variable, conditional, or policy-level assertions in `validations.tf` using Terraform `check` blocks or `terraform_data` lifecycle `precondition` blocks (never mix cross-variable checks into `main.tf`).
6. **Add IAM Bindings (`iam.tf`) When Applicable:**
   - IF the submodule's GCP resource has an IAM resource (e.g., `google_bigquery_dataset_iam_member`, `google_bigquery_table_iam_member`) -> create `iam.tf` following `references/iam-patterns.md`:
     - Expose the `access` variable in the format `list(map(list(string)))` (e.g., `access = [{ ADMIN = ["group@domain.com"], READ = ["sa@proj.iam.gserviceaccount.com"] }]`).
     - Enforce **groups and service accounts only** (reject `user:`, `allUsers`, `allAuthenticatedUsers`, `domain:`).
     - Translate logical role keys (`ADMIN`, `WRITE`, `READ`, etc.) via `local.role_map` merged with an optional `custom_role_map` variable for custom or overridden roles.
     - Use **non-authoritative `*_iam_member` resources ONLY** (updates the IAM policy to grant a role to a new member while preserving all other existing members for that role on the resource; never use authoritative `*_iam_policy` or `*_iam_binding`), keyed deterministically via `for_each`.
   - OTHERWISE (the resource has no IAM resource) -> omit `iam.tf` and the `access` variable.
7. **Create Examples & Wire CI Workflows:**
   - Create at least one working example under `examples/<example>/main.tf` demonstrating how the submodule(s) are called (including an `access` example if IAM is enabled).
   - Update `.github/workflows/documentation.yml` so `working-dir` lists every created `modules/<submodule>` path.
   - Update `.github/workflows/check-terraform.yml` so `working-directory` points to the primary example directory.
   - Add a starter test stub under `tests/<service>_test.go`.
8. **Verify & Format:**
   - IF `terraform` CLI is installed -> run `terraform fmt -recursive` and `terraform validate` (with `terraform init -backend=false`) on each submodule and example.
   - Verify all items in the **Quality Standard** below before presenting the result.

---

## Quality Standard

A generated Terraform module repository MUST:
- Follow the exact skeleton from `references/module-standards.md` (`modules/<submodule>/`, `examples/`, `tests/`, `.github/docs/.terraform-docs.yml`, `.github/workflows/`).
- Include per-variable `validation {}` blocks in `variables.tf` for all constrained inputs and place cross-variable/policy checks in `validations.tf`.
- Include `iam.tf` if and only if the resource supports IAM, accepting the `access` format (`[{ ADMIN = [...], READ = [...] }]`), restricting principals to groups and service accounts only, translating logical role names to GCP predefined or custom IAM roles, and using **non-authoritative `*_iam_member` resources** so other existing members for the role are preserved.
- Keep `output.tf`, `versions.tf`, and `.terraform-docs/` consistent across every submodule, with `documentation.yml` listing every submodule.
- Contain zero hardcoded secrets, real project IDs, or personal user emails.

---

## Edge Cases

- **User passes individual users or public principals in `access` (`user:...`, `allUsers`, `allAuthenticatedUsers`):** Reject them in validation rules and inform the user that module policy permits only Google Groups and Service Accounts.
- **Custom IAM roles required for `ADMIN` / `WRITE` / `READ`:** Support an optional `custom_role_map` variable (default `{}`) merged over default predefined GCP roles via `merge(local.default_role_map, var.custom_role_map)` so callers can override any logical role with a custom role ID (`projects/<id>/roles/<name>` or `organizations/<id>/roles/<name>`).
- **Resource has no IAM resource:** Do not create an empty `iam.tf`; note in the summary why `iam.tf` was omitted for that submodule.
- **Multiple submodules depend on each other (e.g., BigQuery `dataset` + `table`):** Keep each submodule independently usable under `modules/`, and demonstrate wiring outputs (`module.dataset.dataset_id` -> `module.table.dataset_id`) inside `examples/`.
- **`terraform` CLI not installed in the environment:** Skip live `terraform fmt`/`validate`, clearly note that static inspection only was performed, and provide the exact commands for the user to run locally.
