"""deeplinks.py — route a link into a screen without crashing on the way."""

from __future__ import annotations

from urllib.parse import parse_qs, quote, urlparse

HOSTS = {"app.example.com", "www.example.com"}


def parse_deep_link(url: str) -> dict:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")
    parsed = urlparse(url.strip())
    if not parsed.scheme:
        raise ValueError("url needs a scheme")
    scheme = parsed.scheme.lower()
    if scheme in {"http", "https"}:
        if parsed.netloc.lower() not in HOSTS:
            raise ValueError("untrusted host")
        path = parsed.path or "/"
    else:
        if scheme != "myapp":
            raise ValueError("unsupported scheme")
        path = "/" + parsed.netloc + parsed.path
    segments = [segment for segment in path.split("/") if segment]
    query = {key: values[-1] for key, values in parse_qs(parsed.query).items()}
    return {
        "scheme": scheme,
        "route": "/" + "/".join(segments),
        "segments": segments,
        "query": query,
    }


def match_route(pattern: str, path: str) -> dict | None:
    if not isinstance(pattern, str) or not pattern.startswith("/"):
        raise ValueError("pattern must start with /")
    if not isinstance(path, str) or not path.startswith("/"):
        raise ValueError("path must start with /")
    pattern_parts = [part for part in pattern.split("/") if part]
    path_parts = [part for part in path.split("/") if part]
    if len(pattern_parts) != len(path_parts):
        return None
    params = {}
    for expected, actual in zip(pattern_parts, path_parts):
        if expected.startswith(":"):
            if not actual:
                return None
            params[expected[1:]] = actual
        elif expected != actual:
            return None
    return params


def build_deep_link(base: str, route: str, params: dict | None = None) -> str:
    if not isinstance(base, str) or "://" not in base:
        raise ValueError("base must be an absolute URL")
    if not isinstance(route, str):
        raise ValueError("route must be a string")
    path = "/" + "/".join(segment for segment in route.split("/") if segment)
    query = ""
    if params:
        if not isinstance(params, dict):
            raise ValueError("params must be a dict")
        query = "?" + "&".join(f"{quote(str(k))}={quote(str(v))}" for k, v in params.items())
    trimmed = base.rstrip("/")
    if trimmed.endswith(":"):
        trimmed += "//"
    return trimmed + path + query


def safe_route(url: str, fallback: str = "/home") -> str:
    try:
        return parse_deep_link(url)["route"]
    except ValueError:
        return fallback
