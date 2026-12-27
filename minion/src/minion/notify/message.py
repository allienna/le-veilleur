"""The author's mail about a daily run, sent whatever its outcome.

Pure formatting: turns a finished `Run` (plus its final data bag) into an email, no I/O. What the
readers get is `notify/letter.py`; what only concerns the run or its author belongs here.
"""

from __future__ import annotations

import datetime as dt
import html
from collections.abc import Mapping
from typing import cast

from minion.config import ARTICLE_URL_TEMPLATE, CLOUD_RUN_JOB_NAME, NOTEBOOK_MAX_SOURCES
from minion.dates import day_label, weekday_name
from minion.fiches.extract import extract_cited_sources
from minion.generate.models import AssembledContext, ContextSource, GeneratedArticle
from minion.ingest.dedupe import title_key
from minion.ingest.models import SourceOutcome, SourceSet
from minion.models import Run, RunStatus, StepName
from minion.notify.backstage import (
    Backstage,
    linkedin_section,
    logs_url,
    reserves,
    subject_online,
)
from minion.notify.layout import DAWN, INK, INK_SOFT, RULE, SANS
from minion.notify.links import target_host, target_url
from minion.notify.moon import moon
from minion.notify.ports import Email
from minion.podcast.models import PodcastArtifact

# Why an ingested source never reached /generate, by scrape outcome. An OK source missing from
# the context was cut by `assemble`: a duplicate title, the IA cap or the token budget. Failed
# scrapes are left out of the email on purpose: the list is for picking links worth reading, and
# a link that didn't even download has no title to judge it by.
_EXCLUDED_REASONS: dict[SourceOutcome, str] = {
    SourceOutcome.ok: "doublon ou plafond IA",
    SourceOutcome.paywalled: "payante",
}


def is_published(run: Run) -> bool:
    """Whether the `github` step actually committed the article this run."""
    return any(s.name is StepName.github and s.status is RunStatus.success for s in run.steps)


def _duration(run: Run) -> str | None:
    if run.started_at is None or run.ended_at is None:
        return None
    total_seconds = int((run.ended_at - run.started_at).total_seconds())
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}m{seconds:02d}s"


def _source_item_html(url: str, title: str, note: str) -> str:
    """One linked source: its title (else the target host), then host and note in grey."""
    host = target_host(url)
    meta = " · ".join(part for part in (host if title else "", note) if part)
    meta_html = f'<span style="color:{INK_SOFT};"> — {html.escape(meta)}</span>' if meta else ""
    return (
        f'<li style="margin-bottom:4px;"><a href="{html.escape(url)}" '
        f'style="color:{INK};text-decoration:none;">{html.escape(title or host)}</a>'
        f"{meta_html}</li>"
    )


def _source_group_html(heading: str, items: list[str]) -> str:
    if not items:
        return ""
    return f"""
        <div style="font-size:13px;font-weight:700;color:{INK};margin:14px 0 6px;">
          {html.escape(heading)} ({len(items)})
        </div>
        <ul style="margin:0;padding-left:18px;font-size:13px;line-height:1.45;color:{INK};">
          {"".join(items)}
        </ul>"""


def _copy_block_html(urls: list[str]) -> str:
    """Readable links, one real destination per line, to paste into a Gemini notebook.

    An email can't run JavaScript, so a true copy-to-clipboard button is impossible here: this
    is a plain monospace block, easy to select whole. Tracking wrappers are unwrapped so the
    notebook fetches the article, not a redirector. Capped at `NOTEBOOK_MAX_SOURCES`, so `urls`
    must come most important first.
    """
    unique = list(dict.fromkeys(target_url(u) for u in urls))
    if not unique:
        return ""
    targets = unique[:NOTEBOOK_MAX_SOURCES]
    count = f"{len(targets)} liens"
    if len(unique) > len(targets):
        count += f" sur {len(unique)}, les sources citées d'abord"
    lines = "<br>".join(html.escape(t) for t in targets)
    return f"""
        <div style="font-size:13px;font-weight:700;color:{INK};margin:18px 0 6px;">
          Pour un notebook Gemini ({count})
        </div>
        <div style="font-size:12px;color:{INK_SOFT};margin-bottom:6px;">
          Sélectionner tout le bloc, copier, puis coller comme sources « sites Web » du notebook.
        </div>
        <div style="background:{DAWN};border:1px solid {RULE};border-radius:8px;
                    padding:12px;font-family:'SFMono-Regular',Menlo,Consolas,monospace;
                    font-size:11px;line-height:1.5;color:{INK};word-break:break-all;">{lines}</div>"""


