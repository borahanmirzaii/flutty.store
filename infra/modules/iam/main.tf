variable "project_id" { type = string }
variable "env" { type = string }

resource "google_service_account" "gateway_api" {
  account_id   = "lovable-gateway-${var.env}"
  display_name = "Lovable Gateway API SA"
}

resource "google_service_account" "generator_worker" {
  account_id   = "lovable-worker-${var.env}"
  display_name = "Lovable Generator Worker SA"
}

resource "google_project_iam_member" "gateway_pubsub" {
  project = var.project_id
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${google_service_account.gateway_api.email}"
}

resource "google_project_iam_member" "worker_pubsub" {
  project = var.project_id
  role    = "roles/pubsub.subscriber"
  member  = "serviceAccount:${google_service_account.generator_worker.email}"
}

resource "google_project_iam_member" "worker_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.generator_worker.email}"
}

output "gateway_sa_email" { value = google_service_account.gateway_api.email }
output "worker_sa_email" { value = google_service_account.generator_worker.email }
