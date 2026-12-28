"""Production `DigestRunner`: the vendored `/digest` command over the `claude` CLI."""

from __future__ import annotations

from minion import config
from minion.claude_cli import workspace
from minion.digest.models import DigestContext
from minion.generate.models import GenerateInvocation
from minion.generate.runner import run_command


class ClaudeDigestRunner:
    """`DigestRunner` sharing `/generate`'s subprocess boundary (same OAuth-only env)."""

    def invoke(self, context: DigestContext, feedback: list[str]) -> GenerateInvocation:
        payload = {**context.model_dump(), "feedback": list(feedback)}
        with workspace() as directory:
            return run_command("/digest", payload, config.DIGEST_TIMEOUT, cwd=directory)
