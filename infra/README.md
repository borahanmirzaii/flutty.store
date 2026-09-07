# Infra: flutty.store

This directory contains the Terraform configuration to provision the Google Cloud infrastructure.

## How to use

1. Go to `infra/envs/dev`.
2. Run `terraform init`.
3. Run `terraform plan -var="project_id=YOUR_PROJECT_ID"`.
4. Run `terraform apply -var="project_id=YOUR_PROJECT_ID"`.

## Modules

- `services`: Enables GCP APIs.
- `iam`: Sets up Service Accounts and Roles.
- `storage`: Creates GCS buckets.
- `messaging`: Creates Pub/Sub topics and subscriptions.
- `firestore`: Initializes Native Firestore.
- `artifact_registry`: Creates Docker repositories.
