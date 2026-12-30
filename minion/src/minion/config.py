"""Static configuration constants for the Minion orchestrator.

Module-level constants only — no side effects, no I/O. The 20-minute run timeout is not
enforced in-process; the Cloud Run Job `timeout` is the real ceiling (infra/job.tf) and this
constant reuses it as the stale-lock TTL.
"""

from __future__ import annotations

from datetime import timedelta
from zoneinfo import ZoneInfo

from minion.models import StepName

# Wall-clock ceiling for a single run. Reused as the lock-staleness TTL.
RUN_TIMEOUT: timedelta = timedelta(minutes=20)

# All run timestamps and the daily date key are computed in this zone (PRD: Europe/Paris).
PARIS_TZ: ZoneInfo = ZoneInfo("Europe/Paris")


# The eleven canonical pipeline steps, in execution order (the StepName enum is declaration
# ordered to match the pipeline).
STEP_ORDER: tuple[StepName, ...] = tuple(StepName)

# --- Ingestion ---------------------------------------------------------------------------

# Secret holding the operator's Gmail OAuth refresh-token JSON (authorized_user.json shape).
GMAIL_REFRESH_TOKEN_SECRET: str = "gmail-oauth-refresh-token"

# Read-only for ingestion (the pipeline never marks messages read, which keeps replay
# idempotent and avoids the broader gmail.modify scope) plus send, for the post-run notify
# email — one refresh token, both scopes.
GMAIL_SCOPES: tuple[str, ...] = (
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
)

# Sender denylist. Empty, maintained manually. An entry matches a newsletter
# when it equals the full From address (case-insensitive) or is an "@domain" suffix of it.
EXCLUDED_SENDERS: frozenset[str] = frozenset()

# Per-sender weight used to order sources before assembling /generate's context: sources are
# stable-sorted by weight (descending), so a low-weight sender's links are the first dropped
# when the token budget is tight, instead of survival being an accident of fetch order (e.g.
# TLDR's several daily editions otherwise dominating the source list by sheer link volume).
# Matches the same way as EXCLUDED_SENDERS (full address or "@domain" suffix, case-insensitive).
# An unlisted sender defaults to 1.0. Values are relative, not normalized/percentages.
#
# Weights also set each newsletter's share of the MAX_URLS pool: candidate URLs are interleaved
# across newsletters by weighted round-robin *before* the cap, so one prolific sender can no
# longer fill the whole pool by arriving first (2026-10-09: ~60% of cited sources over the
# previous 30 days came through TLDR, despite its 0.4 weight, because the cap ran in fetch order
# and the weighted sort only kicked in past the 500k-token budget, i.e. almost never).
#
# Editorial line (2026-10-09): Data, Software and Leadership first; GenAI is an angle, not the
# subject. Values below are starting points — tune them from the `per_sender` field of the
# "gmail fetched" log line.
NEWSLETTER_WEIGHTS: dict[str, float] = {
    "@tldrnewsletter.com": 0.8,
    "@dataelixir.com": 1.3,
    "@leadershipintech.com": 1.3,
    "@programmingdigest.net": 1.3,
    "@aiwithremy.com": 0.3,
}

# Per-edition weight, matched case-insensitively as a prefix of the newsletter's subject and
# taking precedence over NEWSLETTER_WEIGHTS — TLDR's editions share one sender domain, so only
# the subject tells TLDR AI from TLDR Data. Longest matching prefix wins.
NEWSLETTER_SUBJECT_WEIGHTS: dict[str, float] = {
    "TLDR AI": 0.2,
    "TLDR Data": 1.2,
    "TLDR Dev": 0.8,
}

# Per-run hard caps. Truncation is logged, never silent.
MAX_NEWSLETTERS: int = 50
MAX_URLS: int = 100

# Substrings signalling paywalled content, matched against the origin server's raw HTML —
# before trafilatura runs, since extraction may strip the paywall notice itself. The strongest
# signal is the schema.org JSON-LD `isAccessibleForFree:false` many publishers embed; the rest
# are common visible paywall CTAs. A starter set, conservative by design: a false positive
# wrongly drops a good source. Refine it against captured HTML as failures show up.
PAYWALL_MARKERS: tuple[str, ...] = (
    '"isAccessibleForFree":false',
    '"isAccessibleForFree": false',
    "This content is for subscribers only",
    "Subscribe to continue reading",
    "Subscribe to read",
    "Already a subscriber",
)

