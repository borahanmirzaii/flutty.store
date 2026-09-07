variable "project_id" { type = string }
variable "region" { type = string }
variable "env" { type = string }

resource "google_storage_bucket" "artifacts" {
  name                        = "${var.project_id}-lovable-artifacts-${var.env}"
  location                    = var.region
  force_destroy               = true
  uniform_bucket_level_access = true
}

output "bucket_name" { value = google_storage_bucket.artifacts.name }
