# Le Veilleur Minion — production image.
#
# Multi-stage: a uv builder produces a self-contained venv at /opt/venv (project installed
# NON-editable, so the runtime stage needs no source copy), and the runtime stage adds Node 20 +
# @anthropic-ai/claude-code + git on top of python:3.12-slim, plus the vendored `/generate`
# command (.claude/commands/generate.md — the versioned spec the runtime executes).
#
# Build context is this directory. MUST be built for linux/amd64 (Cloud Run Jobs run amd64):
#   docker buildx build --platform linux/amd64 -t le-veilleur-minion:dev minion/
# Smoke the result with: ./scripts/image-smoke.sh le-veilleur-minion:dev

# ─── Stage 1: build the Python venv with uv ──────────────────────────────────────────────
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.12.0 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

# Deps first (cached unless pyproject/lock change), then the project non-editable.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable

# ─── Stage 2: runtime (Python + Node 20 + claude-code + git) ──────────────────────────────
FROM python:3.12-slim

# Pinned: the limits on the model (src/minion/claude_cli.py) are flags of this CLI. Bump it with
# scripts/image-smoke.sh, which replays forbidden tool calls against it.
ARG CLAUDE_CODE_VERSION=2.1.358

# System deps + Node 20 (NodeSource) + the Claude Code CLI the agentic steps need.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git curl ca-certificates gnupg \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
       | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_20.x nodistro main" \
       > /etc/apt/sources.list.d/nodesource.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends nodejs \
    && npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION} \
    && apt-get purge -y gnupg \
    && apt-get autoremove -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Quiet gRPC native logs (also set in the package __init__, belt-and-suspenders for the container).
ENV GRPC_VERBOSITY=ERROR \
    GLOG_minloglevel=2

# Run as non-root: the model reads pages written by strangers, and root would widen any escape.
# A dedicated unprivileged user with a writable HOME (for claude's config/state) is required.
RUN useradd --create-home --uid 1000 minion
USER minion
WORKDIR /home/minion

# claude writes its session state under ~/.claude (e.g. session-env, without which its Bash tool
# fails on every call). Create the directory as `minion` *before* the COPY below: a COPY into a
# missing parent creates that parent as root under the classic builder (`gcloud builds submit
# --tag`) even with --chown, while BuildKit chowns it — so an image built the other way silently
# broke /generate (2026-10-10: EACCES on mkdir ~/.claude/session-env, run failed unparseable).
RUN mkdir -p /home/minion/.claude

# Install the command specs where `claude_cli.load_command` looks for them.
# It is vendored at minion/.claude/commands/generate.md — the runtime literally executes this
# versioned spec, so it ships with the image rather than being fetched at run time.
COPY --chown=minion:minion .claude/commands/ /home/minion/.claude/commands/

# The code this image was built from: the `version` of the run events (src/minion/events/). Empty
# unless the build names it (scripts/deploy-minion.sh does). Last on purpose: it changes at every
# deploy and must not invalidate the layers above.
ARG MINION_VERSION=""
ENV MINION_VERSION=${MINION_VERSION}

ENTRYPOINT ["python", "-m", "minion"]
CMD ["run"]
