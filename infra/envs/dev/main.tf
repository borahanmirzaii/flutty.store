terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

module "services" {
  source     = "../../modules/services"
  project_id = var.project_id
  region     = var.region
  env        = var.env
}

module "iam" {
  source     = "../../modules/iam"
  project_id = var.project_id
  env        = var.env
  depends_on = [module.services]
}

module "storage" {
  source     = "../../modules/storage"
  project_id = var.project_id
  region     = var.region
  env        = var.env
  depends_on = [module.services]
}

module "pubsub" {
  source     = "../../modules/pubsub"
  project_id = var.project_id
  env        = var.env
  depends_on = [module.services]
}

module "artifact_registry" {
  source     = "../../modules/artifact_registry"
  project_id = var.project_id
  region     = var.region
  env        = var.env
  depends_on = [module.services]
}

module "firestore" {
  source     = "../../modules/firestore"
  project_id = var.project_id
  region     = var.region
  depends_on = [module.services]
}

module "vertex_ai" {
  source     = "../../modules/vertex_ai"
  project_id = var.project_id
  region     = var.region
  depends_on = [module.services]
}
