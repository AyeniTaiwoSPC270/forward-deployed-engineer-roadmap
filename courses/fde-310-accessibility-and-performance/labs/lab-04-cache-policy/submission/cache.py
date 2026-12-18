"""cache.py — read Cache-Control like the CDN will, before it does."""

from __future__ import annotations

DIRECTIVES_WITH_VALUE = {"max-age", "s-maxage", "stale-while-revalidate", "stale-if-error"}


def _headers(headers: dict) -> dict:
    if not isinstance(headers, dict):
        raise ValueError("headers must be a dict")
    return {str(key).lower(): str(value) for key, value in headers.items()}


def parse_cache_control(headers: dict) -> dict:
    clean = _headers(headers)
    raw = clean.get("cache-control", "")
    directives = {}
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            key, value = part.split("=", 1)
            key = key.strip().lower()
            value = value.strip().strip('"')
            if key in DIRECTIVES_WITH_VALUE:
                try:
                    directives[key] = int(value)
                except ValueError as exc:
                    raise ValueError(f"{key} must be an integer") from exc
            else:
                directives[key] = value
        else:
            directives[part.lower()] = True
    return directives


def freshness_lifetime(headers: dict, shared: bool = True) -> int:
    directives = parse_cache_control(headers)
    if directives.get("no-store"):
        return 0
    if shared and "s-maxage" in directives:
        return directives["s-maxage"]
    return directives.get("max-age", 0)


def is_cacheable(headers: dict, shared: bool = True) -> bool:
    directives = parse_cache_control(headers)
    if directives.get("no-store"):
        return False
    if shared and directives.get("private"):
        return False
    return "max-age" in directives or "s-maxage" in directives


def is_fresh(headers: dict, age_seconds: int, shared: bool = True) -> bool:
    if isinstance(age_seconds, bool) or not isinstance(age_seconds, int) or age_seconds < 0:
        raise ValueError("age_seconds must be a non-negative integer")
    return age_seconds < freshness_lifetime(headers, shared)


def etag_matches(if_none_match: str, etag: str) -> bool:
    if not isinstance(if_none_match, str) or not isinstance(etag, str):
        raise ValueError("etags must be strings")
    def normal(value: str) -> str:
        value = value.strip()
        return value[2:] if value.startswith("W/") else value
    candidates = [part.strip() for part in if_none_match.split(",")]
    return any(normal(candidate) == normal(etag) or candidate.strip() == "*" for candidate in candidates)


def audit(headers: dict) -> dict:
    directives = parse_cache_control(headers)
    problems = []
    if directives.get("no-store") and (directives.get("public") or "max-age" in directives):
        problems.append("no_store_with_cacheable")
    if directives.get("private") and directives.get("public"):
        problems.append("private_and_public")
    if directives.get("immutable") and "max-age" not in directives:
        problems.append("immutable_without_max_age")
    vary = _headers(headers).get("vary", "").lower()
    if "user-agent" in vary:
        problems.append("vary_user_agent")
    return {
        "cacheable": is_cacheable(headers),
        "lifetime": freshness_lifetime(headers),
        "problems": problems,
        "ok": not problems,
    }
