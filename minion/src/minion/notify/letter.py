"""The newsletter: one edition, as its readers get it.

Pure formatting. Nothing here may concern the run or its author (status, cost, logs, LinkedIn
draft): that is the other mail's (`notify/message.py`), because this one is meant for subscribers.
"""

from __future__ import annotations

import datetime as dt
import html
import re
from dataclasses import dataclass

from minion.config import ARTICLE_URL_TEMPLATE, DIGEST_URL_TEMPLATE, SITE_BASE_URL
from minion.dates import day_label, weekday_name
from minion.digest.models import PublishedArticle
from minion.digest.week import Week
from minion.generate.models import GeneratedArticle
from minion.notify.layout import (
    INK,
    INK_SOFT,
    LEAD,
    LINK,
    NIGHT,
    ON_NIGHT,
    ON_NIGHT_SOFT,
    RULE,
    SANS,
    SERIF,
    TEXT,
    button,
    document,
    header,
    inline,
    owl_mark,
    plain,
    row,
)
from minion.notify.links import reader_url, target_host
from minion.notify.moon import moon
from minion.notify.ports import Email, InlineImage
from minion.podcast.models import PodcastArtifact
from minion.publish.models import ImageArtifact

_WORDS_PER_MINUTE = 200  # the site's own estimate (reading-time's default)
_PREHEADER_CHARS = 180
# Kept off the outline: a section of leftovers says nothing of what the digest is about.
_LEFTOVERS = "Passé entre les mailles"
_BRIEFS = "Aussi dans la veille"

