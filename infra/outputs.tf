output "cloud_run_job_name" {
  description = "Name of the Cloud Run Job (the Minion)."
  value       = google_cloud_run_v2_job.minion.name
}

output "digest_job_name" {
  description = "Name of the weekly digest's Cloud Run Job."
  value       = google_cloud_run_v2_job.digest.name
}

output "scheduler_job_name" {
  description = "Name of the daily Cloud Scheduler job."
  value       = google_cloud_scheduler_job.minion_daily.name
}

output "minion_sa_email" {
  description = "Runtime service account the Job executes as."
  value       = google_service_account.minion.email
}

output "scheduler_invoker_sa_email" {
  description = "Service account Cloud Scheduler uses to invoke the Job (run.invoker only)."
  value       = google_service_account.scheduler_invoker.email
}

output "artifact_registry_url" {
  description = "Base URL for the Minion image (append /minion:<tag>)."
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.minion.repository_id}"
}

output "regie_events_bucket" {
  description = "Private bucket the Jobs drop their régie events in (one object per event)."
  value       = google_storage_bucket.regie_events.name
}

output "regie_events_reader_sa_email" {
  description = "Read-only service account on the events bucket, to be impersonated by the members of regie_events_readers."
  value       = google_service_account.regie_events_reader.email
}
