"""Strip subscriber identifiers and campaign tags from newsletter URLs.

Newsletter links are personalised: Substack appends a JWT naming the subscriber, others a
subscriber id. The pipeline publishes the URLs it ingests, so whatever survives here ends up on
a public site. Pure and offline: a parameter is only dropped when the link is known to resolve
without it, and nothing is ever fetched.

A URL is an identity key across the pipeline (dedup, source weights, citation matching, fiches),
hence three guarantees: `clean_url` never raises, returns an already-clean URL byte-for-byte, and
is idempotent.
"""

from __future__ import annotations

import base64
import json
import re
from typing import Any, cast
from urllib.parse import urlsplit

# Campaign tags and well-known per-recipient ids added by mailing platforms, on any host.
_TRACKING_PREFIX = "utm_"
_TRACKING_PARAMS: frozenset[str] = frozenset(
    {"mc_eid", "mc_cid", "_hsenc", "_hsmi", "mkt_tok", "ck_subscriber_id"}
)

# Substack: `token` is the subscriber JWT, `j` and `r` carry the subscriber's user id, and the rest
# act on behalf of the reader (`submitLike`, `triggerShare`) or describe them (`isFreemail`).
# `post_id` / `publication_id` are absent on purpose: `app-link/post` needs them to resolve.
_SUBSTACK_PARAMS: frozenset[str] = frozenset(
    {"token", "j", "r", "isFreemail", "submitLike", "triggerShare", "action"}
)

# Names too short to strip everywhere, on the hosts where they were seen to be subscriber ids.
_HOST_PARAMS: dict[str, frozenset[str]] = {
    "mailchi.mp": frozenset({"e"}),
    "leadershipintech.com": frozenset({"sid"}),
    "programmingdigest.net": frozenset({"sid"}),
}

# `/links/<n>/<subscriber uuid>/email`, on two newsletters of one publisher: `/links/<n>/email`
# redirects to the same page.
_SUBSCRIBER_LINK = re.compile(
    r"^(https?://(?:www\.)?(?:leadershipintech\.com|programmingdigest\.net)/links/\d+)"
    r"/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?=/email)",
    re.IGNORECASE,
)

# `substack.com/redirect/2/<payload>.<signature>`: the payload is base64url JSON whose `e` is the
# real target, itself carrying the subscriber token.
_SUBSTACK_REDIRECT_PREFIX = "/redirect/2/"

# Every JWT starts with this: base64url of `{"`.
_JWT_PREFIX = "eyJ"


def _is_substack(host: str) -> bool:
    return host == "substack.com" or host.endswith(".substack.com")


def _substack_redirect_target(path: str) -> str | None:
    """The target of a `/redirect/2/` link, or None when the payload is not the known shape."""
    payload = path.removeprefix(_SUBSTACK_REDIRECT_PREFIX).split(".", 1)[0]
    try:
        decoded: Any = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except ValueError:  # covers bad base64, bad UTF-8 and bad JSON
        return None
    if not isinstance(decoded, dict):
        return None
    target = cast("dict[str, Any]", decoded).get("e")
    if isinstance(target, str) and target.startswith(("http://", "https://")):
        return target
    return None


def _is_jwt_token(param: str) -> bool:
    return param.startswith(f"token={_JWT_PREFIX}")


def clean_url(url: str) -> str:
    """Return `url` without subscriber identifiers or campaign tags."""
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").removeprefix("www.")
    except ValueError:  # e.g. an unbalanced `[` in the authority
        return url

    if host == "substack.com" and parts.path.startswith(_SUBSTACK_REDIRECT_PREFIX):
        target = _substack_redirect_target(parts.path)
        if target is not None:
            return clean_url(target)

    url = _SUBSCRIBER_LINK.sub(r"\1", url)

    # Edit the raw string: a parse/re-encode round trip would alter URLs that need no cleaning.
    before_fragment, hash_sign, fragment = url.partition("#")
    base, _, query = before_fragment.partition("?")
    params = query.split("&") if query else []

    dropped = _TRACKING_PARAMS | _HOST_PARAMS.get(host, frozenset())
    # Substack publications also live on custom domains, where only the JWT gives them away.
    if _is_substack(host) or any(_is_jwt_token(p) for p in params):
        dropped |= _SUBSTACK_PARAMS

    kept = [
        p
        for p in params
        if not p.startswith(_TRACKING_PREFIX) and p.split("=", 1)[0] not in dropped
    ]
    if len(kept) == len(params):
        return url
    return base + ("?" + "&".join(kept) if kept else "") + hash_sign + fragment
