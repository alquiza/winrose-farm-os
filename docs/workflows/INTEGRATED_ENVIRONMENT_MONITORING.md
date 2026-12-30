# Integrated Environment Monitoring Workflow

Extends `winrose-farm-os` with indoor + outdoor IoT telemetry, edge ML/AI anomaly checks, and idempotent hybrid-cloud sync.

## Multi-Cloud, GCP & AI/ML Layer
- **Primary Cloud Target (GCP):** Stream validated batches via Pub/Sub into BigQuery for historical telemetry and Vertex AI / BigQuery ML for drift, heat-stress forecasting, and anomaly evaluation.
- **Hybrid & Colocation Bridge:** Stage through VITRO ePLDT colocation when available; replay idempotently using `(device_id, seq_no)` after Starlink reconnects.
- **Multi-Cloud Portability:** Keep ingestion contracts and IaC modules provider-agnostic so secondary clouds (e.g., AWS/Azure/S3-compatible archives) can mirror cold backups without changing edge payloads.
- **Fallback Rule:** Cloud AI/ML enriches dashboards and retraining—never gates local safety relays or sensor-fault alerts.

## Multi-Cloud, GCP & AI/ML Layer
- **Primary Cloud Target (GCP):** Stream validated batches via Pub/Sub into BigQuery for historical telemetry and Vertex AI / BigQuery ML for drift, heat-stress forecasting, and anomaly evaluation.
- **Hybrid & Colocation Bridge:** Stage through VITRO ePLDT colocation when available; replay idempotently using `(device_id, seq_no)` after Starlink reconnects.
- **Multi-Cloud Portability:** Keep ingestion contracts and IaC modules provider-agnostic so secondary clouds (e.g., AWS/Azure/S3-compatible archives) can mirror cold backups without changing edge payloads.
- **Fallback Rule:** Cloud AI/ML enriches dashboards and retraining—never gates local safety relays or sensor-fault alerts.
