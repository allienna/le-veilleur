"""extract_cited_sources: which ingested sources does the published article actually cite?"""

from __future__ import annotations

from minion.fiches.extract import extract_cited_sources
from minion.generate.models import ContextSource


def _source(url: str, title: str = "t") -> ContextSource:
    return ContextSource(url=url, title=title, markdown="m")


def test_returns_only_sources_whose_url_appears_in_the_body() -> None:
    cited = _source("https://a.example/x", title="A")
    uncited = _source("https://b.example/y", title="B")
    body = f"Some prose citing [[1]]({cited.url}).\n\n## Sources\n\n1. [A]({cited.url})\n"
    assert extract_cited_sources(body, [cited, uncited]) == [cited]


def test_preserves_input_order_not_citation_order() -> None:
    first = _source("https://a.example/1")
    second = _source("https://a.example/2")
    # Cited in reverse order in the body; extraction still returns `sources` order.
    body = f"See [b]({second.url}) and also [a]({first.url})."
    assert extract_cited_sources(body, [first, second]) == [first, second]


def test_a_newsletter_home_page_is_not_cited_by_its_own_links() -> None:
    # 2026-12-21: both home pages were ficheed because every link they send starts with them.
    home = _source("https://programmingdigest.net/")
    post = _source("https://programmingdigest.net/links/23964/8e38/email")
    body = f"[[1]({post.url})]\n\n## Sources\n\n1. [Tests as data]({post.url})\n"
    assert extract_cited_sources(body, [home, post]) == [post]


def test_url_with_parentheses_is_matched_whole() -> None:
    wiki = _source("https://en.wikipedia.org/wiki/Iceberg_(format)")
    assert extract_cited_sources(f"1. [Iceberg]({wiki.url})", [wiki]) == [wiki]


def test_empty_when_nothing_cited() -> None:
    sources = [_source("https://a.example/1"), _source("https://a.example/2")]
    assert extract_cited_sources("no links here at all", sources) == []


def test_empty_sources_list_returns_empty() -> None:
    assert extract_cited_sources("https://a.example/1 is cited", []) == []