# --- Scrape / local extraction -----------------------------------------------------------
# Each candidate URL is fetched directly from its origin (httpx, browser-like UA + redirects),
# then main content is extracted in-process by trafilatura. No external scraping service / key /
# rate limit.

# Browser-like UA — many publishers 403 a bare/library client.
SCRAPE_USER_AGENT: str = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
SCRAPE_TIMEOUT: timedelta = timedelta(seconds=30)  # per-request HTTP timeout
SCRAPE_MAX_RETRIES: int = 2  # retries after the first attempt on transient errors
SCRAPE_BACKOFF_BASE: timedelta = timedelta(seconds=1)  # exponential backoff unit
# Bounded fetch-pool concurrency — politeness per-origin, not central-throttle avoidance.
SCRAPE_WORKERS: int = 6
# Minimum spacing between requests to the *same host* (2026-08-02 burn-in: newsletters that
# link dozens of posts on one host — e.g. Substack, or a tracking-redirect domain like Beehiiv's
# link.mail.beehiiv.com — got 6 workers hitting that host at once, tripping its own rate limiter
# (429/403) even though SCRAPE_WORKERS caps *global* concurrency, not per-host.
SCRAPE_HOST_MIN_INTERVAL: timedelta = timedelta(seconds=2)
# Overall scrape budget — roughly 3 min in practice, and it must not eat the run's 20.
SCRAPE_DEADLINE: timedelta = timedelta(minutes=4)

# A mailbox with fewer newsletters than this is a thin day, not a failure: the run is skipped
# before `generate`. 2026-10-11 (Sunday): the 24h window held a single lifestyle digest (Substack's
# "Weekender"), 40 of its links scraped fine, and `generate` rightly refused to write a tech article
# from fashion-week coverage — the run ended failed instead of skipped.
MIN_NEWSLETTERS: int = 2

# Input-validation threshold: continue only if ≥50% of candidates scraped OK AND
# ≥5 sources OK; otherwise the run hard-fails.
MIN_SOURCES_OK: int = 5
MIN_SOURCES_FRACTION: float = 0.5

# Escape hatch: enough OK sources on their own justify publishing even when the fraction gate
# fails — e.g. a tracking-redirect domain (SendGrid, Beehiiv) blocking a chunk of candidates
# drags the ratio down without saying anything about the sources that *did* come through clean
# (2026-09-05 burn-in: 40/100 ok, 43 failed almost entirely from two tracking-redirect hosts —
# plenty of real material, gated out anyway).
MIN_SOURCES_OK_UNCONDITIONAL: int = 30

# --- Intake archive -----------------------------------------------------------------------
# Every OK source, cited or not, kept for the digests. A private bucket and not this repo, which is
# public: see minion/intake/ports.py. Created by infra/intake.tf.
INTAKE_BUCKET_NAME: str = "veilleur-app-intake"
INTAKE_OBJECT_TEMPLATE: str = "{date}.json"
INTAKE_EXCERPT_CHARS: int = 1500
INTAKE_TIMEOUT: timedelta = timedelta(seconds=30)
INTAKE_UNAVAILABLE_WARNING: str = "intake_archive_unavailable"

