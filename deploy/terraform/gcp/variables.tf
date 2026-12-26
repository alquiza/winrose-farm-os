variable "project_id" {
  type        = string
  description = "GCP project ID for WinRose Farm hybrid data platform"
}

variable "region" {
  type        = string
  default     = "asia-southeast1"
  description = "GCP region"
}

variable "env" {
  type        = string
  default     = "dev"
  description = "Environment label (dev | staging | prod)"
}
