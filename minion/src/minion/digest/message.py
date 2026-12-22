"""The digest's notification email: short, and sent on failure too."""

from __future__ import annotations

import html

from minion import config
from minion.digest.pipeline import DigestResult
from minion.digest.week import Week


def build_digest_message(
    week: Week, result: DigestResult | None, error: str | None = None
) -> tuple[str, str]:
    """Return `(subject, html_body)`."""
    label = week.key.upper()
    if result is None:
        return (
            f"Le Veilleur — hebdo {label} — KO",
            f"<p>Le condensé {label} n'a pas été publié.</p><pre>{html.escape(error or '')}</pre>",
        )
    if result.article is None:
        return (
            f"Le Veilleur — hebdo {label} — SKIPPED",
            f"<p>Pas assez d'articles dans la semaine {label} pour un condensé.</p>",
        )
    url = config.DIGEST_URL_TEMPLATE.format(week=week.key)
    parts = [
        f'<p><a href="{url}">{html.escape(result.article.frontmatter.title)}</a></p>',
        "<p>Post LinkedIn :</p>"
        f'<pre style="white-space:pre-wrap">{html.escape(result.article.linkedin)}</pre>',
    ]
    if result.episode is not None:
        parts.append(f'<p><a href="{html.escape(result.episode.audio_url)}">Écouter</a></p>')
    if result.warnings:
        parts.append(f"<p>Avertissements : {html.escape(', '.join(result.warnings))}</p>")
    status = "OK (avertissement)" if result.warnings else "OK"
    return f"Le Veilleur — hebdo {label} — {status}", "\n".join(parts)
