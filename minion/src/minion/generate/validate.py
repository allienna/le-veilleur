"""Pure, deterministic validators for the generated artefact.

No I/O — easy to unit-test and to tune during burn-in. `validate_structure` covers the
length caps, frontmatter completeness and the editorial theme rule; `validate_copyright`
enforces the copyright rules against the original source texts; `validate_article` combines
them into a `ValidationReport`.
Token budgets use a char heuristic, a guard rather than an exact bound.
"""

from __future__ import annotations

import math
import re
from urllib.parse import urlparse

from minion import config
from minion.generate.models import (
    ContextSource,
    GeneratedArticle,
    ValidationError,
    ValidationReport,
)

# Direct-quote spans: French guillemets, straight quotes, and curly quotes.
_QUOTE_RE = re.compile(r"«\s*(.+?)\s*»|\"(.+?)\"|“(.+?)”", re.DOTALL)
# An inline source reference missing its closing bracket: `[[3](url)` instead of `[[3](url)]`.
# Observed in production on 2026-09-01, on all nine of that article's references at once: the
# markdown then renders as `[3.` with no closing bracket, and the site's source tooltip — which
# keys on the anchor — still works, so nothing downstream notices. Cheap to catch here.
_UNCLOSED_REF_RE = re.compile(r"\[\[\d+\]\([^)]*\)(?!\])")
# A markdown link to this very site.
_SITE_LINK_RE = re.compile(rf"\[([^\]]*)\]\(({re.escape(config.SITE_BASE_URL)}[^\s)]*)\)")
_WORD_RE = re.compile(r"[^\w\s]", re.UNICODE)


def estimate_tokens(text: str) -> int:
    """Approximate token count for a budget guard: ~4 characters per token."""
    return math.ceil(len(text) / 4)


def _normalize_tokens(text: str) -> list[str]:
    """Lowercase, drop punctuation, collapse whitespace → a token list for overlap checks."""
    return _WORD_RE.sub(" ", text.lower()).split()


def _paragraphs(text: str) -> list[str]:
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def _ngrams(tokens: list[str], n: int) -> set[tuple[str, ...]]:
    return (
        {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}
        if len(tokens) >= n
        else set()
    )


def _find_quotes(text: str) -> list[str]:
    return [next(g for g in m.groups() if g is not None) for m in _QUOTE_RE.finditer(text)]


def _strip_quotes(text: str) -> str:
    return _QUOTE_RE.sub(" ", text)


def validate_structure(
    article: GeneratedArticle, *, allow_weekly: bool = False
) -> list[ValidationError]:
    """Frontmatter completeness + length/word/output-token caps."""
    errors: list[ValidationError] = []

    for field in config.REQUIRED_FRONTMATTER_FIELDS:
        value = getattr(article.frontmatter, field, None)
        if value is None or (isinstance(value, str) and not value.strip()) or value == []:
            errors.append(
                ValidationError(
                    code="frontmatter_incomplete",
                    message=f"required frontmatter field '{field}' is missing or empty",
                )
            )

    lead = article.frontmatter.themes[0] if article.frontmatter.themes else None
    if config.NON_DOMINANT_THEME in (article.theme, lead):
        errors.append(
            ValidationError(
                code="ai_dominant_theme",
                message=(
                    f"'{config.NON_DOMINANT_THEME}' must not be the dominant theme: GenAI is an "
                    "angle, not the subject — reframe the article around its Data, Software or "
                    f"Leadership dimension; '{config.NON_DOMINANT_THEME}' may only come 2nd or 3rd"
                    " in frontmatter.themes"
                ),
            )
        )

    weekly = re.findall(
        config.WEEKLY_FRAMING_RE, f"{article.body}\n{article.linkedin}", re.IGNORECASE
    )
    if weekly and not allow_weekly:
        errors.append(
            ValidationError(
                code="weekly_framing",
                message=(
                    f"weekly framing ({len(weekly)}x {weekly[0]!r}) in a daily article — say "
                    "« aujourd'hui », « ces derniers jours », or state the fact without a "
                    "time frame"
                ),
            )
        )

    if len(article.linkedin) > config.MAX_LINKEDIN_CHARS:
        errors.append(
            ValidationError(
                code="linkedin_too_long",
                message=(
                    f"LinkedIn post {len(article.linkedin)} > {config.MAX_LINKEDIN_CHARS} chars"
                ),
            )
        )

    if len(article.image_prompt) > config.MAX_IMAGE_PROMPT_CHARS:
        errors.append(
            ValidationError(
                code="image_prompt_too_long",
                message=(
                    f"image prompt {len(article.image_prompt)} > "
                    f"{config.MAX_IMAGE_PROMPT_CHARS} chars"
                ),
            )
        )

    unclosed = len(_UNCLOSED_REF_RE.findall(article.body))
    if unclosed:
        errors.append(
            ValidationError(
                code="malformed_reference",
                message=(
                    f"{unclosed} inline reference(s) missing the closing bracket — "
                    "the form is `[[N](URL)]`"
                ),
            )
        )

    word_count = len(article.body.split())
    if word_count > config.MAX_ARTICLE_WORDS:
        errors.append(
            ValidationError(
                code="article_too_long",
                message=f"article {word_count} > {config.MAX_ARTICLE_WORDS} words",
            )
        )

    output_tokens = estimate_tokens(article.body + article.linkedin + article.image_prompt)
    if output_tokens > config.MAX_GENERATE_OUTPUT_TOKENS:
        errors.append(
            ValidationError(
                code="output_too_large",
                message=f"~{output_tokens} > {config.MAX_GENERATE_OUTPUT_TOKENS} output tokens",
            )
        )

    return errors


