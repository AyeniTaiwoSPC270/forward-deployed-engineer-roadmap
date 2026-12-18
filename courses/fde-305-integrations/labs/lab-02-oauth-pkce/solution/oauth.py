"""oauth.py — authorization code with PKCE, checked before it is used."""

from __future__ import annotations

import base64
import hashlib
import random
from urllib.parse import parse_qs, urlencode, urlparse

UNRESERVED = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"


def _seed(seed) -> int:
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    return seed


def code_verifier(seed: int = 0, length: int = 64) -> str:
    seed = _seed(seed)
    if isinstance(length, bool) or not isinstance(length, int) or not 43 <= length <= 128:
        raise ValueError("length must be between 43 and 128")
    rng = random.Random(seed)
    return "".join(rng.choice(UNRESERVED) for _ in range(length))


def challenge(verifier: str) -> str:
    if not isinstance(verifier, str) or not 43 <= len(verifier) <= 128:
        raise ValueError("verifier must be 43 to 128 characters")
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def authorize_url(base: str, client_id: str, redirect_uri: str, scope: str, state: str, verifier: str) -> str:
    for name, value in (("base", base), ("client_id", client_id), ("redirect_uri", redirect_uri),
                        ("scope", scope), ("state", state), ("verifier", verifier)):
        if not isinstance(value, str) or not value:
            raise ValueError(f"{name} must be a non-empty string")
    query = urlencode(
        {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": scope,
            "state": state,
            "code_challenge": challenge(verifier),
            "code_challenge_method": "S256",
        }
    )
    return base + ("&" if "?" in base else "?") + query


def parse_callback(url: str) -> dict:
    if not isinstance(url, str) or not url:
        raise ValueError("url must be a non-empty string")
    params = parse_qs(urlparse(url).query)
    if "error" in params:
        raise ValueError(f"authorization failed: {params['error'][0]}")
    if "code" not in params or "state" not in params:
        raise ValueError("callback needs code and state")
    return {"code": params["code"][0], "state": params["state"][0]}


def token_form(client_id: str, code: str, redirect_uri: str, verifier: str) -> dict:
    for name, value in (("client_id", client_id), ("code", code), ("redirect_uri", redirect_uri), ("verifier", verifier)):
        if not isinstance(value, str) or not value:
            raise ValueError(f"{name} must be a non-empty string")
    return {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "code": code,
        "redirect_uri": redirect_uri,
        "code_verifier": verifier,
    }


def is_expired(expires_at: int, now: int, skew: int = 60) -> bool:
    for name, value in (("expires_at", expires_at), ("now", now), ("skew", skew)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
    if skew < 0:
        raise ValueError("skew must be non-negative")
    return now >= expires_at - skew
