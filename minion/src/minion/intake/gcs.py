# pyright: basic
# ^ wraps google-auth and a raw JSON API over httpx; like podcast/gcs.py this external-boundary
# adapter is dropped to basic checking. Behaviour is covered by test_intake_gcs.py (MockTransport).
"""Production `IntakeArchive` over the GCS JSON API.

Raw REST over `httpx`, like `podcast/gcs.py`. Unlike the podcast, there is no dedicated service
account: the Job's own identity holds object access on this one private bucket (infra/intake.tf).
"""

from __future__ import annotations

from collections.abc import Callable
from urllib.parse import quote

import google.auth
import google.auth.exceptions
import google.auth.transport.requests
import httpx
from pydantic import ValidationError

from minion import config
from minion.intake.models import IntakeRecord
from minion.intake.ports import IntakeArchiveError

_UPLOAD_URL = "https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o"
_OBJECT_URL = "https://storage.googleapis.com/storage/v1/b/{bucket}/o/{name}"
_SCOPES: tuple[str, ...] = ("https://www.googleapis.com/auth/devstorage.read_write",)


def _access_token() -> str:
    """A bearer token for the ambient identity (minion-sa in Cloud Run)."""
    try:
        credentials, _project = google.auth.default(scopes=list(_SCOPES))
        credentials.refresh(google.auth.transport.requests.Request())
    except google.auth.exceptions.GoogleAuthError as exc:
        # The normal case on a laptop without GCP credentials.
        raise IntakeArchiveError(f"no GCP credentials for the intake archive: {exc}") from exc
    if not credentials.token:
        raise IntakeArchiveError("ambient credentials produced no access token")
    return credentials.token


class GcsIntakeArchive:
    """`IntakeArchive` over the GCS JSON API."""

    def __init__(
        self, client: httpx.Client | None = None, *, token: Callable[[], str] = _access_token
    ) -> None:
        self._client = client or httpx.Client(timeout=config.INTAKE_TIMEOUT.total_seconds())
        self._token = token

    def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        headers = {"Authorization": f"Bearer {self._token()}", **kwargs.pop("headers", {})}
        try:
            return self._client.request(method, url, headers=headers, **kwargs)
        except httpx.HTTPError as exc:
            raise IntakeArchiveError(f"GCS {method} failed: {exc}") from exc

    def write(self, record: IntakeRecord) -> None:
        response = self._request(
            "POST",
            _UPLOAD_URL.format(bucket=config.INTAKE_BUCKET_NAME),
            params={
                "uploadType": "media",
                "name": config.INTAKE_OBJECT_TEMPLATE.format(date=record.date),
            },
            headers={"Content-Type": "application/json"},
            content=record.model_dump_json().encode("utf-8"),
        )
        if response.is_error:
            raise IntakeArchiveError(
                f"GCS upload returned {response.status_code}: {response.text[:300]}"
            )

    def read(self, date: str) -> IntakeRecord | None:
        name = quote(config.INTAKE_OBJECT_TEMPLATE.format(date=date), safe="")
        response = self._request(
            "GET",
            _OBJECT_URL.format(bucket=config.INTAKE_BUCKET_NAME, name=name),
            params={"alt": "media"},
        )
        if response.status_code == 404:
            return None
        if response.is_error:
            raise IntakeArchiveError(
                f"GCS download returned {response.status_code}: {response.text[:300]}"
            )
        try:
            return IntakeRecord.model_validate_json(response.content)
        except ValidationError as exc:
            raise IntakeArchiveError(f"unreadable intake record for {date}: {exc}") from exc
