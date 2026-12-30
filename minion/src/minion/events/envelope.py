"""What `claude -p --output-format json` prints, read into the usage fields of an `llm_call`.

The contract comes with envelopes and the fields each must give (tests/fixtures/regie/envelope/);
test_events_envelope.py replays them here. Two traps they pin down:

- an error envelope can say `"subtype": "success"`: only `is_error` tells;
- cost and tokens are the CLI's own account of the call. When there is no envelope at all (a
  timeout, a crash, plain text) nothing was measured, and `read_usage` returns None rather than
  zeros: `claude_cli.run_claude`, which knows how the call ended, says what kind of end it was.

The CLI's message is read to tell an expired login from a rate limit, and is not kept: only the
word leaves this module.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import cast

from minion.events.models import (
    MAX_MODEL_NAME,
    MAX_MODELS,
    ErrorKind,
    ModelUsage,
    Tokens,
    Usage,
)

# The envelope counts tokens in snake_case, its per-model breakdown in camelCase.
_TOKEN_KEYS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("input", ("input_tokens", "inputTokens")),
    ("output", ("output_tokens", "outputTokens")),
    ("cache_read", ("cache_read_input_tokens", "cacheReadInputTokens")),
    ("cache_creation", ("cache_creation_input_tokens", "cacheCreationInputTokens")),
)
_AUTH_MARKERS = ("failed to authenticate", "oauth", "invalid api key", "auth login", "/login")
_LIMIT_MARKERS = ("rate limit", "usage limit", "too many requests")


def _count(value: object) -> int | None:
    """A whole, non-negative number, or None. `True` is not a count."""
    if isinstance(value, bool) or not isinstance(value, int | float) or value < 0:
        return None
    return int(value)


def _amount(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float) or value < 0:
        return None
    return float(value)


def _tokens(usage: object) -> Tokens | None:
    """The token counts, or None unless both sides of the exchange are counted."""
    if not isinstance(usage, Mapping):
        return None
    given = cast("Mapping[str, object]", usage)
    found: dict[str, int] = {}
    for name, keys in _TOKEN_KEYS:
        for key in keys:
            count = _count(given.get(key))
            if count is not None:
                found[name] = count
                break
    if "input" not in found or "output" not in found:
        return None
    return Tokens(**found)


def _by_model(model_usage: object) -> list[ModelUsage]:
    if not isinstance(model_usage, Mapping):
        return []
    found: list[ModelUsage] = []
    specs = cast("Mapping[object, object]", model_usage)
    for name in sorted(specs, key=str):
        spec = specs[name]
        if not isinstance(spec, Mapping):
            continue
        given = cast("Mapping[str, object]", spec)
        found.append(
            ModelUsage(
                model=str(name)[:MAX_MODEL_NAME],
                tokens=_tokens(given),
                cost_usd=_amount(given.get("costUSD", given.get("cost_usd"))),
            )
        )
    return found[:MAX_MODELS]


def _error_kind(envelope: Mapping[str, object]) -> ErrorKind | None:
    if not envelope.get("is_error"):
        return None
    status = envelope.get("api_error_status")
    if status == 429:
        return "rate_limit"
    if status in (401, 403):
        return "auth"
    said = str(envelope.get("result") or "").lower()
    if any(marker in said for marker in _AUTH_MARKERS):
        return "auth"
    if any(marker in said for marker in _LIMIT_MARKERS):
        return "rate_limit"
    if isinstance(status, int) or envelope.get("terminal_reason") == "api_error":
        return "api"
    return "other"


def usage_of(envelope: object) -> Usage | None:
    """The usage an envelope reports; None when `envelope` is not one."""
    if not isinstance(envelope, Mapping) or "is_error" not in envelope:
        return None
    given = cast("Mapping[str, object]", envelope)
    return Usage(
        is_error=bool(given.get("is_error")),
        error_kind=_error_kind(given),
        duration_ms=_count(given.get("duration_ms")),
        num_turns=_count(given.get("num_turns")),
        tokens=_tokens(given.get("usage")),
        cost_usd=_amount(given.get("total_cost_usd")),
        by_model=_by_model(given.get("modelUsage")),
    )


def read_usage(stdout: object) -> Usage | None:
    """The usage of a call from what it printed; None when that is not an envelope."""
    if not isinstance(stdout, str):
        return None
    try:
        return usage_of(json.loads(stdout))
    except (ValueError, RecursionError):
        return None
