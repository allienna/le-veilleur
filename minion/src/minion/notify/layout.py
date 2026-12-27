"""What the two mails share: the site's look, within what mail clients accept.

Gmail drops inline SVG, web fonts and `data:` images, hence the inline styles, the table layout,
Georgia standing in for the site's Young Serif, and pictures attached by content id. Colours are
those of site/src/styles/global.css; amber never carries text on a light ground.
"""

from __future__ import annotations

import html
import re
from importlib.resources import files

from minion.config import SITE_BASE_URL
from minion.notify.links import reader_url
from minion.notify.ports import InlineImage

NIGHT = "#10183a"
DAWN = "#f3f5fb"
INK = "#161d3f"
INK_SOFT = "#505a82"
LINK = "#2b3fae"
RULE = "#cfd5ea"
ON_NIGHT = "#e9ecfa"
ON_NIGHT_SOFT = "#aab4dc"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "font-family:Menlo,Consolas,monospace;font-size:13px;line-height:1.5;word-break:break-word;"
TEXT = f"margin:0 0 16px;font-family:{SANS};font-size:16px;line-height:1.6;color:{INK};"
LEAD = f"{TEXT}font-size:18px;"

_NOTE = re.compile(r"\s*\[\[\d+\]\([^)\s]+\)\]")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC = re.compile(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])")
_CODE = re.compile(r"`([^`]+)`")
# A French « ? » or « » » must not start a line.
_TIGHT_SPACE = re.compile(r" (?=[?!:;»])|(?<=«) ")


def owl_mark() -> InlineImage:
    """The site's favicon, as a PNG."""
    return InlineImage(
        cid="hibou", png=files("minion.notify").joinpath("owl-mark.png").read_bytes()
    )


def _link(match: re.Match[str]) -> str:
    url = reader_url(html.unescape(match[2]))
    if not url.startswith(("http://", "https://")):
        return match[1]
    return f'<a href="{html.escape(url)}" style="color:{LINK};">{match[1]}</a>'


def inline(markdown: str) -> str:
    """One paragraph of the article as HTML, without its numbered notes."""
    out = html.escape(_NOTE.sub("", markdown), quote=False)
    out = _LINK.sub(_link, out)
    out = _BOLD.sub(r"<strong>\1</strong>", out)
    out = _ITALIC.sub(r"<em>\1</em>", out)
    code = (
        f"font-family:Menlo,Consolas,monospace;font-size:.88em;background:{DAWN};padding:1px 4px;"
    )
    return _CODE.sub(rf'<code style="{code}">\1</code>', out)


def plain(markdown: str) -> str:
    """The same paragraph as bare text, for the line the inbox shows after the subject."""
    out = _LINK.sub(r"\1", _NOTE.sub("", markdown))
    return " ".join(re.sub(r"[*`]", "", out).split())


def row(inner: str, padding: str = "28px 32px 0", background: str = "#ffffff") -> str:
    style = f"padding:{padding};background:{background};"
    return f'<tr><td class="px" style="{style}">{inner}</td></tr>'


def button(href: str, text: str, *, primary: bool = True) -> str:
    colours = (
        f"background:{NIGHT};color:#ffffff;border:1px solid {NIGHT};"
        if primary
        else f"background:#ffffff;color:{NIGHT};border:1px solid {INK_SOFT};"
    )
    return (
        f'<a href="{html.escape(href)}" style="display:inline-block;{colours}font-family:{SANS};'
        "font-size:15px;font-weight:600;line-height:1;padding:14px 22px;border-radius:6px;"
        f'text-decoration:none;margin:0 8px 10px 0;">{html.escape(text)}</a>'
    )


def header(
    moons: str, label: str, title: str, *, note: str = "", brand: str = "Le Veilleur"
) -> str:
    note_html = (
        f'<div style="font-family:{SANS};font-size:14px;color:{ON_NIGHT_SOFT};margin-top:14px;">'
        f"{html.escape(note)}</div>"
        if note
        else ""
    )
    return row(
        f"""<table role="presentation" cellpadding="0" cellspacing="0"><tr>
<td style="padding-right:10px;"><img src="cid:hibou" width="34" height="34" alt=""
 style="display:block;border:0;"></td>
<td style="font-family:{SERIF};font-size:20px;"><a href="{SITE_BASE_URL}/"
 style="color:{ON_NIGHT};text-decoration:none;">{html.escape(brand)}</a></td></tr></table>
<div style="font-family:{SANS};font-size:14px;color:{ON_NIGHT_SOFT};margin-top:28px;">
<span style="font-size:16px;letter-spacing:2px;">{moons}</span>&nbsp; {html.escape(label)}</div>
<h1 class="h1" style="margin:10px 0 0;font-family:{SERIF};font-weight:400;font-size:32px;
line-height:1.18;color:{ON_NIGHT};">{html.escape(title)}</h1>{note_html}""",
        "26px 32px 28px",
        NIGHT,
    )


def document(preheader: str, rows: str) -> str:
    """The complete mail. `preheader` is what the inbox shows next to the subject."""
    rows = _TIGHT_SPACE.sub("\u00a0", rows)
    # The padding keeps the client from filling the rest of that line with the mail's own text.
    padding = "&nbsp;&zwnj;" * 60
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="color-scheme" content="light"><title>Le Veilleur</title>
<style>@media (max-width:480px){{.px{{padding-left:20px!important;padding-right:20px!important}}
.h1{{font-size:27px!important}}.out{{padding:0!important}}}}</style></head>
<body style="margin:0;padding:0;background:{DAWN};">
<div style="display:none;max-height:0;overflow:hidden;">{html.escape(preheader)}{padding}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{DAWN}"><tr>
<td class="out" align="center" style="padding:24px 0;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0"
 style="width:100%;max-width:600px;">{rows}</table>
</td></tr></table></body></html>"""