def _podcast_cited(
    data: Mapping[str, object], source_set: SourceSet, read: list[ContextSource]
) -> list[tuple[str, str]]:
    """`(url, title)` of each source the podcast script said it discussed.

    `assemble` and `podcast` dedupe the same syndicated article from differently ordered lists,
    so each may have kept another of its tracking URLs: prefer the one in `read`, so the article
    is recognised as the same source everywhere in the email.
    """
    episode = data.get("podcast")
    if not isinstance(episode, PodcastArtifact) or not episode.available:
        return []
    titles = {s.url: s.title or "" for s in source_set.sources}
    read_urls = {title_key(s.title): s.url for s in read if title_key(s.title)}
    cited: dict[str, str] = {}
    for url in episode.cited_urls:
        title = titles.get(url, "")
        cited.setdefault(read_urls.get(title_key(title), url), title)
    return list(cited.items())


def _sources_section_html(data: Mapping[str, object], article: GeneratedArticle | None) -> str:
    """The run's readable sources: cited by the article, cited by the podcast, read but not
    cited, and dropped before /generate — then every readable link in one block to copy."""
    source_set = data.get("sources")
    context = data.get("context")
    if not isinstance(source_set, SourceSet):
        return ""
    read = context.sources if isinstance(context, AssembledContext) else []
    cited = extract_cited_sources(article.body, read) if article is not None else []
    cited_urls = {s.url for s in cited}
    read_urls = {s.url for s in read}
    covered = cast("dict[str, str]", data.get("covered") or {})
    podcast_cited = _podcast_cited(data, source_set, read)

    excluded = sorted(
        (
            s
            for s in source_set.sources
            if s.url not in read_urls and s.outcome in _EXCLUDED_REASONS
        ),
        key=lambda s: list(_EXCLUDED_REASONS).index(s.outcome),
    )
    groups = [
        _source_group_html(
            "Citées dans l'article",
            [_source_item_html(s.url, s.title, s.theme_hint) for s in cited],
        ),
        _source_group_html(
            "Citées dans le podcast",
            [
                _source_item_html(url, title, "aussi dans l'article" if url in cited_urls else "")
                for url, title in podcast_cited
            ],
        ),
        _source_group_html(
            "Lues par Claude, non citées",
            [
                _source_item_html(s.url, s.title, s.theme_hint)
                for s in read
                if s.url not in cited_urls
            ],
        ),
        _source_group_html(
            "Écartées avant Claude",
            [
                _source_item_html(
                    s.url,
                    s.title or "",
                    f"déjà traitée le {covered[s.url]}"
                    if s.url in covered
                    else _EXCLUDED_REASONS[s.outcome],
                )
                for s in excluded
            ],
        ),
    ]
    # Excluded sources stay out: paywalled ones won't load in a notebook, and the rest are
    # duplicates or IA overflow the day's selection already set aside.
    copy_urls = [
        *(s.url for s in cited),
        *(url for url, _ in podcast_cited),
        *(s.url for s in read),
    ]
    return f"""
      <tr><td class="px" style="padding:18px 32px 0;background:#ffffff;font-family:{SANS};">
        <div style="font-size:15px;font-weight:600;color:{INK};">
          Sources du jour
        </div>
        {"".join(groups)}
        {_copy_block_html(copy_urls)}
      </td></tr>"""


