"""The links a mail shows: the article itself, not the newsletter's redirector to it."""

from __future__ import annotations

import re
from urllib.parse import unquote, urlparse

from minion.ingest.urls import clean_url

# Click-tracking wrappers (TLDR's `tracking.tldrnewsletter.com/CL0/<encoded target>/1/...`) hide
# the real destination; the encoded target is what a reader wants to recognise.
_TRACKED_TARGET = re.compile(r"/CL0/([^/]+)")


def target_url(url: str) -> str:
    """The real destination: the tracked target's when it decodes to an http(s) URL, else `url`."""
    match = _TRACKED_TARGET.search(url)
    if match is None:
        return url
    target = unquote(match.group(1))
    return target if urlparse(target).scheme in ("http", "https") else url


def reader_url(url: str) -> str:
    """The real destination, without campaign tags."""
    return clean_url(target_url(url))


def target_host(url: str) -> str:
    """The host a reader would recognise: the tracked target's, else the URL's own."""
    return urlparse(target_url(url)).netloc.removeprefix("www.") or url
