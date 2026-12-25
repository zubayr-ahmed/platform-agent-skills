# Terraform IAM Patterns (`iam.tf`)

Include `iam.tf` in a submodule **if and only if** the target GCP resource supports resource-level IAM bindings (e.g., `google_bigquery_dataset_iam_member`, `google_bigquery_table_iam_member`, `google_storage_bucket_iam_member`).

---

## 1. User-Facing `access` Variable Format

Callers supply access as a list of maps mapping logical access tiers (`ADMIN`, `WRITE`, `READ`, etc.) to lists of **Google Group** or **Service Account** emails:

```hcl
access = [
  {
    ADMIN = [
      "data-platform-admins@example.com",
      "terraform-deployer@my-project.iam.gserviceaccount.com",
    ]
    READ = [
      "analytics-readers@example.com",
    ]
  }
]
```

### Policy Rules
1. **Groups and Service Accounts ONLY:**
   - Service accounts are identified by `.gserviceaccount.com` suffix (or explicit `serviceAccount:` prefix) and normalized to `serviceAccount:<email>`.
   - Groups are normalized to `group:<email>` (or explicit `group:` prefix).
   - Individual users (`user:...`), `allUsers`, `allAuthenticatedUsers`, and `domain:` are **strictly forbidden** and rejected by variable validation.
2. **Logical Role Translation:**
   - Logical keys (`ADMIN`, `WRITE`, `READ`, etc.) are translated to actual GCP IAM roles (predefined or custom) via `local.role_map`.
   - Callers can override or add custom roles via `var.custom_role_map` (e.g., `{ ADMIN = "organizations/123456/roles/customBigQueryAdmin" }`).
3. **Non-Authoritative `*_iam_member` Bindings Only:**
   - Always use the **non-authoritative `*_iam_member`** resource (e.g., `google_bigquery_dataset_iam_member`, `google_bigquery_table_iam_member`, `google_storage_bucket_iam_member`).
   - `*_iam_member` updates the IAM policy to grant a role to a new member while **preserving all other existing members** for that role on the resource.
   - **Never** use authoritative `*_iam_policy` or `*_iam_binding`, which overwrite existing bindings managed outside the module.

---

## 2. Variable Definitions (`variables.tf`)

```hcl
variable "access" {
  description = "List of maps mapping logical roles (e.g., ADMIN, WRITE, READ) to lists of Google Group or Service Account emails. Only groups and service accounts are permitted."
  type        = list(map(list(string)))
  default     = []

  validation {
    condition = alltrue(flatten([
      for entry in var.access : [
        for role_key, members in entry : [
          for m in members : (
            !startswith(m, "user:") &&
            !startswith(m, "domain:") &&
            m != "allUsers" &&
            m != "allAuthenticatedUsers" &&
            can(regex("^(group:|serviceAccount:)?[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$", m))
          )
        ]
      ]
    ]))
    error_message = "Access members must be valid Google Group or Service Account emails (optionally prefixed with 'group:' or 'serviceAccount:'). Individual users ('user:'), 'domain:', 'allUsers', and 'allAuthenticatedUsers' are not allowed."
  }
}

variable "custom_role_map" {
  description = "Optional map overriding or extending logical access keys (e.g., ADMIN, WRITE, READ) with custom or alternative GCP IAM role IDs."
  type        = map(string)
  default     = {}

  validation {
    condition = alltrue([
      for k, v in var.custom_role_map :
      can(regex("^(roles/|projects/[^/]+/roles/|organizations/[^/]+/roles/)[A-Za-z0-9._-]+$", v))
    ])
    error_message = "Each value in custom_role_map must be a valid predefined role (roles/...) or custom role (projects/.../roles/... or organizations/.../roles/...)."
  }
}
```

---

## 3. Reference Implementation (`iam.tf` — BigQuery Dataset Example)

```hcl
locals {
  # Default logical-to-GCP role translation for BigQuery Dataset.
  # Override any key or add new tiers via var.custom_role_map.
  default_role_map = {
    ADMIN = "roles/bigquery.admin"
    WRITE = "roles/bigquery.dataEditor"
    READ  = "roles/bigquery.dataViewer"
  }

  role_map = merge(
    local.default_role_map,
    { for k, v in var.custom_role_map : upper(k) => v }
  )

  # Flatten list(map(list(string))) into unique (role, normalized_member) bindings
  access_bindings = distinct(flatten([
    for entry in var.access : [
      for role_key, members in entry : [
        for raw_member in members : {
          role_key = upper(role_key)
          role     = local.role_map[upper(role_key)]
          member = (
            startswith(raw_member, "serviceAccount:") || startswith(raw_member, "group:")
            ? raw_member
            : (
              endswith(lower(raw_member), ".gserviceaccount.com")
              ? "serviceAccount:${raw_member}"
              : "group:${raw_member}"
            )
          )
        }
      ]
    ]
  ]))

  iam_member_map = {
    for b in local.access_bindings :
    "${b.role_key}|${b.member}" => b
  }
}

resource "google_bigquery_dataset_iam_member" "access" {
  for_each = local.iam_member_map

  project    = var.project_id
  dataset_id = google_bigquery_dataset.this.dataset_id
  role       = each.value.role
  member     = each.value.member
}
```

---

## 4. Common Default Role Translations by GCP Resource

| Resource | `ADMIN` | `WRITE` | `READ` |
| --- | --- | --- | --- |
| BigQuery Dataset (`google_bigquery_dataset_iam_member`) | `roles/bigquery.admin` | `roles/bigquery.dataEditor` | `roles/bigquery.dataViewer` |
| BigQuery Table (`google_bigquery_table_iam_member`) | `roles/bigquery.admin` | `roles/bigquery.dataEditor` | `roles/bigquery.dataViewer` |
| Cloud Storage Bucket (`google_storage_bucket_iam_member`) | `roles/storage.admin` | `roles/storage.objectUser` | `roles/storage.objectViewer` |
| Pub/Sub Topic (`google_pubsub_topic_iam_member`) | `roles/pubsub.admin` | `roles/pubsub.publisher` | `roles/pubsub.viewer` |
| Secret Manager Secret (`google_secret_manager_secret_iam_member`) | `roles/secretmanager.admin` | `roles/secretmanager.secretVersionManager` | `roles/secretmanager.secretAccessor` |

Always confirm with the user if their organization uses custom IAM roles (e.g., `organizations/<org_id>/roles/...`) and wire them into `default_role_map` or `custom_role_map` accordingly.
