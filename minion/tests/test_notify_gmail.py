"""Tests for the real notify Gmail client (`GmailNotifier`) over a fake googleapiclient Resource."""

from __future__ import annotations

from email import message_from_bytes
from email.header import decode_header, make_header
from typing import Any

import pytest
from googleapiclient.discovery import build
from googleapiclient.http import HttpMock

from minion.notify.gmail import GmailNotifier
from minion.notify.ports import Email, InlineImage, NotifyError


class _RaisingHttpError(Exception):
    """Stand-in raised by the fake Resource to exercise the NotifyError translation."""


class _Exec:
    def __init__(self, raises: Exception | None = None) -> None:
        self._raises = raises

    def execute(self) -> Any:
        if self._raises is not None:
            raise self._raises
        return {"id": "sent-1"}


class _Messages:
    def __init__(self, rec: dict[str, Any], raises: Exception | None = None) -> None:
        self._rec = rec
        self._raises = raises

    def send(self, *, userId: str, media_body: Any) -> _Exec:  # noqa: N803
        self._rec["userId"] = userId
        self._rec["mimetype"] = media_body.mimetype()
        self._rec["raw"] = media_body.getbytes(0, media_body.size())
        return _Exec(self._raises)


class _Users:
    def __init__(self, messages: _Messages) -> None:
        self._messages = messages

    def messages(self) -> _Messages:
        return self._messages


class _Service:
    def __init__(self, users: _Users) -> None:
        self._users = users

    def users(self) -> _Users:
        return self._users


def _build_service(*, raises: Exception | None = None) -> tuple[_Service, dict[str, Any]]:
    rec: dict[str, Any] = {}
    return _Service(_Users(_Messages(rec, raises))), rec


def test_send_encodes_mime_and_calls_users_messages_send() -> None:
    service, rec = _build_service()
    notifier = GmailNotifier(service=service)  # type: ignore[arg-type]

    notifier.send(Email("Nuit calme, pas d'édition", "hello\nworld"), to="reader@example.com")

    assert rec["userId"] == "me"
    assert rec["mimetype"] == "message/rfc822"
    parsed = message_from_bytes(rec["raw"])
    subject = str(make_header(decode_header(parsed["subject"])))
    assert subject == "Nuit calme, pas d'édition"
    assert parsed["to"] == "reader@example.com"
    assert parsed["from"].startswith("Le Veilleur <")
    assert parsed.get_content_type() == "text/html"
    assert parsed.get_payload(decode=True).decode("utf-8").strip() == "hello\nworld"


def test_the_real_client_uploads_an_accented_mail_with_its_picture() -> None:
    """Through googleapiclient itself, which rebuilds the request and once choked on accents."""
    http = HttpMock(headers={"status": "200"})
    http.data = b'{"id": "sent-1"}'
    notifier = GmailNotifier(service=build("gmail", "v1", http=http))
    image = InlineImage(cid="hibou", png=b"\x89PNGbytes")

    notifier.send(Email("Été", "<p>Écouter 🌕</p>", (image,)), to="reader@example.com")

    assert "/upload/gmail/v1/users/me/messages/send" in http.uri
    parsed = message_from_bytes(http.body)
    body, picture = parsed.get_payload()  # type: ignore[misc]
    assert "Écouter 🌕" in body.get_payload(decode=True).decode()  # type: ignore[union-attr]
    assert picture.get_payload(decode=True) == b"\x89PNGbytes"  # type: ignore[union-attr]


def test_send_wraps_http_errors_as_notify_error() -> None:
    from googleapiclient.errors import HttpError
    from httplib2 import Response

    error = HttpError(Response({"status": "500"}), b"boom")
    service, _ = _build_service(raises=error)
    notifier = GmailNotifier(service=service)  # type: ignore[arg-type]

    with pytest.raises(NotifyError):
        notifier.send(Email("s", "b"), to="reader@example.com")


def test_pictures_travel_with_the_mail_and_match_the_body() -> None:
    service, rec = _build_service()
    notifier = GmailNotifier(service=service)  # type: ignore[arg-type]
    image = InlineImage(cid="hibou", png=b"\x89PNGbytes")

    notifier.send(Email("s", '<img src="cid:hibou">', (image,)), to="reader@example.com")

    parsed = message_from_bytes(rec["raw"])
    assert parsed.get_content_type() == "multipart/related"
    body, picture = parsed.get_payload()  # type: ignore[misc]
    assert "cid:hibou" in body.get_payload(decode=True).decode()  # type: ignore[union-attr]
    assert picture["Content-ID"] == "<hibou>"  # type: ignore[index]
    assert picture.get_payload(decode=True) == b"\x89PNGbytes"  # type: ignore[union-attr]
