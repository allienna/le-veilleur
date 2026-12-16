"""Clean the URLs of already-published articles and fiches with the pipeline's own rules.

Run with `just clean-urls` after changing `minion/src/minion/ingest/urls.py`, or to catch up on
days published by an image that predates it. Idempotent: a second run changes nothing.
"""

from __future__ import annotations

import re
from pathlib import Path

from minion.ingest.urls import clean_url

CONTENT = Path(__file__).resolve().parent.parent / "site" / "src" / "content"
_URL = re.compile(r"https?://[^\s)\"'<>\]]+")


def _clean_match(match: re.Match[str]) -> str:
    # Punctuation right after a bare URL in prose belongs to the sentence, not to the URL.
    url = match[0].rstrip(".,;:`*_…")
    return clean_url(url) + match[0][len(url) :]


def main() -> None:
    changed = 0
    for path in sorted((*CONTENT.glob("articles/*.md"), *CONTENT.glob("fiches/*.md"))):
        before = path.read_bytes().decode("utf-8")
        after = _URL.sub(_clean_match, before)
        if after != before:
            path.write_bytes(after.encode("utf-8"))
            changed += 1
    print(f"{changed} file(s) changed")


if __name__ == "__main__":
    main()
