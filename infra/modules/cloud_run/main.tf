variable "project_id" { type = string }
variable "region" { type = string }
variable "env" { type = string }
variable "service_name" { type = string }
variable "image_url" { type = string }
variable "sa_email" { type = string }

resource "google_cloud_run_v2_service" "default" {
  name     = "${var.service_name}-${var.env}"
  location = var.region

  template {
    service_account = var.sa_email
    containers {
      image = var.image_url
    }
  }
}

output "uri" { value = google_cloud_run_v2_service.default.uri }
