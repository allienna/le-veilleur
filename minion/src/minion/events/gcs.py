# pyright: basic
# ^ wraps google-auth and a raw JSON API over httpx; like intake/gcs.py this external-boundary
# adapter is dropped to basic checking. Behaviour is covered by test_events_sinks.py (a mocked
# transport).
"""Production `EventSink` over the GCS JSON API: one object per event.

Raw REST over `httpx`, like `intake/gcs.py`, under the Job's own identity. That identity may only
create objects in this bucket (infra/events.tf): it can neither read the events back nor rewrite
one, and `ifGenerationMatch=0` says the same thing in the request.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from urllib.parse import quote

import google.auth
import google.auth.transport.requests
import httpx

from minion import config
from minion.events.ports import EventSinkError

_UPLOAD_URL = "https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o"
_SCOPES: tuple[str, ...] = ("https://www.googleapis.com/auth/devstorage.read_write",)


class _ShortRequest(google.auth.transport.requests.Request):
    """google-auth waits up to two minutes for a token. An event is not worth that."""

    def __call__(self, *args, **kwargs):
        kwargs["timeout"] = config.REGIE_EVENTS_TIMEOUT.total_seconds()
        return super().__call__(*args, **kwargs)


class _AmbientToken:
    """A bearer token for the ambient identity (minion-sa in Cloud Run), fetched once and renewed
    only when it expires: a run writes a few dozen events, some of them from several threads."""

    def __init__(self) -> None:
        self._credentials = None
        self._lock = threading.Lock()

    def __call__(self) -> str:
        with self._lock:
            if self._credentials is None:
                self._credentials, _project = google.auth.default(scopes=list(_SCOPES))
            if not self._credentials.valid:
                self._credentials.refresh(_ShortRequest())
            token = self._credentials.token
        if not token:
            raise EventSinkError("ambient credentials produced no access token")
        return token


class GcsEventSink:
    """`EventSink` over the GCS JSON API."""

    def __init__(
        self,
        bucket: str,
        client: httpx.Client | None = None,
        *,
        token: Callable[[], str] | None = None,
    ) -> None:
        self._url = _UPLOAD_URL.format(bucket=quote(bucket, safe=""))
        self._client = client or httpx.Client(timeout=config.REGIE_EVENTS_TIMEOUT.total_seconds())
        self._token = token or _AmbientToken()

    def put(self, name: str, line: str) -> None:
        response = self._client.post(
            self._url,
            params={"uploadType": "media", "name": name, "ifGenerationMatch": "0"},
            headers={
                "Authorization": f"Bearer {self._token()}",
                "Content-Type": "application/json",
            },
            content=line.encode("utf-8"),
        )
        if response.is_error:
            # The status only: the body of an error is not ours to repeat.
            raise EventSinkError(f"GCS upload returned {response.status_code}")
