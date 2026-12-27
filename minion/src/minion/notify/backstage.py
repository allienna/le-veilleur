"""The author's own mail, whatever the run it reports on: what happened, what to do, his tools."""

from __future__ import annotations

import html
from collections.abc import Sequence
from dataclasses import dataclass
from urllib.parse import quote

from minion import config, secrets
from minion.notify.layout import (
    DAWN,
    INK,
    INK_SOFT,
    LEAD,
    LINK,
    MONO,
    NIGHT,
    ON_NIGHT,
    RULE,
    SANS,
    TEXT,
    button,
    document,
    header,
    owl_mark,
    row,
)
from minion.notify.ports import Email
from minion.podcast.models import PodcastArtifact
from minion.steps.fiches import FICHE_PARTIAL_FAILURE_WARNING


@dataclass(frozen=True)
class Reserve:
    """What a run that published still missed: `short` for the subject, `text` for the mail."""

    short: str
    text: str


_RESERVES: dict[str, Reserve] = {
    config.IMAGEN_FALLBACK_WARNING: Reserve("sans image", "L'illustration n'a pas pu être faite."),
    config.PODCAST_UNAVAILABLE_WARNING: Reserve("sans audio", "L'épisode n'a pas pu être fait."),
    FICHE_PARTIAL_FAILURE_WARNING: Reserve(
        "fiches incomplètes", "Au moins une fiche du carnet n'a pas pu être écrite."
    ),
    config.INTAKE_UNAVAILABLE_WARNING: Reserve(
        "archive indisponible", "L'archive privée des sources n'a pas répondu."
    ),
}
LETTER_NOT_SENT = Reserve("lettre non envoyée", "La lettre aux lecteurs n'est pas partie.")


def reserves(warnings: Sequence[str], *, letter_failed: bool) -> list[Reserve]:
    """The warnings in words; an unknown one shows its code rather than disappear."""
    known = [
        _RESERVES.get(w, Reserve("avec un avertissement", f"Avertissement : {w}")) for w in warnings
    ]
    return [*([LETTER_NOT_SENT] if letter_failed else []), *known]


def subject_online(when: str, what: str, notes: Sequence[Reserve]) -> str:
    """« Coulisses du 26 décembre : édition en ligne, sans image »."""
    return f"Coulisses {when} : " + ", ".join([f"{what} en ligne", *(n.short for n in notes)])


def logs_url(job: str, run_id: str) -> str:
    query = (
        'resource.type="cloud_run_job" '
        f'resource.labels.job_name="{job}" '
        f'resource.labels.location="{config.CLOUD_RUN_REGION}" '
        f'jsonPayload.runId="{run_id}"'
    )
    return (
        f"https://console.cloud.google.com/logs/query;query={quote(query)}"
        f"?project={secrets.PROJECT_ID}"
    )


def linkedin_section(text: str, article_url: str | None) -> str:
    """The post to copy; the share button only once there is a page to share."""
    box = (
        f'<div style="font-family:{SANS};font-size:15px;line-height:1.55;color:{INK};'
        f'background:{DAWN};border-radius:6px;padding:14px 16px;white-space:pre-wrap;">'
        f"{html.escape(text.strip())}</div>"
    )
    share = ""
    if article_url is not None:
        url = f"https://www.linkedin.com/sharing/share-offsite/?url={quote(article_url, safe='')}"
        share_button = button(url, "Partager sur LinkedIn", primary=False)
        share = f'<div style="margin-top:12px;">{share_button}</div>'
    title = (
        f'<div style="font-family:{SANS};font-size:15px;font-weight:600;color:{INK};'
        'margin-bottom:8px;">Post LinkedIn</div>'
    )
    return row(title + box + share, "18px 32px 0")


def _labelled(label: str, text: str, colours: str) -> str:
    return (
        f'<p style="{TEXT}margin-bottom:6px;font-size:14px;color:{INK_SOFT};">{label}</p>'
        f'<div style="{MONO}{colours}border-radius:6px;padding:12px 14px;margin-bottom:18px;">'
        f"{html.escape(text)}</div>"
    )


def _notes_html(notes: Sequence[Reserve]) -> str:
    if not notes:
        return ""
    lines = "<br>".join(html.escape(n.text) for n in notes)
    return row(
        f'<div style="font-family:{SANS};font-size:15px;line-height:1.5;color:#7a3b00;'
        f'background:#fff3dc;border-radius:6px;padding:12px 14px;">{lines}</div>',
        "16px 32px 0",
    )


@dataclass(frozen=True)
class Backstage:
    """One report. `text` is plain text; `error` and `command` only exist when there is to act."""

    subject: str
    moons: str
    label: str
    title: str
    text: str
    logs: str
    notes: Sequence[Reserve] = ()
    error: str = ""
    command: str = ""
    link: tuple[str, str] | None = None
    episode: PodcastArtifact | None = None
    sections: str = ""
    metrics: str = ""

    def email(self) -> Email:
        inner = f'<p style="{LEAD}">{html.escape(self.text)}</p>'
        if self.error:
            inner += _labelled("Le message d'erreur", self.error, f"background:{DAWN};color:{INK};")
        if self.command:
            inner += _labelled(
                "Pour relancer", self.command, f"background:{NIGHT};color:{ON_NIGHT};"
            )
        if self.link is not None:
            inner += button(*self.link)
        if self.episode is not None and self.episode.available:
            inner += button(self.episode.audio_url, "Écouter l'épisode", primary=False)
        metrics = f"{html.escape(self.metrics)} · " if self.metrics else ""
        logs = row(
            f'<div style="font-family:{SANS};font-size:13px;color:{INK_SOFT};'
            f'border-top:1px solid {RULE};padding-top:14px;">{metrics}'
            f'<a href="{html.escape(self.logs)}" style="color:{LINK};">Voir les journaux</a></div>',
            "22px 32px 26px",
        )
        rows = (
            header(self.moons, self.label, self.title, brand="Le Veilleur, coulisses")
            + _notes_html(self.notes)
            + row(inner, "24px 32px 4px")
            + self.sections
            + logs
        )
        preheader = " ".join(n.text for n in self.notes) or self.text
        return Email(subject=self.subject, body=document(preheader, rows), images=(owl_mark(),))
