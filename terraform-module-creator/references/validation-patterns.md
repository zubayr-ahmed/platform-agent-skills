# Terraform Validation Patterns

Validations are split strictly by scope:
- **Per-variable validations** live inside `variables.tf` (`validation {}` blocks).
- **Cross-variable, conditional, and policy validations** live inside `validations.tf`.

---

## 1. Per-Variable Validations (`variables.tf`)

Add a `validation` block for every variable that has format, enum, length, or range constraints based on what the GCP resource accepts.

### Common GCP Examples

```hcl
variable "project_id" {
  description = "The GCP project ID where the resource will be created."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id must be 6-30 characters of lowercase letters, digits, or hyphens, starting with a letter."
  }
}

variable "dataset_id" {
  description = "Unique BigQuery dataset ID."
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9_]{1,1024}$", var.dataset_id))
    error_message = "dataset_id may contain only letters, numbers, and underscores (1-1024 characters)."
  }
}

variable "location" {
  description = "Geographic location for the dataset (e.g., US, EU, us-central1)."
  type        = string
  default     = "US"

  validation {
    condition     = length(trimspace(var.location)) > 0
    error_message = "location must be a non-empty GCP region or multi-region."
  }
}

variable "labels" {
  description = "Key-value labels applied to the resource."
  type        = map(string)
  default     = {}

  validation {
    condition = alltrue([
      for k, v in var.labels :
      can(regex("^[a-z][a-z0-9_-]{0,62}$", k)) && can(regex("^[a-z0-9_-]{0,63}$", v))
    ])
    error_message = "Label keys must start with a lowercase letter and keys/values may contain only lowercase letters, digits, underscores, and hyphens (max 63 chars)."
  }
}
```

---

## 2. Cross-Variable & Policy Validations (`validations.tf`)

Use `validations.tf` for rules that inspect **multiple variables**, **computed locals**, or **organization policies** (for example: mutual exclusivity, conditional requirements, or IAM role-key existence against `local.role_map`).

### Hard-Fail Enforcement (`terraform_data` + `lifecycle.precondition`)

Use `terraform_data` (Terraform >= 1.4) with `precondition` when a violation MUST fail `terraform plan` / `terraform apply`:

```hcl
resource "terraform_data" "validate_inputs" {
  lifecycle {
    precondition {
      condition     = !(var.delete_contents_on_destroy && var.deletion_protection)
      error_message = "delete_contents_on_destroy and deletion_protection cannot both be true."
    }

    precondition {
      condition     = var.kms_key_name == null || can(regex("^projects/.+/locations/.+/keyRings/.+/cryptoKeys/.+$", var.kms_key_name))
      error_message = "When provided, kms_key_name must be a full Cloud KMS CryptoKey resource ID."
    }
  }
}
```

### IAM Role-Key Validation in `validations.tf`

When `iam.tf` is present, validate that every logical role key passed in `var.access` exists in `local.role_map`:

```hcl
resource "terraform_data" "validate_access_roles" {
  lifecycle {
    precondition {
      condition = alltrue(flatten([
        for entry in var.access : [
          for role_key in keys(entry) : contains(keys(local.role_map), upper(role_key))
        ]
      ]))
      error_message = "Every role key in var.access must exist in the supported role map (e.g., ADMIN, WRITE, READ) or var.custom_role_map."
    }
  }
}
```

### Advisory Checks (`check` blocks, Terraform >= 1.5)

Use `check` blocks in `validations.tf` for non-blocking warnings (e.g., reminding callers when CMEK is unset in non-dev environments):

```hcl
check "cmek_recommended" {
  assert {
    condition     = var.kms_key_name != null
    error_message = "Warning: default_kms_key_name is not set; Google-managed encryption will be used."
  }
}
```
