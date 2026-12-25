output "dataset_id" {
  description = "The BigQuery dataset ID."
  value       = google_bigquery_dataset.this.dataset_id
}

output "dataset_name" {
  description = "The full BigQuery dataset name."
  value       = google_bigquery_dataset.this.id
}

output "self_link" {
  description = "The self link for the dataset."
  value       = google_bigquery_dataset.this.self_link
}

output "creation_time" {
  description = "The dataset creation time."
  value       = google_bigquery_dataset.this.creation_time
}

output "etag" {
  description = "The ETag for the dataset."
  value       = google_bigquery_dataset.this.etag
}

output "last_modified_time" {
  description = "The last modification time of the dataset."
  value       = google_bigquery_dataset.this.last_modified_time
}

output "location" {
  description = "The geographic location of the dataset."
  value       = google_bigquery_dataset.this.location
}