# --- Régie events -------------------------------------------------------------------------
# What a reader outside this repo is told about a pass: that it started, how it ended, and what
# each call to a model cost. Metadata only, never a prompt, an answer, a mail or an error message:
# see minion/events/. The shapes follow a contract kept elsewhere; its schemas are copied in
# tests/fixtures/regie/ and every event the tests emit is validated against them.
REGIE_MODULE: str = "veille"
REGIE_ZONE: str = "perso"
REGIE_JOB_EDITION: str = "edition"
REGIE_JOB_DIGEST: str = "digest"
# One object per event: `<prefix>/<yyyy-mm-dd>/<run_id>/<nnn>-<type>.json`, the day being the one
# the pass started on (Europe/Paris).
REGIE_EVENTS_PREFIX: str = f"events/{REGIE_MODULE}"
# Where the events go. A bucket (infra/events.tf sets it on both Jobs), a local directory with the
# same tree, both, or neither: then nothing is written.
REGIE_EVENTS_BUCKET_ENV_VAR: str = "REGIE_EVENTS_BUCKET"
REGIE_EVENTS_DIR_ENV_VAR: str = "REGIE_EVENTS_DIR"
# `schedule` in the cloud and `manual` on a laptop, unless this says otherwise (a replay by hand of
# the deployed Job, a slot caught up late).
REGIE_TRIGGER_ENV_VAR: str = "REGIE_TRIGGER"
# Set by Cloud Run on every execution of a Job: where the pass ran, and its identifier.
CLOUD_RUN_JOB_ENV_VAR: str = "CLOUD_RUN_JOB"
CLOUD_RUN_EXECUTION_ENV_VAR: str = "CLOUD_RUN_EXECUTION"
# The code that ran. Stamped into the image by scripts/deploy-minion.sh; unknown anywhere else.
VERSION_ENV_VAR: str = "MINION_VERSION"
# Short on purpose: an event is a few hundred bytes, and a bucket that does not answer must not eat
# the run's own budget. After this many failures in a row the calls are no longer reported; the
# final state of the run is still tried once.
REGIE_EVENTS_TIMEOUT: timedelta = timedelta(seconds=5)
REGIE_EVENTS_MAX_FAILURES: int = 3
# `failure.code` when a pass dies outside any step (an interrupt, a bug in the orchestrator), and
# when the digest, which has no steps, fails. A daily run names its step: `generate_failed`.
REGIE_CRASHED_CODE: str = "crashed"
REGIE_DIGEST_FAILED_CODE: str = "digest_failed"

# --- Generation / `/generate` ------------------------------------------------------------

# Secret holding the Claude Code OAuth token (`claude setup-token`). The generate subprocess
# authenticates via this; ANTHROPIC_API_KEY is stripped from its env.
ANTHROPIC_OAUTH_TOKEN_SECRET: str = "anthropic-oauth-token"

# Longest line of the file of past fiches the model searches: its `Grep` replaces longer ones (about
# 500 characters) by « [Omitted long matching line] ». How `claude` is started: `claude_cli.py`.
FICHES_LINE_CHARS: int = 300
CLAUDE_TIMEOUT: timedelta = timedelta(minutes=8)  # ~4 min typical, 8 is the ceiling
CLAUDE_BACKOFF_BASE: timedelta = timedelta(seconds=2)  # transport-retry backoff unit
# Retry budget is bounded by the 20-minute hard run timeout: a real `/generate` on a
# dense multi-source day takes ~6-7 min, so the generate loop must fit <=2 invocations to clear
# end-to-end (scrape + Imagen + GitHub) inside 20 min. Lowered from 2 after real runs.
CLAUDE_TRANSPORT_RETRIES: int = 1  # retries on a Claude transport error, distinct from validation

# Per-run caps. Token budgets use a char heuristic, not a
# real tokenizer — a guard, not an exact bound.
MAX_GENERATE_INPUT_TOKENS: int = 500_000
MAX_GENERATE_OUTPUT_TOKENS: int = 30_000
MAX_ARTICLE_WORDS: int = 10_000
MAX_LINKEDIN_CHARS: int = 3000
MAX_IMAGE_PROMPT_CHARS: int = 1000

# Astro article frontmatter. Source of truth is site/src/content/config.ts — the `articles`
# collection: title (str), date (coerced), themes (str[]), sources (int), image (str).
# `sources` is derived from the body, not asked of the model, so it is not required here.
REQUIRED_FRONTMATTER_FIELDS: tuple[str, ...] = ("title", "date", "themes")

# The theme vocabulary actually in use on the site, French and capitalized (`Software` is the one
# English label: the word French engineers actually use). `THEME_PRIORITY` breaks ties when
# capping an article at MAX_THEMES.
# Not frequency-ordered any more (2026-10-09): ordered by editorial priority, so a capped article
# keeps Data/Software/Leadership over IA — GenAI is an angle, never the lead theme.
THEME_PRIORITY: tuple[str, ...] = (
    "Data",
    "Software",
    "Leadership",
    "Tech",
    "Sécurité",
    "Géopolitique",
    "IA",
)
THEME_ALLOWLIST: frozenset[str] = frozenset(THEME_PRIORITY)
DEFAULT_THEME: str = "Tech"  # unknown theme normalizes here — not an error
MAX_THEMES: int = 3  # ArticleCard renders at most three pills

