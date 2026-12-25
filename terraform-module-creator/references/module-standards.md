# Terraform Module Standards

Based on the canonical repository template (`tf-module-template`), every Terraform module repository groups related submodules for a single GCP service under `modules/`.

---

## 1. Repository Skeleton

```text
<service-repo>/
├── .github/
│   ├── docs/
│   │   └── .terraform-docs.yml          # Shared terraform-docs config for all submodules
│   └── workflows/
│       ├── check-terraform.yml          # Runs terraform fmt -check, init, validate on examples/
│       └── documentation.yml            # Auto-generates submodule README.md files on PRs
├── .gitignore
├── CHANGELOG.md
├── README.md                            # Service-level overview & submodule index
├── version.txt                          # Semantic version starting at v0.0.0
├── examples/
│   └── <example-name>/
│       └── main.tf                      # Runnable example composing the submodule(s)
├── modules/
│   └── <submodule-name>/                # e.g., modules/dataset, modules/table
│       ├── .terraform-docs/
│       │   ├── HEADER.md                # Submodule title & intro
│       │   ├── DETAILS.md               # Architecture / config details
│       │   └── FOOTER.md                # Usage notes & how-to links
│       ├── README.md                    # Generated via terraform-docs
│       ├── main.tf                      # Core GCP resource(s) & resource locals
│       ├── variables.tf                 # Typed inputs + per-variable validation blocks
│       ├── validations.tf               # Cross-variable, conditional & policy validations
│       ├── iam.tf                       # Included ONLY when the resource supports IAM
│       ├── output.tf                    # Exported attributes (named output.tf per template)
│       └── versions.tf                  # Provider & Terraform version constraints
└── tests/
    └── <service>_test.go                # Go/Terratest placeholder
```

---

## 2. Combined Service Module Pattern

One repository represents a GCP service, and each primary resource family lives as its own submodule under `modules/`:

- **Example — BigQuery (`terraform-google-bigquery`):**
  - `modules/dataset/` — Manages `google_bigquery_dataset` (+ `iam.tf` for `google_bigquery_dataset_iam_member`)
  - `modules/table/` — Manages `google_bigquery_table` (+ `iam.tf` for `google_bigquery_table_iam_member`)
  - `examples/complete/main.tf` — Calls `module "dataset"` and passes `module.dataset.dataset_id` into `module "table"`

Keep each submodule independently deployable (do not hardcode relative cross-module calls inside `modules/<submodule>/main.tf`; instead accept parent IDs like `dataset_id` as variables and wire them in `examples/`).

---

## 3. File-by-File Conventions

| File | Responsibility |
| --- | --- |
| `versions.tf` | Declares `required_providers` (default: `hashicorp/google >= 5.2.0`) and `required_version` (`>= 1.5.0` when using `check` blocks). |
| `main.tf` | Core GCP resource definitions and resource-specific `locals`. No IAM resources and no cross-variable check blocks. |
| `variables.tf` | All input variables with `description`, explicit `type`, sensible `default` (when optional), and per-variable `validation {}` blocks. |
| `validations.tf` | Cross-variable, conditional, and policy validations (see `references/validation-patterns.md`). |
| `iam.tf` | Role translation map, principal classification/validation, and `*_iam_member` resources (see `references/iam-patterns.md`). Omit if resource has no IAM. |
| `output.tf` | Exposes resource IDs, self-links, names, and key attributes needed by downstream submodules. |
| `.terraform-docs/*.md` | `HEADER.md`, `DETAILS.md`, and `FOOTER.md` consumed by `.github/docs/.terraform-docs.yml`. |

---

## 4. CI Workflow Maintenance Rules

Whenever submodules or examples are added:
1. Update `.github/workflows/documentation.yml` -> `working-dir` with a comma-separated list of all submodules (e.g., `working-dir: modules/dataset, modules/table`).
2. Update `.github/workflows/check-terraform.yml` -> `working-directory` to match the primary example folder (e.g., `examples/basic` or `examples/complete`).
