# The régie's events: what each pass of the two Jobs tells a reader outside this project — that it
# started, how it ended, what each call to a model cost (minion/src/minion/events/). One small JSON
# object per event, written when it happens, so a killed Job still leaves its start.
#
# Metadata only, but private all the same: nobody needs to read it except the régie, which comes
# and fetches (nothing here ever calls out). Hence two identities with one right each:
#   - minion-sa creates objects and nothing else — it can neither read the events back nor rewrite
#     or delete one;
#   - regie-events-reader reads this bucket and nothing else. No key exists for it: the people and
#     machines listed in `regie_events_readers` borrow it for the length of a short-lived token.
resource "google_storage_bucket" "regie_events" {
  name                        = "${var.project_id}-regie-events"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  # No force_destroy and no lifecycle rule: a few dozen objects of a few hundred bytes a day, and
  # the reader decides what it has taken in, not a timer here.

  depends_on = [google_project_service.enabled]
}

# objectCreator, not objectUser: an event is written once. Replacing one would be a delete, which
# this role does not hold.
resource "google_storage_bucket_iam_member" "minion_regie_events" {
  bucket = google_storage_bucket.regie_events.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.minion.email}"
}

# ─── Reader SA: read this bucket, nothing else ────────────────────────────────────────────
resource "google_service_account" "regie_events_reader" {
  account_id   = "regie-events-reader"
  display_name = "Régie — read-only on the events bucket"
}

# objectViewer on the bucket alone: list and get its objects. No project-level role.
resource "google_storage_bucket_iam_member" "regie_events_reader" {
  bucket = google_storage_bucket.regie_events.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.regie_events_reader.email}"
}

# Who may borrow the reader (e.g. `gcloud storage ls --impersonate-service-account=…`). Empty by
# default: until someone is named, nobody outside the project owners can read the events.
resource "google_service_account_iam_member" "regie_events_reader_borrowers" {
  for_each = toset(var.regie_events_readers)

  service_account_id = google_service_account.regie_events_reader.name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = each.value
}
