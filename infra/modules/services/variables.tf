variable "project_id" { type = string }
variable "region"     { type = string, default = "us-central1" }
variable "env"        { type = string, default = "dev" }

locals {
  apis = [
    "run.googleapis.com",
    "aiplatform.googleapis.com",
    "firestore.googleapis.com",
    "pubsub.googleapis.com",
    "artifactregistry.googleapis.com",
    "cloudbuild.googleapis.com",
    "secretmanager.googleapis.com",
    "iam.googleapis.com",
    "cloudresourcemanager.googleapis.com"
  ]
}

resource "google_project_service" "services" {
  for_each = toset(locals.apis)
  project  = var.project_id
  service  = each.value

  disable_on_destroy = false
}
