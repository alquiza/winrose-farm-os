output "pubsub_topic" {
  value = google_pubsub_topic.telemetry_events.name
}

output "pubsub_dlq_topic" {
  value = google_pubsub_topic.telemetry_dlq.name
}

output "bigquery_dataset" {
  value = google_bigquery_dataset.winrose_lakehouse.dataset_id
}