# The theme an article may not lead with: GenAI is an angle, never the subject (2026-10-09).
# Enforced by `validate_structure` as a *soft* error — it buys a retry with feedback, but never
# fails the run on its own (see SOFT_VALIDATION_CODES).
NON_DOMINANT_THEME: str = "IA"

# Validation codes that trigger the retry loop but are tolerated on the last attempt: an
# editorial preference is not worth losing the day's article over.
# `invalid_backlink` and `unknown_position` are tolerated differently: the offending links and
# declarations are removed first.
SOFT_VALIDATION_CODES: frozenset[str] = frozenset(
    {"ai_dominant_theme", "weekly_framing", "invalid_backlink", "unknown_position"}
)

# Le Veilleur is a daily, but many of its sources are weekly digests ("this week in…") and the
# model inherited their framing: 42 of the first 122 articles said "cette semaine" (2026-10-09).
# Matched case-insensitively on the body and the LinkedIn post; a soft error.
WEEKLY_FRAMING_RE: str = r"\bcette semaine\b|\bthis week\b"

# --- Assemble: theme mix ------------------------------------------------------------------
# A deterministic keyword classifier (generate/classify.py) tags each OK source with a
# `theme_hint`; `assemble_context` then caps IA-tagged sources at this fraction of the context so
# a GenAI-heavy inbox cannot hand /generate a GenAI-only reading list. Excess IA sources are the
# lowest-weight ones, dropped first.
MAX_AI_SOURCE_FRACTION: float = 0.3
# Floor on IA sources kept regardless of the fraction, so an all-GenAI day still has enough
# material to clear validate_input's own minimum.
MIN_AI_SOURCES_KEPT: int = 5
# Only the head of each source is classified — title plus lede carry the subject.
CLASSIFY_HEAD_CHARS: int = 2000
# GenAI vocabulary is everywhere — a leadership or security piece mentions "AI" in passing — so
# a source is hinted IA only when its IA score is at least this many times the best other
# theme's. Tuned 2026-10-09 against the 573 existing fiches: at 1.0, 126 sources their fiche
# labelled non-IA were hinted IA (and so exposed to the IA cap); at 3.0, 66. Erring this way is
# cheap — a missed GenAI source merely slips into the context.
IA_DOMINANCE_RATIO: float = 3.0

