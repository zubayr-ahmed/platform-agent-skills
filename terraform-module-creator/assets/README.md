# Terraform Module Skeleton Assets

Ready-to-copy template files derived from `tf-module-template`. Copy and parameterize these when scaffolding a new Terraform module repository.

## Contents

- `skeleton/.github/docs/.terraform-docs.yml` — Shared `terraform-docs` configuration
- `skeleton/.github/workflows/check-terraform.yml` — PR workflow (`terraform fmt -check`, `init`, `validate`)
- `skeleton/.github/workflows/documentation.yml` — PR workflow for `terraform-docs` across all submodules
- `skeleton/.gitignore` — Standard Terraform `.gitignore`
- `skeleton/CHANGELOG.md` — Initial changelog
- `skeleton/version.txt` — Initial semantic version (`v0.0.0`)
- `skeleton/submodule/versions.tf` — Provider constraint (`hashicorp/google >= 5.2.0`)
- `skeleton/submodule/validations.tf` — Starter `validations.tf` for cross-variable & policy checks
- `skeleton/submodule/iam.tf.tmpl` — Starter `iam.tf` implementing `access` translation & group/SA-only enforcement
- `skeleton/submodule/.terraform-docs/HEADER.md`, `DETAILS.md`, `FOOTER.md` — Submodule doc fragments
