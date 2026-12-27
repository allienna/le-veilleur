# pyright: basic
# ^ google-api-python-client builds its Resource chain dynamically and ships incomplete stubs
# (see pyproject reportMissingTypeStubs); this SDK-boundary client is dropped to basic checking,
# matching ingest/gmail.py. Behaviour is covered by this module's tests via a fake Resource.
"""Production `Notifier` — sends the post-run mails over the Gmail API.

Reuses the shared refresh-token OAuth chain (`google_oauth.gmail_credentials`), now including
the `gmail.send` scope alongside the ingestion `gmail.readonly` one — see `config.GMAIL_SCOPES`.
"""

from __future__ import annotations

from email.message import EmailMessage
from email.utils import formataddr
from typing import Any

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaInMemoryUpload

from minion import config
from minion.google_oauth import gmail_credentials
from minion.notify.ports import Email, NotifyError


class GmailNotifier:
    """`Notifier` implementation over the Gmail API's `messages.send`.

    `service` may be injected (tests pass a fake Resource); otherwise it is built lazily from
    the refresh-token secret so importing this module needs no credentials.
    """

    def __init__(self, service: Any | None = None) -> None:
        self._service = service

    def _resource(self) -> Any:
        if self._service is None:
            self._service = build(
                "gmail", "v1", credentials=gmail_credentials(), cache_discovery=False
            )
        return self._service

    def send(self, email: Email, *, to: str) -> None:
        message = EmailMessage()
        message["From"] = formataddr((config.MAIL_FROM_NAME, config.MAIL_FROM_ADDRESS))
        message["To"] = to
        message["Subject"] = email.subject
        message.set_content(email.body, subtype="html")
        for image in email.images:
            message.add_related(
                image.png,
                maintype="image",
                subtype="png",
                cid=f"<{image.cid}>",
                disposition="inline",
            )
        # Uploaded rather than sent as the request's `raw` field: a letter carries its picture, and
        # the upload path is the one documented to take up to 35 MB.
        media = MediaInMemoryUpload(message.as_bytes(), mimetype="message/rfc822")
        try:
            self._resource().users().messages().send(
                userId="me", body={}, media_body=media
            ).execute()
        except HttpError as exc:
            raise NotifyError(f"Gmail send failed: {exc}") from exc
