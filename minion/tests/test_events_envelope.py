"""The envelope reader against the contract's own cases (tests/fixtures/regie/envelope/)."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import REGIE, T0

from minion.events.envelope import read_usage, usage_of
from minion.events.models import LlmCallEvent

CASES = sorted((REGIE / "envelope").glob("*.envelope.json"))


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def test_the_cases_are_there() -> None:
    # A glob that matched nothing would make the replay below pass on no case at all.
    assert {case.name.split(".")[0] for case in CASES} >= {
        "real-auth-error",
        "synthetic-rate-limit",
        "synthetic-success",
    }


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.name.split(".")[0])
def test_each_envelope_gives_the_expected_usage(
    case: Path, contract: Callable[[dict[str, Any]], None]
) -> None:
    envelope = _load(case)
    expected = _load(case.with_name(case.name.replace(".envelope.", ".expected.")))
    usage = usage_of(envelope)
    assert usage is not None
    assert usage.model_dump(mode="json") == expected
    # The same from the text `claude` printed, and it fits an `llm_call` as it is.
    assert read_usage(json.dumps(envelope)) == usage
    event = LlmCallEvent(
        id="c-test",
        run_id=None,
        module="veille",
        zone="perso",
        agent="generate",
        ts=T0,
        attempt=1,
        **usage.model_dump(),
    )
    contract(json.loads(event.model_dump_json()))


def test_an_error_envelope_can_say_success() -> None:
    envelope = _load(REGIE / "envelope" / "real-auth-error.envelope.json")
    assert envelope["subtype"] == "success"
    usage = usage_of(envelope)
    assert usage is not None and usage.is_error and usage.error_kind == "auth"


@pytest.mark.parametrize(
    "stdout",
    [
        "",
        "plain text",
        "{}",
        '{"result": "x", "total_cost_usd": 1}',
        "[1]",
        "null",
        '{"is_er',
        None,
    ],
)
def test_what_is_not_an_envelope_measures_nothing(stdout: object) -> None:
    # No zeros invented: the caller, which knows how the call ended, says what it was.
    assert read_usage(stdout) is None


@pytest.mark.parametrize(
    ("envelope", "kind"),
    [
        ({"is_error": True, "api_error_status": 401}, "auth"),
        ({"is_error": True, "api_error_status": 529}, "api"),
        ({"is_error": True, "result": "Usage limit reached"}, "rate_limit"),
        ({"is_error": True, "terminal_reason": "api_error"}, "api"),
        ({"is_error": True, "result": "something else"}, "other"),
        ({"is_error": False, "result": "the article mentions OAuth and rate limits"}, None),
    ],
)
def test_error_kinds(envelope: dict[str, object], kind: str | None) -> None:
    usage = usage_of(envelope)
    assert usage is not None and usage.error_kind == kind


def test_odd_values_degrade_to_unknown_never_to_a_crash() -> None:
    usage = usage_of(
        {
            "is_error": False,
            "duration_ms": "soon",
            "num_turns": True,
            "total_cost_usd": -1,
            "usage": {"input_tokens": 1},  # no output: not a count of the exchange
            "modelUsage": {
                "m" * 200: {"inputTokens": 1, "outputTokens": 2, "costUSD": "free"},
                "junk": "not a breakdown",
                **{f"model-{i:02d}": {} for i in range(20)},
            },
        }
    )
    assert usage is not None
    assert (usage.duration_ms, usage.num_turns, usage.cost_usd, usage.tokens) == (
        None,
        None,
        None,
        None,
    )
    assert len(usage.by_model) == 12  # the contract's ceiling
    assert all(len(entry.model) <= 80 for entry in usage.by_model)
    # An unknown share is left out of its entry, not written as null.
    assert usage.by_model[-1].model_dump() == {"model": "model-10"}
