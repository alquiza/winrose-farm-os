terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

variable "project_id" {
  type        = string
  description = "Target GCP project ID"
}

variable "region" {
  type        = string
  default     = "asia-southeast1"
}

variable "dataset_id" {
  type        = string
  default     = "winrose_env_telemetry"
}

resource "google_pubsub_topic" "env_telemetry" {
  name    = "winrose-env-telemetry"
  project = var.project_id
}

resource "google_bigquery_dataset" "telemetry" {
  dataset_id = var.dataset_id
  project    = var.project_id
  location   = var.region
}

resource "google_bigquery_table" "readings" {
  dataset_id          = google_bigquery_dataset.telemetry.dataset_id
  table_id            = "env_readings"
  project             = var.project_id
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "event_time"
  }

  schema = jsonencode([
    { name = "event_time", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "device_id",  type = "STRING",    mode = "REQUIRED" },
    { name = "zone",       type = "STRING",    mode = "REQUIRED" },
    { name = "seq_no",     type = "INT64",     mode = "REQUIRED" },
    { name = "temp_c",     type = "FLOAT64",   mode = "NULLABLE" },
    { name = "humidity",   type = "FLOAT64",   mode = "NULLABLE" },
    { name = "risk_score", type = "FLOAT64",   mode = "NULLABLE" }
  ])
}
