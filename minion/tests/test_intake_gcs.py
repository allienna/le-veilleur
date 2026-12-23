"""GcsIntakeArchive over a mocked transport: round trip, missing day, error mapping."""

from __future__ import annotations

import httpx
import pytest

from minion.intake.gcs import GcsIntakeArchive
from minion.intake.models import IntakeRecord, IntakeSource
from minion.intake.ports import IntakeArchiveError

RECORD = IntakeRecord(
    date="2026-06-01",
    sources=[IntakeSource(url="https://a.example", title="É", theme_hint="Data", excerpt="x")],
)


def _archive(handler) -> GcsIntakeArchive:  # type: ignore[no-untyped-def]
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return GcsIntakeArchive(client, token=lambda: "tok")


def test_round_trip() -> None:
    store: dict[str, bytes] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer tok"
        if request.method == "POST":
            store[request.url.params["name"]] = request.content
            return httpx.Response(200, json={})
        return httpx.Response(200, content=store[request.url.path.rsplit("/", 1)[1]])

    archive = _archive(handler)
    archive.write(RECORD)
    assert archive.read("2026-06-01") == RECORD


def test_missing_day_reads_as_none() -> None:
    assert _archive(lambda _r: httpx.Response(404)).read("2026-06-01") is None


@pytest.mark.parametrize(
    "response", [httpx.Response(403, text="denied"), httpx.Response(200, text="not json")]
)
def test_read_failures_are_mapped(response: httpx.Response) -> None:
    with pytest.raises(IntakeArchiveError):
        _archive(lambda _r: response).read("2026-06-01")


def test_write_failure_is_mapped() -> None:
    with pytest.raises(IntakeArchiveError, match="403"):
        _archive(lambda _r: httpx.Response(403, text="denied")).write(RECORD)
