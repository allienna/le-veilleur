# The intake archive: one JSON document per day with every source the run read, cited or not.
# Private on purpose — it holds excerpts of third-party articles, and this repo is public.
# Losing it costs a digest some depth, never an article: the `archive` step only warns.
resource "google_storage_bucket" "intake" {
  name                        = "${var.project_id}-intake"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  # Unlike the podcast bucket there is no force_destroy: past days cannot be scraped again.
  lifecycle_rule {
    condition {
      age = 400
    }
    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.enabled]
}

# objectUser, not objectCreator: a replayed date overwrites its object, which GCS treats as a
# delete, and the digest reads the objects back.
resource "google_storage_bucket_iam_member" "minion_intake" {
  bucket = google_storage_bucket.intake.name
  role   = "roles/storage.objectUser"
  member = "serviceAccount:${google_service_account.minion.email}"
}