def _metrics(run: Run, data: Mapping[str, object]) -> str:
    parts: list[str] = []
    if run.cost_usd is not None or run.tokens is not None:
        cost = f"{run.cost_usd:.2f} $" if run.cost_usd is not None else "?"
        tokens = f"{run.tokens} tokens" if run.tokens is not None else "? tokens"
        parts.append(f"Coût : {cost} ({tokens})")
    duration = _duration(run)
    if duration is not None:
        parts.append(f"Durée : {duration}")
    sources = data.get("sources")
    if isinstance(sources, SourceSet):
        parts.append(
            f"Sources : {sources.ok_count} OK / {sources.total} "
            f"({sources.paywalled_count} payantes, {sources.failed_count} échouées)"
        )
    return " · ".join(parts)


# What was under way when the run stopped, for the first line of a failure mail.
_FAILED_AT: dict[StepName, str] = {
    StepName.gmail: "La lecture des newsletters a échoué.",
    StepName.scrape: "La lecture des sources a échoué.",
    StepName.validate_input: "Trop peu de sources ont pu être lues.",
    StepName.generate: "L'écriture de l'article a échoué.",
    StepName.validate_output: "L'article écrit n'a pas passé les contrôles.",
}


def build_message(run: Run, data: Mapping[str, object], *, letter_failed: bool = False) -> Email:
    """The mail for `run`. `letter_failed` says the readers' letter was due but did not leave."""
    article = data.get("article")
    if not isinstance(article, GeneratedArticle):
        article = None
    episode = data.get("podcast")
    day = dt.date.fromisoformat(run.date)
    moons, label = moon(run.date), f"{weekday_name(day)} {day_label(day)}".capitalize()
    logs, metrics = logs_url(CLOUD_RUN_JOB_NAME, run.run_id), _metrics(run, data)
    sources = _sources_section_html(data, article)

    if is_published(run):
        url = ARTICLE_URL_TEMPLATE.format(date=run.date)
        failed = run.status is RunStatus.failure
        warnings = [run.error] if run.error and not failed else []
        notes = reserves(warnings, letter_failed=letter_failed)
        linkedin = linkedin_section(article.linkedin, url) if article is not None else ""
        subject = subject_online(f"du {day_label(day)}", "édition", notes)
        return Backstage(
            subject=f"Échec après publication, {day_label(day)}" if failed else subject,
            moons=moons,
            label=label,
            title="L'édition est en ligne",
            text=f"« {article.frontmatter.title} »" if article is not None else "",
            logs=logs,
            notes=notes,
            error=(run.error or "Erreur inconnue") if failed else "",
            link=(url, "Voir l'édition"),
            episode=episode if isinstance(episode, PodcastArtifact) else None,
            sections=linkedin + sources,
            metrics=metrics,
        ).email()

    if run.status is RunStatus.skipped:
        return Backstage(
            subject="Nuit calme, pas d'édition ce matin",
            moons=moons,
            label=label,
            title="Nuit calme",
            text="Trop peu de newsletters reçues cette nuit pour en tirer un article. "
            "Aucune lettre n'est partie. Il n'y a rien à faire.",
            logs=logs,
            sections=sources,
            metrics=metrics,
        ).email()

    stopped = next((s.name for s in run.steps if s.status is RunStatus.failure), None)
    if article is not None and stopped is StepName.github:
        subject, title = "Échec : édition écrite, mais pas publiée", "L'édition n'est pas en ligne"
        text = (
            f"« {article.frontmatter.title} » est écrit, mais sa mise en ligne a échoué. "
            "Aucune lettre n'est partie. Relancer écrira un nouvel article."
        )
    else:
        subject, title = "Échec : pas d'édition ce matin", "Pas d'édition ce matin"
        reason = _FAILED_AT.get(stopped, "") if stopped is not None else ""
        text = f"{reason} Rien n'a été publié et aucune lettre n'est partie.".strip()
    return Backstage(
        subject=subject,
        moons=moons,
        label=label,
        title=title,
        text=text,
        logs=logs,
        error=run.error or "Erreur inconnue",
        command=f"just run-cloud {run.date}",
        sections=(linkedin_section(article.linkedin, None) if article is not None else "")
        + sources,
        metrics=metrics,
    ).email()
