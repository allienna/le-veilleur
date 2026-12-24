"""The `/generate` spec and the Python models must agree.

`.claude/commands/generate.md` is the prompt shipped in the image; `GeneratedArticle` is what the
pipeline parses its output into. They are written in different files, in different languages, and
nothing but this test stops them from drifting — a drift that would only surface as a failed
production run.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from minion import config
from minion.generate.models import GeneratedArticle
from minion.knowledge.models import BackgroundFiche, MemoryEntry
from minion.publish.serialize import count_sources
from minion.voice import OfferedPosition

SPEC = Path(__file__).resolve().parents[1] / ".claude" / "commands" / "generate.md"


def _spec_text() -> str:
    return SPEC.read_text(encoding="utf-8")


def _contract_example() -> dict[str, object]:
    """The first ```json block in the spec that carries the output shape (has a `body` key)."""
    for block in re.findall(r"```json\n(.*?)```", _spec_text(), re.DOTALL):
        # The example uses `…` placeholders, so swap them for parseable strings.
        candidate = block.replace("…", "x")
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict) and "body" in parsed:
            return parsed
    raise AssertionError("no output-shape example found in generate.md")


def test_spec_exists_where_the_dockerfile_copies_it() -> None:
    assert SPEC.is_file(), f"missing {SPEC}"


def test_contract_example_validates_against_the_model() -> None:
    """`extra="forbid"` means a stray key in the spec's example is a real production failure."""
    article = GeneratedArticle.model_validate(_contract_example())
    assert article.frontmatter.themes


def test_spec_lists_exactly_the_configured_themes() -> None:
    spec = _spec_text()
    for theme in config.THEME_ALLOWLIST:
        assert f"`{theme}`" in spec, f"theme {theme!r} missing from the spec's allowlist"


def test_spec_states_the_editorial_line() -> None:
    """`validate_structure` rejects an IA-led article; a spec that doesn't say so sends the model
    into a retry it cannot anticipate."""
    spec = _spec_text()
    assert "Ligne éditoriale" in spec
    assert f"`theme` must never be `{config.NON_DOMINANT_THEME}`" in spec
    assert "theme_hint" in spec
    assert "« cette semaine »" in spec


def test_contract_example_obeys_the_editorial_line() -> None:
    article = GeneratedArticle.model_validate(_contract_example())
    assert config.NON_DOMINANT_THEME not in (article.theme, article.frontmatter.themes[0])


def test_spec_states_the_real_caps() -> None:
    """A cap stated wrongly in the prompt sends the model into a retry loop it cannot exit."""
    spec = _spec_text()
    assert str(config.MAX_LINKEDIN_CHARS) in spec
    assert str(config.MAX_IMAGE_PROMPT_CHARS) in spec
    assert str(config.WHOLESALE_NGRAM) in spec
    assert str(config.MAX_QUOTE_WORDS) in spec


def test_spec_forbids_the_frontmatter_keys_the_model_would_reject() -> None:
    spec = _spec_text()
    for key in ("image", "sources", "description", "tags", "kind"):
        assert f"`{key}`" in spec, f"the spec must tell the model not to emit {key!r}"


def test_spec_documents_recent_history_input() -> None:
    """The runner threads `recent_history` into the context file (`generate/runner.py`); the spec
    must document it as an input field or the model has no idea it exists."""
    spec = _spec_text()
    assert "recent_history" in spec


def test_spec_documents_memory_and_its_limits() -> None:
    spec = _spec_text()
    for field in MemoryEntry.model_fields:
        assert f'"{field}"' in spec, f"memory field {field!r} missing from the spec's input shape"
    for field in BackgroundFiche.model_fields:
        assert f'"{field}"' in spec, f"background field {field!r} missing from the spec"
    assert '"background_file"' in spec
    assert f"**0 to {config.MAX_BACKLINKS} rappels" in spec


def test_spec_documents_positions() -> None:
    spec = _spec_text()
    for field in OfferedPosition.model_fields:
        assert f'"{field}"' in spec, f"position field {field!r} missing from the spec"
    assert "**The first person singular comes only from `positions`.**" in spec


def test_spec_leaves_the_ai_mention_to_the_site() -> None:
    """It lives in site/src/layouts/ArticleLayout.astro alone."""
    assert "m'appuyant sur une IA" not in _spec_text()


def test_spec_backlink_example_passes_validation() -> None:
    [url] = re.findall(rf"\(({re.escape(config.SITE_BASE_URL)}[^)]*)\)", _spec_text())
    assert url == config.ARTICLE_URL_TEMPLATE.format(date="2026-12-04")


def test_spec_sources_example_is_parseable_by_count_sources() -> None:
    """The article template's Sources list must match the parser that derives the source count,
    or every published article would claim `sources: 0`."""
    template = re.search(r"```markdown\n(.*?)```", _spec_text(), re.DOTALL)
    assert template is not None
    assert count_sources(template.group(1)) == 5  # the five entries in the template


def test_env_var_override_lets_the_pipeline_run_without_gcp(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """`just run` on a laptop has no GCP credentials, so every secret must be overridable by an
    environment variable. If this breaks, a local run dies inside the Secret Manager client."""
    from minion import secrets

    assert secrets.env_var_for("gemini-api-key") == "GEMINI_API_KEY"
    assert secrets.env_var_for("gmail-oauth-refresh-token") == "GMAIL_OAUTH_REFRESH_TOKEN"

    monkeypatch.setenv("GITHUB_PAT", "ghp-from-env")
    # No Secret Manager client is constructed at all when the override is present.
    monkeypatch.setattr(
        secrets, "_client", lambda: (_ for _ in ()).throw(AssertionError("hit Secret Manager"))
    )
    assert secrets.require("github-pat") == "ghp-from-env"
