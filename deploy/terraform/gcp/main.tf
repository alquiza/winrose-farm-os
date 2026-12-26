provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_pubsub_topic" "telemetry_dlq" {
  name = "winrose-telemetry-dlq-${var.env}"
}

resource "google_pubsub_topic" "telemetry_events" {
  name = "winrose-telemetry-events-${var.env}"
}

resource "google_bigquery_dataset" "winrose_lakehouse" {
  dataset_id = "winrose_lakehouse_${var.env}"
  location   = var.region
}
