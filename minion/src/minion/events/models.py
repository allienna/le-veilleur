"""The two events, shaped as the régie's contract wants them.

The contract is JSON Schema with `additionalProperties: false`; tests/fixtures/regie/ holds a copy
and the tests validate every emitted event against it. Nothing validates at run time but these
models, so they carry the same patterns and bounds: an event that would break the contract fails
here and is dropped by the recorder, rather than written and refused by its reader.

Where the contract refuses a `null`, the field is left out when unknown (`_Sparse`). Where it
admits one, the `null` is written: « not measured » is information.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    StringConstraints,
    model_serializer,
    model_validator,
)

ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$"

Trigger = Literal["schedule", "catchup", "app", "manual"]
Where = Literal["local", "cloud"]
RunState = Literal["running", "succeeded", "failed", "skipped"]
FinalState = Literal["succeeded", "failed", "skipped"]
ErrorKind = Literal["auth", "rate_limit", "timeout", "api", "schema", "other"]

_Id = Annotated[str, StringConstraints(pattern=ID_PATTERN)]
_Slug = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9-]{0,39}$")]
_Zone = Annotated[
    str, StringConstraints(pattern=r"^[a-z][a-z0-9-]{0,39}(/[a-z0-9][a-z0-9-]{0,39})?$")
]
_CountName = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,39}$")]
_Count = Annotated[int, Field(ge=0)]
_Amount = Annotated[float, Field(ge=0)]

# The most models one call may be split over, and the longest name of one.
MAX_MODELS = 12
MAX_MODEL_NAME = 80


class _Event(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Sparse(_Event):
    """A part of an event whose unknown fields are left out: the contract refuses a null there."""

    @model_serializer(mode="wrap")
    def _without_unknowns(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        return {name: value for name, value in data.items() if value is not None}


class Tokens(_Sparse):
    input: _Count
    output: _Count
    cache_read: _Count | None = None
    cache_creation: _Count | None = None


class ModelUsage(_Sparse):
    """The share of one model in a call."""

    model: str = Field(max_length=MAX_MODEL_NAME)
    tokens: Tokens | None = None
    cost_usd: _Amount | None = None


def _no_models() -> list[ModelUsage]:
    return []


class Usage(_Event):
    """What one attempt says of itself: the fields of an `llm_call` that come from the envelope
    `claude` prints, or from the lack of one. `cost_usd` is the CLI's own estimate, not an
    invoice; cost and tokens are None when the call died before printing anything."""

    is_error: bool
    error_kind: ErrorKind | None = None
    duration_ms: _Count | None = None
    num_turns: _Count | None = None
    tokens: Tokens | None = None
    cost_usd: _Amount | None = None
    by_model: list[ModelUsage] = Field(default_factory=_no_models, max_length=MAX_MODELS)


class LlmCallEvent(_Event):
    """One attempt of one call to a model, failures included. Never the prompt, never the answer:
    there is no field for them."""

    v: Literal[1] = 1
    type: Literal["llm_call"] = "llm_call"
    id: _Id
    run_id: _Id | None
    module: _Slug
    zone: _Zone
    agent: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,63}$")
    # The model the caller pinned; None when it left the choice to the CLI.
    model: str | None = Field(default=None, max_length=MAX_MODEL_NAME)
    ts: AwareDatetime  # when the attempt started
    duration_ms: _Count | None = None
    attempt: int = Field(ge=1)
    is_error: bool
    error_kind: ErrorKind | None = None
    num_turns: _Count | None = None
    tokens: Tokens | None = None
    cost_usd: _Amount | None = None
    by_model: list[ModelUsage] = Field(default_factory=_no_models, max_length=MAX_MODELS)


class Failure(_Event):
    """Why a run failed, as one machine word. The contract also admits a free-text `detail` in
    this zone; it is left out on purpose, because an exception message can quote a source or the
    model's output."""

    code: str = Field(pattern=r"^[a-z][a-z0-9_]{1,39}$")


def _no_counts() -> dict[str, int]:
    return {}


class RunEvent(_Event):
    """One state of one pass of a job. Two states share a `run_id`: `running` when it starts, then
    how it ended; the reader keeps the last one."""

    v: Literal[1] = 1
    type: Literal["run"] = "run"
    run_id: _Id
    module: _Slug
    zone: _Zone
    job: _Slug
    trigger: Trigger
    where: Where
    started_at: AwareDatetime
    status: RunState
    ended_at: AwareDatetime | None = None
    duration_s: _Count | None = None
    noop: bool | None = None  # the pass had nothing to do; None while running
    failure: Failure | None = None
    counts: dict[_CountName, _Count] = Field(default_factory=_no_counts, max_length=20)
    version: str | None = Field(default=None, max_length=64)

    @model_validator(mode="after")
    def _a_failed_run_says_why(self) -> RunEvent:
        if self.status == "failed" and self.failure is None:
            raise ValueError("a failed run needs a failure code")
        return self
