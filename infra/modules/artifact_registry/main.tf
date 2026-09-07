variable "project_id" { type = string }
variable "region" { type = string }
variable "env" { type = string }

resource "google_artifact_registry_repository" "repo" {
  location      = var.region
  repository_id = "lovable-${var.env}"
  description   = "Docker repository for Lovable AI services"
  format        = "DOCKER"
}

output "repo_url" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.repo.name}"
}