# Lowercase keywords per theme, matched on word boundaries (a trailing `*` matches a prefix).
# The highest score wins; ties fall back to THEME_PRIORITY order; no hit at all is `Tech`.
# Title hits count triple: a title is the strongest one-line statement of the subject.
THEME_KEYWORDS: dict[str, tuple[str, ...]] = {
    "IA": (
        "ai",
        "ia",
        "llm*",
        "gpt*",
        "chatgpt",
        "claude",
        "gemini",
        "openai",
        "anthropic",
        "genai",
        "generative",
        "générative",
        "agent",
        "agents",
        "agentic",
        "prompt*",
        "mcp",
        "rag",
        "copilot",
        "fine-tun*",
        "inference",
        "transformer*",
        "mistral",
        "intelligence artificielle",
        "machine learning",
        "deep learning",
    ),
    "Data": (
        "data",
        "données",
        "pipeline*",
        "warehouse",
        "lakehouse",
        "datalake",
        "dbt",
        "spark",
        "iceberg",
        "parquet",
        "duckdb",
        "snowflake",
        "databricks",
        "bigquery",
        "postgres*",
        "sql",
        "etl",
        "elt",
        "analytics",
        "kafka",
        "flink",
        "airflow",
        "olap",
        "datafusion",
        "data engineering",
        "data mesh",
        "dataset*",
    ),
    "Software": (
        "architecture",
        "refactor*",
        "testing",
        "tests",
        "tdd",
        "ddd",
        "backend",
        "frontend",
        "microservice*",
        "monolith*",
        "distributed",
        "api",
        "apis",
        "typescript",
        "rust",
        "java",
        "kotlin",
        "python",
        "golang",
        "compiler*",
        "database",
        "latency",
        "performance",
        "kubernetes",
        "observability",
        "backpressure",
        "queue*",
        "craft",
        "code review",
        "technical debt",
        "dette technique",
    ),
    "Leadership": (
        "leadership",
        "manager*",
        "management",
        "team",
        "teams",
        "équipe*",
        "hiring",
        "recrutement",
        "career",
        "carrière",
        "culture",
        "engineering manager",
        "cto",
        "vp",
        "staff engineer",
        "organisation",
        "organization",
        "feedback",
        "1:1",
        "burnout",
        "productivity",
        "productivité",
        "strategy",
        "stratégie",
    ),
    "Sécurité": (
        "security",
        "sécurité",
        "vulnerabilit*",
        "vulnérabilit*",
        "cve",
        "exploit*",
        "malware",
        "ransomware",
        "phishing",
        "breach",
        "attack*",
        "attaque*",
        "zero-day",
        "supply chain",
        "authentication",
        "oauth",
    ),
    "Géopolitique": (
        "sovereignty",
        "souveraineté",
        "regulation",
        "régulation",
        "ai act",
        "europe",
        "china",
        "chine",
        "tariff*",
        "export control*",
        "chips",
        "semiconductor*",
        "geopolitic*",
        "géopoliti*",
        "government",
        "gouvernement",
    ),
}

# Copyright post-validator. These thresholds were recalibrated against real 47-source days:
# the original, stricter values fired on non-infringing content — a product name ("Large
# Industry Model") counted as a quote, and a single 12-token run of generic French prose counted
# as "wholesale". The rules exist to bar *substantial* verbatim quoting and passage-level
# copying, not proper nouns or stock phrasing.
MAX_QUOTE_WORDS: int = 30  # max words in a single direct quote per source
MAX_QUOTES_PER_SOURCE: int = 1  # max distinct substantial quotes attributable to one source
# A quoted span counts toward MAX_QUOTES_PER_SOURCE only at/above this length — short spans are
# product names / labels / emphasis, not copyrightable excerpts.
MIN_COUNTED_QUOTE_WORDS: int = 6
WHOLESALE_NGRAM: int = 20  # ≥ this many consecutive shared tokens ⇒ wholesale reproduction

# Agentic validation-retry budget: re-invoke `/generate` with the errors fed back. Lowered
# 2 -> 1 so the generate loop (<=2 invocations, ~6-7 min each) plus scrape + Imagen + GitHub fits
# the 20-minute run timeout; the job timeout is the backstop.
MAX_GENERATE_RETRIES: int = 1

# How many of the most-recently-published articles' theme+title are fed to `/generate` as a
# rotation hint (2026-09-09: theme selection defaulted to IA on ~every run, so the prompt now
# gets recent history to steer away from repeating the same theme/angle). Best-effort: a history
# read failure degrades to an empty list rather than failing the run.
RECENT_HISTORY_DAYS: int = 7

# --- Publish: Imagen + GitHub ------------------------------------------------------------

