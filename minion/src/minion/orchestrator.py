"""The run state machine.

`run_pipeline` mints a per-attempt ULID, takes the global lock (aborting if another run holds
it), records the run as `running`, drives the steps recording each one, finalizes the run, and
releases the lock — on success or failure.

Invariants enforced here:
- Idempotent replay: `start_run` overwrites the record for `date` and clears its previous
  steps, so a re-run for the same date leaves no duplicates or orphans.
- Concurrency guard: a second invocation while a run is live aborts `already_running` and
  executes no steps — and, crucially, does NOT touch the record for `date` (it belongs to the
  live run).
- Observable steps: every step is recorded `running` → terminal with timestamps; a raising step
  is recorded `failure` and halts the remaining steps.
- Watched from outside: the run tells the régie that it started, then how it ended
  (`minion/events/`), in a few words and numbers. An aborted run tells nothing: it never started.
  Nothing that goes wrong while telling can change the run.
"""

from __future__ import annotations

from typing import cast

from minion import config, events
from minion.clock import Clock, new_run_id
from minion.events.models import FinalState
from minion.ingest.models import SourceSet
from minion.logging import bind
from minion.models import ALREADY_RUNNING, Lock, Run, RunStatus, RunStep, StepName
from minion.podcast.models import PodcastArtifact
from minion.steps import STEPS, Step, StepContext
from minion.store.ports import LockStore, RunStore

# How a run's outcome reads in its `run` event. Anything else is a failure.
_EVENT_STATE: dict[RunStatus, FinalState] = {
    RunStatus.success: "succeeded",
    RunStatus.success_with_warnings: "succeeded",
    RunStatus.skipped: "skipped",
}


def _failure_code(status: RunStatus, failed_step: StepName | None) -> str:
    """The step that failed, as one word. The run's own `error` carries the exception's message,
    which can quote a source or the model: that stays in the logs and the author's mail."""
    return status.value if failed_step is None else f"{failed_step.value}_failed"


def _event_counts(data: dict[str, object], done: list[StepName], warned: bool) -> dict[str, int]:
    """A few numbers for the `run` event: how far the run went and what it made. Numbers only —
    no title, no URL, no reason in words."""
    counts = {
        "steps": len(done),
        "articles": int(StepName.github in done),
        "episodes": int(isinstance(data.get("podcast"), PodcastArtifact)),
        "warnings": int(warned),
    }
    sources = data.get("sources")
    if isinstance(sources, SourceSet):
        counts["sources"] = len(sources.sources)
        counts["sources_ok"] = sources.ok_count
    return counts


def run_pipeline(
    date: str,
    *,
    run_store: RunStore,
    lock_store: LockStore,
    clock: Clock,
    steps: tuple[Step, ...] = STEPS,
    data_out: dict[str, object] | None = None,
) -> Run:
    """Execute the pipeline for `date`. Returns the final (assembled) run, or an in-memory
    aborted run if the concurrency guard tripped.

    When `data_out` is given, it is filled with the final step data bag (e.g. the generated
    `article`) before returning — the caller's only way to reach that content, since it is
    otherwise local to this call and never persisted (no datastore)."""
    run_id = new_run_id()
    log = bind(run_id)
    started_at = clock.now()

    lock = Lock(run_id=run_id, date=date, started_at=started_at)
    if not lock_store.acquire(lock):
        log.warning("run aborted: already_running")
        # Do not record — the run for `date` belongs to the live run that holds the lock.
        return Run(
            run_id=run_id,
            date=date,
            status=RunStatus.aborted,
            started_at=started_at,
            ended_at=clock.now(),
            error=ALREADY_RUNNING,
            steps=[],
        )

    recorder = events.current()
    try:
        run_store.start_run(
            Run(run_id=run_id, date=date, status=RunStatus.running, started_at=started_at, steps=[])
        )
        # Written now, not with the final state: a run killed halfway leaves at least this.
        recorder.start_run(config.REGIE_JOB_EDITION, fallback_id=run_id, started_at=started_at)
        log.info("run started")

        data: dict[str, object] = {}
        status = RunStatus.success
        run_error: str | None = None
        warning_reason: str | None = None  # first run-level warning, latched
        done: list[StepName] = []
        failed_step: StepName | None = None

        for step in steps:
            step_log = bind(run_id, step=step.name.value)
            step_started = clock.now()
            run_store.upsert_step(
                date, RunStep(name=step.name, status=RunStatus.running, started_at=step_started)
            )
            try:
                result = step.run(StepContext(run_id, date, clock, step_log, data))
            except Exception as exc:
                run_store.upsert_step(
                    date,
                    RunStep(
                        name=step.name,
                        status=RunStatus.failure,
                        started_at=step_started,
                        ended_at=clock.now(),
                        error=str(exc),
                    ),
                )
                step_log.exception("step failed")  # emit the traceback for Cloud Logging
                status = RunStatus.failure
                run_error = f"{step.name.value}: {exc}"
                failed_step = step.name
                break

            data.update(result.payload)
            done.append(step.name)
            run_store.upsert_step(
                date,
                RunStep(
                    name=step.name,
                    status=RunStatus.success,
                    started_at=step_started,
                    ended_at=clock.now(),
                ),
            )

            if result.warning is not None and warning_reason is None:
                # Latch the first warning: the step succeeded and the pipeline continues, but the
                # final run status downgrades to success_with_warnings unless a later
                # failure/terminal status overrides it. Per-step record stays success.
                warning_reason = result.warning
                step_log.warning("run warning latched", extra={"warning": warning_reason})

            if result.terminal_status is not None:
                # Graceful early-exit: the step succeeded but ends the run with a
                # non-failure terminal status (e.g. skipped/no_sources). Halt remaining steps.
                status = result.terminal_status
                run_error = result.reason
                step_log.info(
                    "run terminated early",
                    extra={"status": status.value, "reason": result.reason},
                )
                break

        if status is RunStatus.success and warning_reason is not None:
            # Downgrade only a clean success (a failure/terminal status takes precedence).
            status = RunStatus.success_with_warnings
            run_error = warning_reason
        # LLM cost/tokens surfaced by the generate step; absent (None) when the run never reached
        # `generate` — e.g. skipped/no_sources or an early-step failure.
        cost_usd = cast("float | None", data.get("cost_usd"))
        tokens = cast("int | None", data.get("tokens"))
        ended_at = clock.now()
        run_store.finalize_run(date, status, ended_at, run_error, cost_usd, tokens)
        state = _EVENT_STATE.get(status, "failed")
        recorder.end_run(
            state,
            ended_at=ended_at,
            failure_code=_failure_code(status, failed_step) if state == "failed" else None,
            noop=state == "skipped",
            counts=_event_counts(data, done, warning_reason is not None),
        )
        log.info("run finished", extra={"status": status.value})

        if data_out is not None:
            data_out.update(data)

        final = run_store.get_run(date)
        assert final is not None
        return final
    except BaseException:
        # Not a step's failure (those are caught above): an interrupt, or a bug here. Does nothing
        # when the run has already been given its final state.
        recorder.end_run("failed", ended_at=clock.now(), failure_code=config.REGIE_CRASHED_CODE)
        raise
    finally:
        lock_store.release(run_id)