def validate_copyright(
    article: GeneratedArticle, sources: list[ContextSource]
) -> list[ValidationError]:
    """Deterministic copyright rules over the original sources.

    Quoted spans (`« »` / `"…"`) are governed by the quote rules; the wholesale-reproduction
    n-gram check runs on the body with quotes *stripped*, so a legitimate ≤30-word attributed
    quote is not double-flagged as reproduction.
    """
    errors: list[ValidationError] = []
    body = article.body

    # 1. Direct-quote length and per-source count.
    #
    # A quote counts toward a source's per-source limit only when it appears verbatim in
    # *exactly one* source. With many topically-overlapping sources, a short normalized quote is
    # a substring of several sources' markdown; attributing it to every container inflates counts
    # and trips `too_many_quotes` on phrasing the article never over-quoted (the model then can't
    # satisfy the retry). A span shared by ≥2 sources is common reporting, not single-source
    # over-quoting, so it pins to none. Identical spans are de-duplicated.
    per_source_quotes: dict[str, list[str]] = {s.url: [] for s in sources}
    normalized_sources = {s.url: " ".join(_normalize_tokens(s.markdown)) for s in sources}
    seen_quotes: set[str] = set()
    for quote in _find_quotes(body):
        normalized_quote = " ".join(_normalize_tokens(quote))
        if not normalized_quote or normalized_quote in seen_quotes:
            continue
        seen_quotes.add(normalized_quote)
        if len(quote.split()) > config.MAX_QUOTE_WORDS:
            errors.append(
                ValidationError(
                    code="quote_too_long",
                    message=f"direct quote exceeds {config.MAX_QUOTE_WORDS} words",
                )
            )
        # Only substantial spans count toward the per-source limit: short quoted spans are
        # product names / labels / emphasis, not copyrightable excerpts.
        if len(quote.split()) < config.MIN_COUNTED_QUOTE_WORDS:
            continue
        containing = [url for url, text in normalized_sources.items() if normalized_quote in text]
        if len(containing) == 1:
            per_source_quotes[containing[0]].append(quote)
    for source in sources:
        quotes = per_source_quotes[source.url]
        if len(quotes) > config.MAX_QUOTES_PER_SOURCE:
            errors.append(
                ValidationError(
                    code="too_many_quotes",
                    # Include the offending spans so burn-in can judge real over-quoting vs a
                    # validator artefact without re-running.
                    message=(
                        f"more than {config.MAX_QUOTES_PER_SOURCE} quote(s) from "
                        f"{source.url}: {quotes!r}"
                    ),
                )
            )

    # 2. Wholesale reproduction: shared run of ≥ WHOLESALE_NGRAM tokens, quotes excluded.
    article_ngrams: set[tuple[str, ...]] = set()
    for paragraph in _paragraphs(_strip_quotes(body)):
        article_ngrams |= _ngrams(_normalize_tokens(paragraph), config.WHOLESALE_NGRAM)
    for source in sources:
        source_ngrams: set[tuple[str, ...]] = set()
        for paragraph in _paragraphs(source.markdown):
            source_ngrams |= _ngrams(_normalize_tokens(paragraph), config.WHOLESALE_NGRAM)
        shared = source_ngrams & article_ngrams
        if shared:
            # Surface one shared run so burn-in can tell genuine copying from common boilerplate
            # (e.g. a stock funding-round phrase) without re-running.
            sample = " ".join(next(iter(shared)))
            errors.append(
                ValidationError(
                    code="wholesale_reproduction",
                    message=f"article reproduces a passage of {source.url} verbatim: {sample!r}",
                )
            )

    # 3. Attribution: a referenced source (name/domain in body) must link its URL.
    #
    # The domain check must only match a domain mentioned in *readable prose*, not one merely
    # embedded inside another citation's markdown link target — e.g. two sources sharing a
    # tracking-redirector domain (`tracking.tldrnewsletter.com/CL0/...`) or the same publication
    # would otherwise cross-contaminate: citing source A makes A's domain appear in body text via
    # its own `(url)`, which then falsely flags every *other*, genuinely-uncited source B on that
    # same domain as "referenced but not attributed" (the 2026-07-31 burn-in false positive).
    prose_only = re.sub(r"\]\(https?://[^\s)]+\)", "]", body)
    lower_prose = prose_only.lower()
    for source in sources:
        domain = urlparse(source.url).netloc.lower().removeprefix("www.")
        referenced = (domain and domain in lower_prose) or (
            bool(source.title) and source.title.lower() in lower_prose
        )
        if referenced and source.url not in body:
            errors.append(
                ValidationError(
                    code="missing_attribution",
                    message=f"source {source.url} is referenced but its link is absent",
                )
            )

    return errors


