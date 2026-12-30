# The weekly digest: the same image as the daily Job, run with `digest` on Sunday at 08:00 Paris.
# Two hours after the daily run on purpose: both push to `main`, the run lock is in-process, and the
# digest reads the index that the daily commit's Pages deploy has just refreshed.
#
# timeout=3600s: two `/digest` attempts (12 min each), the image, then the episode's script and its
# line-by-line speech synthesis do not fit the daily Job's 30 minutes. memory=1Gi for the same
# reason as in job.tf.
resource "google_cloud_run_v2_job" "digest" {
  name     = "minion-digest"
  location = var.region

  template {
    template {
      service_account = google_service_account.minion.email
      max_retries     = 0
      timeout         = "3600s"

      containers {
        image = "${var.region}-docker.pkg.dev/${var.project_id}/minion/minion:${var.image_tag}"
        args  = ["digest"]

        env {
          name  = "PYTHONUNBUFFERED"
          value = "1"
        }

        env {
          name  = "PODCAST_ENABLED"
          value = var.podcast_enabled ? "true" : "false"
        }

        env {
          name  = "REGIE_EVENTS_BUCKET"
          value = google_storage_bucket.regie_events.name
        }

        resources {
          limits = {
            cpu    = "1"
            memory = "1Gi"
          }
        }
      }
    }
  }

  lifecycle {
    # The image is bumped by scripts/deploy-minion.sh, together with the daily Job's.
    ignore_changes = [
      template[0].template[0].containers[0].image,
      client,
      client_version,
    ]
  }

  depends_on = [
    google_secret_manager_secret_iam_member.minion_accessor,
  ]
}

resource "google_cloud_run_v2_job_iam_member" "digest_scheduler_invoker" {
  name     = google_cloud_run_v2_job.digest.name
  location = google_cloud_run_v2_job.digest.location
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.scheduler_invoker.email}"
}

resource "google_cloud_scheduler_job" "minion_digest" {
  name      = "minion-digest"
  region    = var.region
  schedule  = "0 8 * * 0"
  time_zone = "Europe/Paris"
  # Created paused: resume it by hand once a dry run has been read (RUNBOOK §6). Ignored from then on,
  # so an `apply` can neither pause it again nor undo a kill-switch pause.
  paused = true

  attempt_deadline = "320s"

  http_target {
    http_method = "POST"
    uri         = "https://${var.region}-run.googleapis.com/v2/projects/${var.project_id}/locations/${var.region}/jobs/${google_cloud_run_v2_job.digest.name}:run"

    oauth_token {
      service_account_email = google_service_account.scheduler_invoker.email
      scope                 = "https://www.googleapis.com/auth/cloud-platform"
    }
  }

  lifecycle {
    ignore_changes = [paused]
  }

  depends_on = [
    google_project_service.enabled,
    google_cloud_run_v2_job_iam_member.digest_scheduler_invoker,
  ]
}
