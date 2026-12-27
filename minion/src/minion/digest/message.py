"""The author's mail about a digest run, sent whatever its outcome."""

from __future__ import annotations

from minion import config
from minion.digest.pipeline import DigestResult
from minion.digest.week import Week
from minion.notify.backstage import (
    Backstage,
    linkedin_section,
    logs_url,
    reserves,
    subject_online,
)
from minion.notify.moon import moon
from minion.notify.ports import Email


def build_digest_message(
    week: Week,
    result: DigestResult | None,
    error: str | None = None,
    *,
    run_id: str = "",
    letter_failed: bool = False,
) -> Email:
    """`result` is None when the run failed, with `error` saying why."""
    moons, label = "".join(moon(d) for d in week.days), week.label.capitalize()
    logs = logs_url(config.CLOUD_RUN_DIGEST_JOB_NAME, run_id)
    if result is None:
        return Backstage(
            subject="Échec : pas de condensé cette semaine",
            moons=moons,
            label=label,
            title="Pas de condensé cette semaine",
            text="Le condensé n'a pas été publié et aucune lettre n'est partie.",
            logs=logs,
            error=error or "Erreur inconnue",
            command=f"just digest-cloud {week.key.upper()}",
        ).email()
    if result.article is None:
        return Backstage(
            subject="Semaine courte, pas de condensé",
            moons=moons,
            label=label,
            title="Semaine courte",
            text=f"Moins de {config.DIGEST_MIN_ARTICLES} éditions cette semaine : pas de quoi en "
            "tirer un condensé. Aucune lettre n'est partie. Il n'y a rien à faire.",
            logs=logs,
        ).email()
    url = config.DIGEST_URL_TEMPLATE.format(week=week.key)
    notes = reserves(result.warnings, letter_failed=letter_failed)
    return Backstage(
        subject=subject_online(f"de la {week.label}", "condensé", notes),
        moons=moons,
        label=label,
        title="Le condensé est en ligne",
        text=f"« {result.article.frontmatter.title} »",
        logs=logs,
        notes=notes,
        link=(url, "Voir le condensé"),
        episode=result.episode,
        sections=linkedin_section(result.article.linkedin, url),
    ).email()
