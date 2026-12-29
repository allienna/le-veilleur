#!/usr/bin/env bash
# scripts/deploy-minion.sh
#
# Builds the Minion image for linux/amd64, pushes it to Artifact Registry, and (if the Cloud Run
# Jobs exist) bumps their image. Terraform owns the Job *shape* and ignores image changes, so
# this script's `gcloud run jobs update --image` does not drift the state.
#
# The build context is minion/ — the image is self-contained (no path dependency any more).
#
# First-time bootstrap order (the Job needs a real image before Terraform can create it, and the
# Artifact Registry repo needs to exist before the first push):
#   1. terraform -chdir=infra apply -target=google_artifact_registry_repository.minion
#   2. ./scripts/deploy-minion.sh            # pushes :latest (+ :dev-<sha>); Job not created yet
#   3. terraform -chdir=infra apply          # creates the Job pointing at :latest
#   4. ./scripts/deploy-minion.sh            # now also bumps the Job to :dev-<sha>
#
# Override the gcloud account if needed:
#   VEILLEUR_GCLOUD_ACCOUNT=you@example.com ./scripts/deploy-minion.sh

set -euo pipefail

PROJECT_ID="veilleur-app"
EXPECTED_ACCOUNT="${VEILLEUR_GCLOUD_ACCOUNT:-aurelien.allienne@gmail.com}"
REGION="europe-west1"
REPO="${REGION}-docker.pkg.dev/${PROJECT_ID}/minion"
JOBS=(minion minion-digest)

# Resolve the repo root so the script works from anywhere.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# ─── precondition: the personal veilleur-app account must be active (not the Adeo work one) ──
active_account="$(gcloud config get-value account --quiet 2>/dev/null || true)"
if [[ "$active_account" != "$EXPECTED_ACCOUNT" ]]; then
  echo "ERROR: active gcloud account is '$active_account', expected '$EXPECTED_ACCOUNT'." >&2
  echo "Fix with: gcloud config set account $EXPECTED_ACCOUNT" >&2
  exit 1
fi

SHA="$(git -C "$ROOT" rev-parse --short HEAD)"
IMAGE_TAG="${REPO}/minion:dev-${SHA}"
IMAGE_LATEST="${REPO}/minion:latest"

# ─── ensure docker can push to Artifact Registry (idempotent) ────────────────────────────
gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

echo ">> building + pushing ${IMAGE_TAG} (+ :latest) [context: minion/]"
docker buildx build --platform linux/amd64 \
  --build-arg "MINION_VERSION=${SHA}" \
  -t "$IMAGE_TAG" -t "$IMAGE_LATEST" \
  --push "${ROOT}/minion"

# ─── bump each Job's image if it exists; otherwise instruct to apply Terraform ────────────
for job in "${JOBS[@]}"; do
  if gcloud run jobs describe "$job" --region="$REGION" --project="$PROJECT_ID" \
       --account="$EXPECTED_ACCOUNT" >/dev/null 2>&1; then
    echo ">> updating Cloud Run Job '${job}' -> ${IMAGE_TAG}"
    gcloud run jobs update "$job" \
      --region="$REGION" --project="$PROJECT_ID" --account="$EXPECTED_ACCOUNT" \
      --image="$IMAGE_TAG"
    echo ">> run it with: gcloud run jobs execute $job --region=$REGION --wait"
  else
    echo ">> Job '${job}' does not exist yet. Create it with:"
    echo "     terraform -chdir=infra apply"
    echo "   then re-run this script to bump the image."
  fi
done
