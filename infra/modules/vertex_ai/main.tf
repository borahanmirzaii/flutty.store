variable "project_id" { type = string }
variable "region" { type = string }

# Vertex AI doesn't usually require specific resources to be created via Terraform 
# beyond the API activation, but we can set up metadata or indexes if needed.
# For now, it's a placeholder to follow the structure.

resource "google_project_service" "vertex_ai" {
  project            = var.project_id
  service            = "aiplatform.googleapis.com"
  disable_on_destroy = false
}