# Image generation via the Gemini API (an API key, not GCP IAM) — so the pipeline also runs
# locally without GCP credentials. There is no Imagen model behind a Developer API key (only
# behind Vertex IAM or a Gemini Enterprise-tied key); the reachable model family is the Gemini
# multimodal "image" models, called through generate_content, not generate_images/predict.
# gemini-2.5-flash-image returns PNG bytes natively in this mode — the newer 3.1 family defaults
# to JPEG and Developer API keys cannot override that (output_mime_type is Enterprise-only).
GEMINI_API_KEY_SECRET: str = "gemini-api-key"
IMAGE_MODEL: str = "gemini-2.5-flash-image"
IMAGEN_ASPECT_RATIO: str = "16:9"  # every hero image is 16:9
# One agentic prompt-rewrite retry on a moderation rejection before giving up on the image.
IMAGEN_RETRIES: int = 1
# The style of every illustration, appended to the scene the article asks for. It goes with
# `publish/owl.png`, the reference picture sent along so that the owl is the same one every day.
# No moon: the page already shows the real one of that night.
# The model copies whatever the reference picture holds: the owl must stay empty-handed there.
# "Print", "paper" or "poster" would bring back a beige frame around the scene.
IMAGEN_BRAND_TEMPLATE: str = (
    "Wide 16:9 flat vector-like illustration, full bleed: the night scene itself reaches all four "
    "edges and corners. Large simple shapes with crisp edges and flat colours. Palette: midnight "
    "navy #10183a covering at least half of the picture, dusk blue #2c3a78 for the forms, pale "
    "cold moonlight #e9ecfa for the few highlights, warm amber #ffb224 only for what gives light. "
    "It is always night: dark background from top to bottom, one warm light source. No beige, no "
    "cream, no paper, no frame, no margin, no border, no vignette, no 3D render, no glossy "
    "surfaces. The protagonist is the owl of the reference image, a night watchman: keep exactly "
    "its design, its proportions, its round amber eyes, ear tufts and single tiny antenna, but "
    "change its pose: its body and its wings do what the scene says. It has one small old brass "
    "lantern, and holds nothing that the scene does not mention. The owl fills about a third of "
    "the picture's height, and the scene fills the frame. "
    "One clear action, few objects, readable at thumbnail size. No moon in the sky. "
    "No text, no letters, no numbers, no logos."
)

# GitHub Contents API target — this very repo. The Minion runs in Cloud Run with no checkout,
# so it publishes through the API; the commit lands on `site/**` and trips the Pages workflow.
GITHUB_PAT_SECRET: str = "github-pat"
GITHUB_REPO_OWNER: str = "allienna"
GITHUB_REPO_NAME: str = "le-veilleur"
GITHUB_BRANCH: str = "main"
# Keyed by date alone: one article per day, and a replay overwrites rather than duplicating.
POST_MD_PATH_TEMPLATE: str = "site/src/content/articles/{date}.md"
POST_IMAGE_PATH_TEMPLATE: str = "site/public/images/{date}.png"
FICHE_MD_PATH_TEMPLATE: str = "site/src/content/fiches/{date}-{slug}.md"
# The LinkedIn post is the real daily deliverable. Outside site/, so it is versioned and
# readable from a phone without being published.
LINKEDIN_PATH_TEMPLATE: str = "linkedin/{date}.md"
GITHUB_TIMEOUT: timedelta = timedelta(seconds=30)  # per-request HTTP timeout
GITHUB_RETRIES: int = 3  # retries after the first attempt on a commit failure
GITHUB_BACKOFF_BASE: timedelta = timedelta(seconds=1)  # exponential backoff unit

# Slug derivation from a source title (fiches only — articles are keyed by date).
# Length-capped, URL-safe.
SLUG_MAX_LEN: int = 80

# Run-level warning latched when Imagen could not be satisfied. No placeholder asset is
# committed: the frontmatter simply omits `image` and the site's layouts fall back to
# public/images/placeholder-veilleur.svg on their own.
IMAGEN_FALLBACK_WARNING: str = "imagen_unavailable"

# --- Fiches: per-source analysis ---------------------------------------------------------
# Non-blocking by design: a failed fiche is skipped, never a run failure. Placed last in
# STEP_ORDER, after the commit, so it can never prevent the article itself from shipping.

# Shorter than CLAUDE_TIMEOUT: one source's markdown, not the whole assembled context.
FICHE_TIMEOUT: timedelta = timedelta(minutes=4)
FICHE_TRANSPORT_RETRIES: int = 1
FICHE_BACKOFF_BASE: timedelta = timedelta(seconds=2)
# IO-bound `claude` subprocess calls, run concurrently so N cited sources don't cost N times the
# per-call wall-clock time end to end.
FICHE_MAX_CONCURRENCY: int = 3
# The analysis is asked for in 800-1200 words, 1500 at most, the whole fiche in about 300 more. The
# cap leaves some room and still catches the translation of a long source, which is what fiches
# were until 2026-12-25.
MAX_FICHE_WORDS: int = 2200
# Validation failures are fed back once: a rejected fiche is also lost to the memory.
FICHE_VALIDATION_RETRIES: int = 1