def _invalid_backlinks(body: str, known: set[str], limit: int) -> list[tuple[re.Match[str], str]]:
    """Every link to this site that breaks the backlink rules, with the reason."""
    sources_at = body.find("\n## Sources")
    kept = 0
    invalid: list[tuple[re.Match[str], str]] = []
    for match in _SITE_LINK_RE.finditer(body):
        url = match.group(2)
        if url not in known:
            invalid.append((match, f"{url} is not the `url` of a past article you were given"))
        elif sources_at != -1 and match.start() > sources_at:
            invalid.append((match, f"{url} is listed after the body, but is not a source"))
        elif kept >= limit:
            invalid.append((match, f"{url} exceeds the {limit} backlinks allowed"))
        else:
            kept += 1
    return invalid


def validate_backlinks(
    body: str, known: set[str], limit: int = config.MAX_BACKLINKS
) -> list[ValidationError]:
    """Links to past articles must point at a real one, stay few, and stay out of the Sources."""
    return [
        ValidationError(code="invalid_backlink", message=f"backlink to a past article: {reason}")
        for _, reason in _invalid_backlinks(body, known, limit)
    ]


def strip_invalid_backlinks(body: str, known: set[str], limit: int = config.MAX_BACKLINKS) -> str:
    """Replace each offending link by its text: the article ships, a dead link does not."""
    for match, _ in reversed(_invalid_backlinks(body, known, limit)):
        body = body[: match.start()] + match.group(1) + body[match.end() :]
    return body


def validate_positions(article: GeneratedArticle, known: set[str]) -> list[ValidationError]:
    """A declared position must be one of those offered."""
    return [
        ValidationError(
            code="unknown_position",
            message=(
                f"position {name!r} is not in `positions`: remove it, and any first person "
                "it was meant to back"
            ),
        )
        for name in article.frontmatter.positions
        if name not in known
    ]


def validate_article(
    article: GeneratedArticle,
    sources: list[ContextSource],
    past_urls: set[str] | None = None,
    position_ids: set[str] | None = None,
) -> ValidationReport:
    """Combine every validation of the daily article into one report (the gate of record)."""
    return ValidationReport(
        errors=[
            *validate_structure(article),
            *validate_copyright(article, sources),
            *validate_backlinks(article.body, past_urls or set()),
            *validate_positions(article, position_ids or set()),
        ]
    )
