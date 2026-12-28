# CLAUDE.md — le-veilleur

Read this first; it is the map of how to build, check and operate every part of this repo.

## Context

Automated daily LinkedIn tech-watch. Author: Aurélien Allienne, Engineering Director & GenAI
Architect at SFEIR Lille. The pipeline runs unattended at 06:00 Europe/Paris and publishes to
GitHub Pages; nothing here is meant to require a human on a good day.

## Layout

| Dir | Stack | Manager | Role |
|---|---|---|---|
| `site/` | Astro 5 + Tailwind | `npm` (in `site/`) | The public site. Deployed to Pages on any push touching `site/**`. |
| `minion/` | Python 3.12 + Pydantic | `uv` (in `minion/`) | The pipeline. A standalone uv project, not a workspace member. |
| `infra/` | Terraform | — | Cloud Run Job, Scheduler, IAM, budget kill-switch. |
| `functions/` | Python | — | `budget-killswitch`: the Cloud Function `infra/killswitch.tf` deploys. |
| `scripts/` | bash + Python | root `uv` | Deploy helpers; two local on-demand tools. |
| `linkedin/` | markdown | — | One LinkedIn draft per day, committed by the pipeline. |

Toolchain is pinned in `mise.toml` — run `mise install` once per clone. A root `Justfile` wraps
everything: run `just` for the list. Prefer `just` recipes over calling scripts directly.

## Commands

```bash
just check          # ruff + ruff format + pyright + pytest on minion/ — the same gates CI runs
just test           # pytest only
just test-integration  # pytest -m integration — hits real Claude/Imagen/GitHub; needs the secrets
just build          # astro build — the real content gate (zod validates every frontmatter)
just run [DATE]     # the whole pipeline locally; needs the four secrets in the env
just digest-dry-run WEEK  # the weekly digest, written under data/digest/, nothing published
just image          # build the amd64 image and smoke it
just tf-check       # terraform fmt + validate
```

## The eleven pipeline steps

`gmail` → `scrape` → `validate_input` → `archive` → `assemble` → `generate` → `validate_output`
→ `imagen` → `github` → `fiches` → `podcast`

Ordering is fixed by `config.STEP_ORDER`, which is `tuple(StepName)`. `minion/README.md` describes
each step; `minion/src/minion/cli.py` is the composition root and the only place that knows which
adapter is real.

The weekly digest (`minion digest`, `minion/src/minion/digest/`) is a separate sequence on its own
Cloud Run Job, Sunday 08:00 Paris. It reuses the steps' adapters but is not in `STEP_ORDER`.

## Invariants worth knowing before you change things

**The site's content schema is the contract.** `site/src/content/config.ts` defines the `articles`,
`blog`, `digests`, `fiches` and `podcasts` collections. `minion/src/minion/publish/serialize.py` must emit exactly those
shapes — if the two drift, `astro build` fails, which is the gate. Fiche frontmatter keys are
**English** (`url`, `authors`, `keywords`, `theme`, `tone`, `used_in`); French keys break the schema.

**The page lays out an article's last sections itself.** `## Aussi dans la veille`, `## Sources` and
`## Pour aller plus loin` are taken out of the rendered body by `site/remark-article-parts.mjs` and
read back by `site/src/lib/article.ts`. Those names and their line formats are a contract with the
`/generate` spec: change the three together. A blog post's `## Sources` is laid out by the page too
(`blogSources`), one `- Author, [Title](URL), date` per line; a line without a link fails
the build. A link in the text to one of those URLs gets its numbered note by itself (`withLinkNotes`).

**What the model writes is shown as text, never as HTML.** `site/untrusted-markdown.mjs` turns tags and
`javascript:` links into text in articles, digests and fiches, for Astro (`remarkUntrusted`) and for the
layouts (`renderUntrusted`): render nothing of theirs with `marked` directly. Blog posts keep their HTML.
`npm test` in `site/` checks it, before each deploy.

**A blog post waits for its date.** `site/src/lib/blog.ts` leaves posts dated ahead out of the build; the
pipeline's morning commit rebuilds the site and puts them online, and `deploy.yml` also runs daily in
case there is none. Read posts through `publishedPosts`,
never `getCollection('blog')`.

**The site's idea is a night round.** Night ground to search, day ground to read; each edition carries
the real moon of its night (`site/src/lib/moon.ts`); amber is for what is lit, never for text on a
light ground. What the author writes himself (`blog`) gets no moon. Pages use the light WebP versions
of `public/images` built by `site/src/pages/img/`; the committed PNGs stay as the pipeline made them.

**The owl is the same one every day because its picture is sent.** `publish/owl.png` goes with every
image request, next to `config.IMAGEN_BRAND_TEMPLATE` (the style). `/generate` writes the scene only:
one idea, one gesture, at night. Changing the style means changing those three together.

**The site serves the pipeline's memory.** `site/src/pages/knowledge.json.ts` derives one JSON index
from the articles and fiches at each build; `minion/src/minion/knowledge/` reads it back. Git stays
the source of truth. The two files are a contract: change them together. A run that cannot load the
index carries on without memory.

