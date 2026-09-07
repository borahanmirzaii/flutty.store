variable "project_id" { type = string }
variable "env" { type = string }

resource "google_pubsub_topic" "jobs" {
  name = "lovable-jobs-${var.env}"
}

resource "google_pubsub_subscription" "jobs_sub" {
  name                 = "lovable-jobs-sub-${var.env}"
  topic                = google_pubsub_topic.jobs.name
  ack_deadline_seconds = 600
}

output "topic_id" { value = google_pubsub_topic.jobs.id }