# --- Notify: post-run email ---------------------------------------------------------------
# Not a pipeline step (STEP_ORDER halts on the first failure/terminal status, which is exactly
# the case this must still report on). A post-run hook in `cli.py` instead, sent every run
# regardless of outcome.

# The public site — site/astro.config.mjs `site` + `base` — and the article route,
# site/src/pages/articles/[date].astro (slug = the date-keyed filename).
SITE_BASE_URL: str = "https://allienne.fr/le-veilleur"
ARTICLE_URL_TEMPLATE: str = f"{SITE_BASE_URL}/articles/{{date}}/"
# site/src/pages/fiches/[slug].astro; the slug starts with the date.
FICHE_URL_TEMPLATE: str = f"{SITE_BASE_URL}/fiches/{{slug}}/"

# Fixed, not a secret: this is a solo personal project, and the address isn't sensitive.
NOTIFY_TO_ADDRESS: str = "aurelien.allienne@gmail.com"
# The letter's only reader until it opens to subscribers, who must never be listed in this repo.
LETTER_TO_ADDRESS: str = NOTIFY_TO_ADDRESS
# The account behind the Gmail refresh token (infra/RUNBOOK.md §3a).
MAIL_FROM_NAME: str = "Le Veilleur"
MAIL_FROM_ADDRESS: str = "veilleur.allienne@gmail.com"

# Gemini Notebook's free-plan cap on sources per notebook: the email's copyable link block stops
# there, so one paste fits an empty notebook.
# https://support.google.com/gemininotebook/answer/16215270
NOTEBOOK_MAX_SOURCES: int = 50

# Where the Job runs (infra/job.tf) — used only to build a Cloud Logging console URL, no API call.
CLOUD_RUN_REGION: str = "europe-west1"
CLOUD_RUN_JOB_NAME: str = "minion"
CLOUD_RUN_DIGEST_JOB_NAME: str = "minion-digest"

# --- Knowledge: what was already published --------------------------------------------------
# The index the site derives from its own content (site/src/pages/knowledge.json.ts).
KNOWLEDGE_INDEX_URL: str = f"{SITE_BASE_URL}/knowledge.json"
KNOWLEDGE_TIMEOUT: timedelta = timedelta(seconds=30)
# From this many words, an identical title is the same post even at a different final URL.
COVERED_TITLE_MIN_WORDS: int = 4
# The past articles /generate may point back to, and how many links to this site one article or
# fiche may carry.
MEMORY_WINDOW: timedelta = timedelta(days=90)
MEMORY_LEAD_CHARS: int = 400
MAX_BACKLINKS: int = 3
# How long a lived scene of the notebook (voice/positions.md) rests before it may be told again.
ANECDOTE_REST: timedelta = timedelta(days=60)

# --- Weekly digest ------------------------------------------------------------------------
DIGEST_MD_PATH_TEMPLATE: str = "site/src/content/digests/{week}.md"
DIGEST_URL_TEMPLATE: str = f"{SITE_BASE_URL}/digests/{{week}}/"
# Longer than CLAUDE_TIMEOUT: a week of material. Two attempts plus the podcast must fit the
# digest Job's own timeout (infra/digest.tf).
DIGEST_TIMEOUT: timedelta = timedelta(minutes=12)
# Fewer articles than this is not a week worth stepping back from.
DIGEST_MIN_ARTICLES: int = 3
DIGEST_MAX_UNCOVERED: int = 80
# Every daily article may be linked, some of them twice.
DIGEST_MAX_BACKLINKS: int = 14

# --- Podcast: two-voice script (Claude) + Google Cloud Text-to-Speech --------------------
# Best-effort, last in STEP_ORDER (see the fiches comment above) — never blocks the article.
#
# Originally attempted via NotebookLM Enterprise; abandoned after a live 400 traced to
# "User must be assigned a license ... SUBSCRIPTION_TIER" — that product requires a Cloud
# Identity/Google Workspace organization (docs.cloud.google.com/gemini/enterprise/
# notebooklm-enterprise/docs/set-up-notebooklm: "you must have your organization's identity
# provider (IdP) configured"), which a personal GCP project doesn't have. This path instead
# writes a two-speaker dialogue script with the same `claude` CLI /generate already uses, then
# synthesizes it with Cloud Text-to-Speech (GA, no org/license requirement, plain IAM).
# Auth for TTS + the GCS upload is by impersonating a dedicated SA (infra/podcast.tf), not a
# stored secret; see minion/src/minion/podcast/_auth.py.

