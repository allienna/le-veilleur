"""Where the events go: a directory, a bucket (mocked transport), both, or nowhere."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
import pytest

from minion import cli, config
from minion.events import gcs
from minion.events.fakes import InMemoryEventSink
from minion.events.gcs import GcsEventSink
from minion.events.ports import EventSinkError
from minion.events.sinks import DirectoryEventSink, FanOutEventSink, NullEventSink

NAME = "events/veille/2026-06-01/01JTESTRUN/000-run.json"
LINE = '{"v":1,"type":"run"}\n'


def test_a_directory_holds_the_buckets_tree(tmp_path: Path) -> None:
    sink = DirectoryEventSink(tmp_path / "not" / "there" / "yet")
    sink.put(NAME, LINE)
    assert (tmp_path / "not" / "there" / "yet" / NAME).read_text(encoding="utf-8") == LINE


def test_an_event_is_never_rewritten(tmp_path: Path) -> None:
    sink = DirectoryEventSink(tmp_path)
    sink.put(NAME, LINE)
    with pytest.raises(FileExistsError):
        sink.put(NAME, '{"v":1,"type":"run","status":"other"}\n')
    assert (tmp_path / NAME).read_text(encoding="utf-8") == LINE


def _bucket(handler) -> GcsEventSink:  # type: ignore[no-untyped-def]
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return GcsEventSink("some-bucket", client, token=lambda: "tok")


def test_the_bucket_gets_one_object_per_event() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={})

    _bucket(handler).put(NAME, LINE)
    (request,) = seen
    assert request.method == "POST"
    assert request.url.path == "/upload/storage/v1/b/some-bucket/o"
    assert dict(request.url.params) == {
        "uploadType": "media",
        "name": NAME,
        "ifGenerationMatch": "0",  # create, never replace
    }
    assert request.headers["Authorization"] == "Bearer tok"
    assert request.content == LINE.encode("utf-8")


@pytest.mark.parametrize("status", [403, 412, 503])
def test_a_refused_upload_raises_without_repeating_the_answer(status: int) -> None:
    sink = _bucket(lambda _r: httpx.Response(status, text="the bucket's own words"))
    with pytest.raises(EventSinkError, match=str(status)) as raised:
        sink.put(NAME, LINE)
    assert "own words" not in str(raised.value)


def test_a_bucket_that_does_not_answer_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("no answer", request=request)

    with pytest.raises(httpx.HTTPError):
        _bucket(handler).put(NAME, LINE)


def test_the_ambient_token_is_fetched_once_and_renewed_when_it_expires(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class Credentials:
        valid = False
        token: str | None = None
        refreshed = 0

        def refresh(self, request: object) -> None:
            self.refreshed += 1
            self.valid, self.token = True, f"tok-{self.refreshed}"

    credentials = Credentials()
    monkeypatch.setattr(gcs.google.auth, "default", lambda scopes: (credentials, "project"))
    token = gcs._AmbientToken()
    assert [token(), token(), token()] == ["tok-1"] * 3  # a run writes dozens of events
    credentials.valid = False
    assert token() == "tok-2"


def test_fetching_the_token_never_waits_longer_than_an_event_is_worth() -> None:
    waits: list[float] = []

    class Session:
        def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
            waits.append(kwargs["timeout"])
            return httpx.Response(200)

        def close(self) -> None:
            return None

    request = gcs._ShortRequest(session=Session())
    request(url="https://metadata.example/token", method="GET")
    request(url="https://metadata.example/token", method="POST", body=b"x", timeout=120)
    # google-auth's own default is two minutes, and a caller's wish does not override ours.
    assert waits == [config.REGIE_EVENTS_TIMEOUT.total_seconds()] * 2


def test_several_sinks_each_get_the_event_even_when_one_fails() -> None:
    broken, working = InMemoryEventSink(fail=True), InMemoryEventSink()
    with pytest.raises(RuntimeError):
        FanOutEventSink([broken, working]).put(NAME, LINE)
    assert working.objects == {NAME: LINE}


def test_nothing_configured_writes_nowhere() -> None:
    assert isinstance(cli.build_event_sink(), NullEventSink)


def test_the_environment_chooses_the_sink(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("REGIE_EVENTS_DIR", str(tmp_path))
    assert isinstance(cli.build_event_sink(), DirectoryEventSink)
    monkeypatch.setenv("REGIE_EVENTS_BUCKET", "some-bucket")
    assert isinstance(cli.build_event_sink(), FanOutEventSink)
    monkeypatch.delenv("REGIE_EVENTS_DIR")
    assert isinstance(cli.build_event_sink(), GcsEventSink)  # built, not called: no network here
