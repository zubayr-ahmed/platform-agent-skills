terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.2.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

variable "project_id" {
  description = "GCP project ID for the example."
  type        = string
}

variable "region" {
  description = "Default provider region."
  type        = string
  default     = "US"
}

module "dataset" {
  source = "../../modules/dataset"

  project_id    = var.project_id
  dataset_id    = "example_dataset"
  location      = var.region
  description   = "Example BigQuery dataset"
  friendly_name = "Example dataset"

  labels = {
    managed_by = "terraform"
  }

  access = [
    {
      READ = ["example-readers@example.com"]
    }
  ]
}

output "dataset_id" {
  value = module.dataset.dataset_id
}