# Ordinary, reversible ops toggle (infra/job.tf) read directly as an env var — not a secret, and
# not gated behind the ANTHROPIC_API_KEY-style break-glass ritual (RUNBOOK.md §3c is a different
# kind of exception; this is a plain feature flag).
PODCAST_ENABLED_ENV_VAR: str = "PODCAST_ENABLED"

# BCP-47, matching the Cloud TTS voice locale below (fr-FR-*) — not the short "fr" the site's RSS
# feed uses in its own <language> tag, a separate, unrelated language-code convention.
PODCAST_LANGUAGE_CODE: str = "fr-FR"

# Deterministic given the project id + Terraform account_id (infra/podcast.tf) — no secret
# material, so no Secret Manager round-trip needed.
PODCAST_SA_EMAIL: str = "podcast-sa@veilleur-app.iam.gserviceaccount.com"
PODCAST_BUCKET_NAME: str = "veilleur-app-podcast-audio"
PODCAST_AUDIO_OBJECT_TEMPLATE: str = "{date}.mp3"
PODCAST_MD_PATH_TEMPLATE: str = "site/src/content/podcasts/{date}.md"

# Two Chirp 3 HD French voices (confirmed real, current voice names against
# docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) — one per speaker, alternated
# by the script's `speaker` field. Chirp 3 HD chosen over Neural2 for quality; both tiers carry
# a 1M-character/month free allowance (no expiration) that this feature's expected volume
# (~20k characters/day, ~600k/month) comfortably fits under.
PODCAST_VOICE_A: str = "fr-FR-Chirp3-HD-Kore"  # female
PODCAST_VOICE_B: str = "fr-FR-Chirp3-HD-Puck"  # male

# ~20 min is a quality target for the script prompt, not a guaranteed output length — the model
# is asked to aim for it, not held to it programmatically.
PODCAST_TARGET_DURATION: timedelta = timedelta(minutes=20)
# Average spoken-word rate used only to turn PODCAST_TARGET_DURATION into a word-count instruction
# for the script prompt.
PODCAST_WORDS_PER_MINUTE: int = 150

PODCAST_SCRIPT_TIMEOUT: timedelta = timedelta(minutes=9)  # one `claude -p` call
# Extra `claude -p` attempts when the script comes back unparseable (e.g. invalid JSON:
# 2026-11-20, 11-27 and 12-17 lost their episode to a single bad reply). Timeouts and non-zero
# exits are not retried: a timeout already spent PODCAST_SCRIPT_TIMEOUT, and a second one would
# push a ~10-minute run toward the Job's 30-minute hard cap (infra/job.tf).
PODCAST_SCRIPT_PARSE_RETRIES: int = 1
PODCAST_TTS_TIMEOUT: timedelta = timedelta(seconds=30)  # per line, Cloud TTS is synchronous

# Unlike `/generate` (config.MAX_GENERATE_INPUT_TOKENS, ~500k tokens, because the article must
# cite and quote specific sources under the copyright rules), the podcast script only needs to
# *synthesize across* sources, not reproduce any one of them faithfully. A first real run timed
# out at PODCAST_SCRIPT_TIMEOUT feeding every OK source's full extracted markdown, unbounded —
# capping each source to its first N characters keeps any one source small.
PODCAST_SOURCE_EXCERPT_CHARS: int = 1500

# The excerpt cap above bounds per-source size but not source *count* — runtime tracks the number
# of sources the model has to read and pick across, not total bytes. 39/48 OK sources finished
# comfortably; 58/78 both timed out at PODCAST_SCRIPT_TIMEOUT even with excerpts capped. Capping
# the count is what actually bounds the call regardless of how big a scrape day is.
PODCAST_MAX_SOURCES: int = 45

# Run-level warning latched when the podcast step could not produce/publish an episode.
PODCAST_UNAVAILABLE_WARNING: str = "podcast_unavailable"
