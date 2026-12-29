# minion

The daily pipeline: a deterministic Python state machine that shells out to the `claude` CLI for
the creative steps, packaged as a one-shot Cloud Run Job.

```bash
uv sync
uv run python -m minion run --date 2026-09-01   # defaults to today
```

## The eleven steps

| # | Step | What it does |
|---|---|---|
| 1 | `gmail` | Pull newsletters from the dedicated inbox over the 24h ending at 06:00 Paris of the run date. Extracts candidate links, strips subscriber identifiers and `utm_*` from them (`ingest/urls.py`), and de-duplicates. |
| 2 | `scrape` | Fetch each URL from its origin (`httpx`, browser-like UA) and extract main content to Markdown with `trafilatura`, in-process. Detects paywalls from the raw HTML. |
| 3 | `validate_input` | Empty mailbox → graceful `skipped/no_sources`. Otherwise require ≥5 sources OK **and** ≥50% of candidates — or ≥30 sources OK regardless of the fraction. |
| 4 | `archive` | Write every OK source (URL, title, theme hint, 1 500-character excerpt) to a private GCS bucket, cited or not, as raw material for the digests. Before `generate`, so a failed day is still remembered. Non-blocking: soft-fails to a warning. |
| 5 | `assemble` | Drop sources an earlier article already covered (same final URL or title, read from the site's `knowledge.json`), de-duplicate by title (syndication guard) and trim to the input-token budget. |
| 6 | `generate` | `claude -p` with the `/generate` spec, with the last 90 days of articles as memory so it can point back to one → one JSON artefact: theme, frontmatter, body, LinkedIn post, image prompt. |
| 7 | `validate_output` | The deterministic gate of record: length caps, frontmatter completeness, and the copyright rules. Failures are fed back and `/generate` is re-invoked. |
| 8 | `imagen` | Imagen 4 Fast via the Gemini API → PNG. On a moderation block: one softened rewrite, then ship without an image. |
| 9 | `github` | Commit the image, the article markdown and the LinkedIn post through the GitHub Contents API. |
| 10 | `fiches` | One analysis per *cited* source, compared with past fiches when one is relevant, committed to the site. Non-blocking by design. |
| 11 | `podcast` | A two-speaker French dialogue script (`claude -p`) from the same validated sources, synthesized by Cloud Text-to-Speech and uploaded to GCS, committed as a site entry. `PODCAST_ENABLED` toggle; non-blocking by design — soft-fails to a warning on any script/TTS/GCS/commit failure. |

Each step records `running` → terminal with timestamps; a raising step halts the run. A step may
also end the run gracefully (`skipped`) or latch a warning that downgrades the final status to
`success_with_warnings`.

## The weekly digest

```bash
uv run python -m minion digest --week 2026-W51 --dry-run out/   # writes locally, publishes nothing
```

`digest/` is a second, shorter sequence over the same adapters, outside `STEP_ORDER`: load the week's
articles and fiches from `knowledge.json` and its uncited sources from the intake archive, write the
article with the `/digest` spec, validate it like a daily one (« cette semaine » allowed, links to
any of the week's articles), commit it to the `digests` collection, then produce its episode. Only the
article is essential: the archive, the image and the audio each cost a warning at most.

## Design

Hexagonal: every external boundary is a `Protocol` in a `*/ports.py`, with a production adapter
and an in-memory double in `fakes.py`. The whole pipeline therefore runs hermetically in tests —
no Gmail, no Claude, no Imagen, no GitHub, no network.

Run state is in-process only (`store/memory.py`): the job is one-shot, its durable trace is Cloud
Logging, and the published artefacts live in the repo, where git is the record.

`cli.py` is the composition root and the only place that knows which adapter is real.

## Secrets

Read at run time from Secret Manager (or plain environment variables locally):
`gmail-oauth-refresh-token`, `anthropic-oauth-token`, `github-pat`, `gemini-api-key`.

`ANTHROPIC_API_KEY` is deliberately absent — `secrets.py` raises at import if it is set. The
agentic steps authenticate with `CLAUDE_CODE_OAUTH_TOKEN` only.

The `podcast` step needs no secret of its own: it authenticates by impersonating the dedicated
`podcast-sa` (`infra/podcast.tf`) from `minion-sa`'s own ambient Cloud Run credentials — no key
material is stored for it.

## Events for the régie

Each pass tells an outside reader (the « régie », which watches several jobs) what it did, as small
JSON events: a `run` when it starts and another when it ends, and one `llm_call` per attempt of a
`claude` call, failed ones included. `src/minion/events/` writes them; `claude_cli.py` and the
orchestrator are the only two places that speak to it.

They carry **metadata only**: job, status, dates, durations, a few counts, a one-word failure code,
tokens and the CLI's own cost estimate. Never a prompt, an answer, a source, a mail or an error
message — there is no field for them. And they are never worth a run: a sink that fails or does not
answer is logged by the kind of its error and then left alone.

| Variable | Effect |
|---|---|
| `REGIE_EVENTS_BUCKET` | Bucket the events go to, one object per event, written as it happens: `events/veille/<yyyy-mm-dd>/<run_id>/<nnn>-<run\|llm_call>.json`. Set on both Jobs by `infra/events.tf`. |
| `REGIE_EVENTS_DIR` | A local directory that gets the same tree. For checking a dry run; use an absolute path. |
| `REGIE_TRIGGER` | Overrides `trigger`: `schedule` (the default in Cloud Run), `manual` (the default elsewhere), `catchup` or `app`. |

With neither of the first two set, nothing is written. `run_id` is Cloud Run's execution name
(`CLOUD_RUN_EXECUTION`) when there is one, the run's own ULID otherwise.

```bash
REGIE_EVENTS_DIR=/tmp/veilleur-events just digest-dry-run 2026-W51   # calls the real `claude`
find /tmp/veilleur-events -name '*.json' | sort | xargs cat
```

The shapes are a contract kept outside this repo. `tests/fixtures/regie/` holds a copy of its two
schemas and of its envelope cases; the tests validate every event emitted against them.

## Checks

```bash
uv run ruff check . && uv run ruff format --check .
uv run pyright
uv run pytest                  # hermetic
uv run pytest -m integration   # hits real Claude / Imagen / GitHub; needs the secrets
```

## Container

Build context is this directory, and the image **must** be amd64 (Cloud Run Jobs are amd64):

```bash
docker buildx build --platform linux/amd64 -t le-veilleur-minion:dev minion/
../scripts/image-smoke.sh le-veilleur-minion:dev
```

Two container invariants worth remembering: the image runs as a **non-root** user, since the
model reads pages written by strangers (`src/minion/claude_cli.py` sets what it may do), and the
Cloud Run Job needs **1Gi** of memory — 512Mi OOM-kills mid-`generate` and leaves no trace, because
nothing runs on SIGKILL.
