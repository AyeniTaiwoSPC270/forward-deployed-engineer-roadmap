"""refs.py — parse and compare container image references."""

from __future__ import annotations

import re

_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
_MUTABLE = {"latest", "main", "master", "prod", "production", "staging", "dev", "edge"}


def parse_reference(text: str) -> dict:
    """Split 'registry/repo:tag@sha256:...' into its four parts, with defaults applied."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("reference must be a non-empty string")
    body = text.strip()
    digest = ""
    if "@" in body:
        body, digest = body.split("@", 1)
        if not _DIGEST.match(digest):
            raise ValueError(f"invalid digest {digest!r}")
    registry = "docker.io"
    first, _, rest = body.partition("/")
    if rest and ("." in first or ":" in first or first == "localhost"):
        registry, body = first, rest
    tag = ""
    if ":" in body:
        body, tag = body.rsplit(":", 1)
        if not tag or "/" in tag:
            raise ValueError("invalid tag")
    if not body:
        raise ValueError("reference must name a repository")
    if "/" not in body and registry == "docker.io":
        body = f"library/{body}"
    if not tag and not digest:
        tag = "latest"
    return {"registry": registry, "repository": body, "tag": tag, "digest": digest}


def normalise(text: str) -> str:
    """Canonical form: registry/repository[:tag][@digest]."""
    parts = parse_reference(text)
    out = f"{parts['registry']}/{parts['repository']}"
    if parts["tag"]:
        out += f":{parts['tag']}"
    if parts["digest"]:
        out += f"@{parts['digest']}"
    return out


def is_pinned(text: str) -> bool:
    """True when the reference carries a sha256 digest."""
    return bool(parse_reference(text)["digest"])


def same_image(left: str, right: str) -> bool:
    """Two references to the same bytes: digest when both are pinned, name otherwise."""
    a, b = parse_reference(left), parse_reference(right)
    if a["digest"] and b["digest"]:
        return a["digest"] == b["digest"]
    return normalise(left) == normalise(right)


def mutable_tag_violations(references: list[str]) -> list[str]:
    """References whose tag can move under a running deployment."""
    bad = []
    for reference in references:
        parts = parse_reference(reference)
        if parts["digest"]:
            continue
        if parts["tag"] in _MUTABLE:
            bad.append(reference)
    return bad


def deploy_reference(text: str) -> str:
    """The digest form a deployment should use. Raises when the image is not pinned."""
    parts = parse_reference(text)
    if not parts["digest"]:
        raise ValueError(f"{text!r} is not pinned to a digest")
    return f"{parts['registry']}/{parts['repository']}@{parts['digest']}"


def tag_report(references: list[str]) -> dict:
    """Counts a reviewer wants: total, pinned, mutable, distinct repositories."""
    pinned = sum(1 for ref in references if is_pinned(ref))
    repos = {normalise(ref).split("@")[0].rsplit(":", 1)[0] for ref in references}
    return {
        "total": len(references),
        "pinned": pinned,
        "mutable": len(mutable_tag_violations(references)),
        "repositories": len(repos),
    }
