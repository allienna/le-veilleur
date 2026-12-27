"""Tests for URL cleaning. Every token here is synthetic."""

from __future__ import annotations

import base64
import json

import pytest

from minion.ingest.extract import extract_article_urls
from minion.ingest.urls import clean_url


def _b64(payload: object) -> str:
    return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")


JWT = f"{_b64({'user_id': 1, 'post_id': 2})}.c2ln"
UUID = "00000000-0000-4000-8000-000000000000"


def _redirect2(target: object) -> str:
    return f"https://substack.com/redirect/2/{_b64({'e': target, 'u': 1})}.c2ln?"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            f"https://open.substack.com/pub/a/p/b?utm_source=email&token={JWT}&utm_medium=email",
            "https://open.substack.com/pub/a/p/b",
        ),
        # The post ids are what makes an app-link resolve.
        (
            "https://substack.com/app-link/post?publication_id=1&post_id=2&utm_source=s"
            f"&isFreemail=true&submitLike=true&action=share&triggerShare=true&r=abc&token={JWT}",
            "https://substack.com/app-link/post?publication_id=1&post_id=2",
        ),
        (
            f"https://substack.com/redirect/{UUID}?j={JWT}",
            f"https://substack.com/redirect/{UUID}",
        ),
        # A publication on a custom domain is recognised by its JWT.
        (f"https://www.pub.com/p/b?r=abc&token={JWT}#c", "https://www.pub.com/p/b#c"),
        ("https://mailchi.mp/1/post?e=abc", "https://mailchi.mp/1/post"),
        (
            f"https://leadershipintech.com/newsletters/1?sid={UUID}",
            "https://leadershipintech.com/newsletters/1",
        ),
        (
            f"https://leadershipintech.com/links/1/{UUID}/email",
            "https://leadershipintech.com/links/1/email",
        ),
        (
            f"https://programmingdigest.net/links/2/{UUID}/email?utm_source=x",
            "https://programmingdigest.net/links/2/email",
        ),
        ("https://a.io/x?id=3&utm_source=n&mc_eid=9#top", "https://a.io/x?id=3#top"),
    ],
)
def test_strips_subscriber_params(url: str, expected: str) -> None:
    assert clean_url(url) == expected
    assert clean_url(expected) == expected


def test_unwraps_substack_redirect_and_cleans_its_target() -> None:
    target = f"https://www.pub.com/p/b?utm_campaign=c&r=abc&token={JWT}"
    assert clean_url(_redirect2(target)) == "https://www.pub.com/p/b"
    assert clean_url(_redirect2(_redirect2(target))) == "https://www.pub.com/p/b"


@pytest.mark.parametrize(
    "url",
    [
        "https://a.io/x",
        "https://a.io/x?",
        # Short or generic names mean something else outside the hosts they are known on.
        "https://a.io/x?r=1&e=2&j=3&sid=4&token=page-2&action=view",
        # Encoding is preserved exactly: the URL is an identity key.
        "https://a.io/x?q=a+b%20c&empty=&flag#frag?utm_source=x",
        # Click-tracking wrappers are left alone.
        "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fa.io%2Fx%3Futm_source=tldr/1/id/sig=1",
        "https://leadershipintech.com/links/1/email",
        f"https://a.io/links/1/{UUID}/email",
        # Malformed input is returned as is, never raised on.
        "https://[broken/x?utm_source=n",
        "https://substack.com/redirect/2/not*base64.sig",
        f"https://substack.com/redirect/2/{_b64(['not', 'a', 'dict'])}.sig",
        f"https://substack.com/redirect/2/{_b64({'e': 'javascript:alert(1)'})}.sig",
    ],
)
def test_leaves_other_urls_untouched(url: str) -> None:
    assert clean_url(url) == url


def test_extraction_returns_clean_urls_and_dedupes_on_them() -> None:
    post = "https://open.substack.com/pub/a/p/b"
    body = (
        f'<a href="{post}?token={JWT}&amp;utm_source=email">Title</a>'
        f'<a href="{post}?utm_medium=email">Read more</a>'
        f'<a href="{_redirect2("https://x.com/share")}">Tweet</a>'
    )
    assert extract_article_urls(body) == [post]