_TITLE = re.compile(r"\A\s*# .*\n")
_H2 = re.compile(r"^## ", re.MULTILINE)
_H3 = re.compile(r"^### ", re.MULTILINE)
_BRIEF = re.compile(r"^### \[(.+?)\]\((\S+)\)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class _Parts:
    lead: str
    sections: list[str]
    briefs: list[tuple[str, str]]  # title, url


def _parts(body: str) -> _Parts:
    """The article's opening, its section titles, and the links of « Aussi dans la veille »."""
    main, *rest = _H2.split(_TITLE.sub("", body))
    lead, *sections = _H3.split(main)
    briefs = next((r for r in rest if r.startswith(_BRIEFS)), "")
    opening = re.sub(r"^---\s*$", "", lead, flags=re.MULTILINE).strip()
    return _Parts(
        lead=opening.split("\n\n")[0],
        sections=[s.split("\n", 1)[0].strip() for s in sections],
        briefs=_BRIEF.findall(briefs),
    )


def _minutes(body: str) -> int:
    words = re.sub(r"\(https?://\S+\)", "", body).split()
    return max(1, round(len(words) / _WORDS_PER_MINUTE))


def _kicker(text: str) -> str:
    return (
        f'<div style="font-family:{SERIF};font-size:20px;color:{INK};border-top:1px solid {RULE};'
        f'padding-top:22px;margin-bottom:12px;">{html.escape(text)}</div>'
    )


def _briefs_html(briefs: list[tuple[str, str]]) -> str:
    if not briefs:
        return ""
    items = "".join(
        f'<div style="margin-bottom:12px;font-family:{SANS};">'
        f'<a href="{html.escape(reader_url(url))}" style="font-size:16px;line-height:1.4;'
        f'font-weight:600;color:{LINK};text-decoration:none;">{html.escape(title)}</a> '
        f'<span style="font-size:13px;color:{INK_SOFT};">{html.escape(target_host(url))}</span>'
        "</div>"
        for title, url in briefs
    )
    return row(_kicker(_BRIEFS) + items, "18px 32px 14px")


def _days_html(articles: list[PublishedArticle]) -> str:
    if not articles:
        return ""
    rows = "".join(
        f'<tr><td valign="top" style="padding:0 14px 12px 0;font-family:{SANS};font-size:14px;'
        f'line-height:1.5;color:{INK_SOFT};white-space:nowrap;">'
        f"{weekday_name(dt.date.fromisoformat(a.date)).capitalize()}</td>"
        f'<td style="padding-bottom:12px;font-family:{SANS};font-size:16px;line-height:1.4;">'
        f'<a href="{html.escape(a.url)}" style="color:{LINK};text-decoration:none;">'
        f"{html.escape(a.title)}</a></td></tr>"
        for a in articles
    )
    table = f'<table role="presentation" cellpadding="0" cellspacing="0">{rows}</table>'
    return row(_kicker("Les rondes de la semaine") + table, "18px 32px 14px")


def _footer(article: GeneratedArticle) -> str:
    # Same statement as site/src/layouts/ArticleLayout.astro.
    origin = "à partir de la veille d'Aurélien Allienne"
    if article.frontmatter.positions:
        origin = "à partir de la veille et des prises de position d'Aurélien Allienne"
    links = " &nbsp;·&nbsp; ".join(
        f'<a href="{SITE_BASE_URL}/{path}" style="color:{ON_NIGHT};">{text}</a>'
        for path, text in (("", "Le site"), ("podcasts/", "Podcast"), ("fiches/", "Carnet"))
    )
    return row(
        f'<div style="font-family:{SERIF};font-size:18px;line-height:1.4;color:{ON_NIGHT};">'
        "La ronde est finie.<br>La prochaine arrive demain à 6 h.</div>"
        f'<div style="font-family:{SANS};font-size:14px;color:{ON_NIGHT_SOFT};margin-top:14px;">'
        f'{links}<div style="font-size:12px;line-height:1.5;margin-top:14px;">'
        f"Rédigé automatiquement par une IA, {origin}.</div></div>",
        "28px 32px 30px",
        NIGHT,
    )


@dataclass(frozen=True)
class _Edition:
    subject: str
    moons: str
    label: str
    url: str
    read: str
    listen: str


def _build(
    edition: _Edition,
    article: GeneratedArticle,
    image: ImageArtifact | None,
    episode: PodcastArtifact | None,
    days: list[PublishedArticle],
) -> Email:
    parts = _parts(article.body)
    images = [owl_mark()]
    note = f"{_minutes(article.body)} min de lecture"
    listen = ""
    if episode is not None and episode.available:
        listen = button(episode.audio_url, edition.listen, primary=False)
        if episode.duration_seconds:
            note += f" · {max(1, round(episode.duration_seconds / 60))} min d'écoute"

    rows = header(edition.moons, edition.label, article.frontmatter.title, note=note)
    if image is not None and image.available:
        images.append(InlineImage(cid="illustration", png=image.png))
        rows += (
            f'<tr><td style="background:{NIGHT};"><a href="{edition.url}">'
            '<img src="cid:illustration" width="600" alt="" '
            'style="display:block;width:100%;height:auto;border:0;"></a></td></tr>'
        )
    rows += row(f'<p style="{LEAD}">{inline(parts.lead)}</p>')
    outline = "".join(
        f'<li style="margin-bottom:8px;">{inline(s)}</li>'
        for s in parts.sections
        if s != _LEFTOVERS
    )
    if outline:
        rows += row(f'<ul style="{TEXT}margin:0;padding-left:20px;">{outline}</ul>', "4px 32px 0")
    rows += row(button(edition.url, edition.read) + listen, "22px 32px 8px")
    rows += _briefs_html(parts.briefs) + _days_html(days) + _footer(article)
    return Email(
        subject=edition.subject,
        body=document(plain(parts.lead)[:_PREHEADER_CHARS], rows),
        images=tuple(images),
    )


def build_daily_letter(
    date: str,
    article: GeneratedArticle,
    image: ImageArtifact | None = None,
    episode: PodcastArtifact | None = None,
) -> Email:
    """The letter of the edition published for `date`."""
    day = dt.date.fromisoformat(date)
    edition = _Edition(
        subject=article.frontmatter.title,
        moons=moon(date),
        label=f"{weekday_name(day)} {day_label(day)}".capitalize(),
        url=ARTICLE_URL_TEMPLATE.format(date=date),
        read="Lire l'édition",
        listen="Écouter l'épisode",
    )
    return _build(edition, article, image, episode, [])


def build_weekly_letter(
    week: Week,
    article: GeneratedArticle,
    image: ImageArtifact | None,
    episode: PodcastArtifact | None,
    days: list[PublishedArticle],
) -> Email:
    """The letter of `week`'s digest; `days` are the week's editions."""
    edition = _Edition(
        subject=f"La semaine : {article.frontmatter.title}",
        moons="".join(moon(d) for d in week.days),
        label=week.label.capitalize(),
        url=DIGEST_URL_TEMPLATE.format(week=week.key),
        read="Lire le condensé",
        listen="Écouter la semaine",
    )
    return _build(edition, article, image, episode, days)