**A fiche analyses its source, it does not translate it.** The prompt is in `fiches/runner.py`. It
searches the past fiches and links to one (`config.FICHE_URL_TEMPLATE`) only when it changes what the
reader concludes, three at most, often none; `steps/fiches.py` unlinks any other. `MAX_FICHE_WORDS` is what catches a
translation, sent back once. Fiches dated up to 2026-12-25 are often translations: they stay as they are.

**Two mails follow a run, and they must not mix.** `notify/letter.py` is the newsletter: sent only when
an edition is online, and written for subscribers to come, so nothing about the run or the author's
tools goes in it. `notify/message.py` (and `digest/message.py`) is the author's « coulisses », sent
whatever the outcome; it is the only failure signal. Gmail drops SVG, web fonts and `data:` images:
pictures are attached (`InlineImage`). `notify/moon.py` mirrors `site/src/lib/moon.ts`.

**Themes are a closed French vocabulary**, defined once in `config.THEME_PRIORITY`:
`Data`, `Software`, `Leadership`, `Tech`, `Sécurité`, `Géopolitique`, `IA` (editorial priority
order; IA may not lead an article — a *soft* `validate_structure` error, retried but tolerated on
the last attempt). Articles carry up to three in `themes`; fiches carry a single `theme` with
`Autre` as the schema default — two different fields, do not conflate them.

**`sources` is derived, never declared.** `serialize.count_sources` counts the numbered entries
under the body's `## Sources` heading. The model is not asked for the number, so it cannot drift
from what the article actually cites — which means the Sources list format
(`N. [Titre](URL)`, one per line) is load-bearing.

**The `/generate` spec is production code.** `minion/.claude/commands/generate.md` is what the
runtime executes and what ships in the image. `tests/test_generate_contract.py` asserts it agrees
with the Pydantic models, the caps and the theme allowlist — keep them in step. `digest.md` is the
same for the weekly digest, checked by `tests/test_digest.py`. The digest gets no `vécu`: nothing records
that it told one.

**An article's « je » comes from the notebook, never from the model.**
`minion/src/minion/voice/positions.md` holds the author's positions, each validated by the author; the
article declares the ones it used (`positions` in its frontmatter), and a `vécu` rests for 60 days.
The repo is public: only what could be published goes there, with no recognisable client. The AI
mention lives only in `site/src/layouts/ArticleLayout.astro`. Style is measured in the `article
style` log line (`generate/style.py`), never enforced; `unbackedFirstPerson` should stay at 0.

**`ANTHROPIC_API_KEY` must stay absent.** `secrets.py` raises at import if it is set, and every
`claude` subprocess strips it and injects `CLAUDE_CODE_OAUTH_TOKEN` instead. The API-key path is a
documented break-glass (`infra/RUNBOOK.md` §3c), not a toggle.

**What the model may do is set in one place, `minion/src/minion/claude_cli.py`.** It reads pages
written by strangers, so it gets no tool, or `Read` and `Grep` in a fresh directory when there are past
fiches to search: no shell, no network, no writing. Never start `claude` elsewhere, never add a tool
that runs or fetches. The context goes through stdin with `@` escaped, because an `@/path` in a source
would attach that file. The CLI is pinned in the Dockerfile; `scripts/tool_limit_smoke.py` replays
forbidden calls against it.

**Two container facts that cost a day each to learn:** the image runs as a **non-root** user whose
`~/.claude` must be writable, and the Job needs **1Gi** of memory
(512Mi OOM-kills mid-`generate` and leaves no trace, because nothing runs on SIGKILL).

**No database.** Run state is in-process; the durable trace is Cloud Logging and the artefacts are
git. The one exception is the `archive` step's private bucket (`infra/intake.tf`): excerpts of every
source read, which must never be committed here because this repo is public. It is best-effort, and
no article depends on it. A run whose commit fails is lost and must be replayed — `--date` is deterministic, because the
Gmail window is a pure function of the date (the 24h ending at 06:00 Paris).

## Conventions

- **Python**: Pydantic at every I/O boundary; `ruff` lint + format; `pyright` strict; no `print`
  outside the logging boundary. Every external boundary is a `Protocol` in a `*/ports.py` with a
  real adapter and an in-memory double in `fakes.py` — tests are hermetic, no network.
- **Terraform**: `fmt` + `validate` in CI. Secret *slots* are Terraform's; secret *values* never
  are — `scripts/add-secret-versions.sh` adds versions so nothing lands in the state file.
- **Commits**: Conventional Commits. Never `git add .` — stage explicitly.
- **The daily commit is the pipeline's**, on `main`, touching `site/**` and `linkedin/**`. Avoid
  pushing to `site/**` between 06:00 and 06:15 Paris.

## Skills

- `/blog <slug>` — publish a personal blog post to `site/src/content/blog/`. The mascot bible it
  references lives in `minion/.claude/commands/generate.md`; there is deliberately only one copy.
