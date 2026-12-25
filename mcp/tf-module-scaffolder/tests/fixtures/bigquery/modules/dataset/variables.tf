variable "project_id" {
  description = "The GCP project ID in which to create the BigQuery dataset."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id must be a valid GCP project ID: 6-30 lowercase letters, digits, or hyphens, starting with a letter."
  }
}

variable "dataset_id" {
  description = "The BigQuery dataset ID."
  type        = string

  validation {
    condition     = length(var.dataset_id) <= 1024 && can(regex("^[A-Za-z0-9_]+$", var.dataset_id))
    error_message = "dataset_id may contain only letters, numbers, and underscores (1-1024 characters)."
  }
}

variable "location" {
  description = "The geographic location for the dataset."
  type        = string
  default     = "US"

  validation {
    condition     = length(trimspace(var.location)) > 0
    error_message = "location must be a non-empty GCP region or multi-region."
  }
}

variable "friendly_name" {
  description = "A descriptive name for the dataset."
  type        = string
  default     = null
}

variable "description" {
  description = "A description for the dataset."
  type        = string
  default     = null
}

variable "default_table_expiration_ms" {
  description = "The default lifetime, in milliseconds, for newly created tables."
  type        = number
  default     = null

  validation {
    condition     = var.default_table_expiration_ms == null || coalesce(var.default_table_expiration_ms, 3600000) >= 3600000
    error_message = "default_table_expiration_ms must be null or at least 3600000 milliseconds (one hour)."
  }
}

variable "default_partition_expiration_ms" {
  description = "The default partition expiration, in milliseconds."
  type        = number
  default     = null

  validation {
    condition     = var.default_partition_expiration_ms == null || coalesce(var.default_partition_expiration_ms, 0) >= 0
    error_message = "default_partition_expiration_ms must be null or a non-negative number."
  }
}

variable "labels" {
  description = "A map of labels to apply to the dataset."
  type        = map(string)
  default     = {}

  validation {
    condition = alltrue([
      for k, v in var.labels :
      can(regex("^[a-z][a-z0-9_-]{0,62}$", k)) &&
      length(v) <= 63 &&
      can(regex("^[a-z0-9_-]*$", v))
    ])
    error_message = "Label keys must start with a lowercase letter and labels may contain only lowercase letters, digits, underscores, and hyphens (maximum 63 characters)."
  }
}

variable "resource_tags" {
  description = "A map of resource tags to apply to the dataset."
  type        = map(string)
  default     = {}
}

variable "delete_contents_on_destroy" {
  description = "Whether to delete all tables in the dataset when destroying the dataset."
  type        = bool
  default     = false
}

variable "deletion_policy" {
  description = "Dataset destruction behavior: DELETE removes the dataset and contents, ABANDON leaves it undeleted, and PREVENT blocks destruction."
  type        = string
  default     = "DELETE"

  validation {
    condition     = contains(["DELETE", "ABANDON", "PREVENT"], upper(var.deletion_policy))
    error_message = "deletion_policy must be DELETE, ABANDON, or PREVENT."
  }
}

variable "kms_key_name" {
  description = "The full Cloud KMS CryptoKey resource ID used to encrypt the dataset."
  type        = string
  default     = null

  validation {
    condition     = var.kms_key_name == null || can(regex("^projects/[a-z][a-z0-9-]{4,28}[a-z0-9]/locations/[A-Za-z0-9-]+/keyRings/[A-Za-z0-9_-]+/cryptoKeys/[A-Za-z0-9_-]+$", var.kms_key_name))
    error_message = "kms_key_name must be a full projects/<project>/locations/<location>/keyRings/<ring>/cryptoKeys/<key> resource ID."
  }
}

variable "access" {
  description = "List of maps from logical roles (ADMIN, WRITE, READ) to Google Group or Service Account emails."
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
    error_message = "Access members must be Google Group or Service Account emails (optionally prefixed with 'group:' or 'serviceAccount:'). Individual users and public/domain principals are not allowed."
  }
}

variable "custom_role_map" {
  description = "Optional logical-role overrides or additions (for example, ADMIN or WRITE)."
  type        = map(string)
  default     = {}

  validation {
    condition = alltrue([
      for k, v in var.custom_role_map :
      can(regex("^(roles/|projects/[^/]+/roles/|organizations/[^/]+/roles/)[A-Za-z0-9._-]+$", v))
    ])
    error_message = "Each custom_role_map value must be a valid predefined or custom GCP IAM role ID."
  }
}
