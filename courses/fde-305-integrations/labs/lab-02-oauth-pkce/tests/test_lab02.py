import base64
import hashlib
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import oauth  # noqa: E402


def test_verifier_length_and_charset():
    value = oauth.code_verifier(seed=1)
    assert len(value) == 64
    assert all(char in oauth.UNRESERVED for char in value)


def test_verifier_deterministic_with_seed():
    assert oauth.code_verifier(seed=7) == oauth.code_verifier(seed=7)


def test_verifier_differs_with_seed():
    assert oauth.code_verifier(seed=7) != oauth.code_verifier(seed=8)


def test_verifier_custom_length():
    assert len(oauth.code_verifier(seed=1, length=43)) == 43


def test_verifier_rejects_bad_length():
    with pytest.raises(ValueError):
        oauth.code_verifier(seed=1, length=42)
    with pytest.raises(ValueError):
        oauth.code_verifier(seed=1, length=129)


def test_verifier_rejects_bad_seed():
    with pytest.raises(ValueError):
        oauth.code_verifier(seed="1")


def test_challenge_is_s256_base64url():
    verifier = "a" * 43
    expected = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    assert oauth.challenge(verifier) == expected


def test_challenge_has_no_padding():
    assert "=" not in oauth.challenge("b" * 43)


def test_challenge_rejects_short_verifier():
    with pytest.raises(ValueError):
        oauth.challenge("short")


def test_authorize_url_contains_required_params():
    url = oauth.authorize_url(
        "https://id.example.com/authorize", "client-1", "https://app.example.com/cb",
        "read:invoices", "state-123", oauth.code_verifier(seed=3),
    )
    params = parse_qs(urlparse(url).query)
    assert params["response_type"] == ["code"]
    assert params["code_challenge_method"] == ["S256"]
    assert params["state"] == ["state-123"]
    assert params["client_id"] == ["client-1"]


def test_authorize_url_encodes_redirect():
    url = oauth.authorize_url(
        "https://id.example.com/authorize", "c", "https://app.example.com/cb?x=1",
        "read", "s", oauth.code_verifier(seed=3),
    )
    assert "redirect_uri=https%3A%2F%2Fapp.example.com%2Fcb%3Fx%3D1" in url


def test_authorize_url_appends_to_existing_query():
    url = oauth.authorize_url(
        "https://id.example.com/authorize?tenant=a", "c", "https://app/cb", "read", "s",
        oauth.code_verifier(seed=3),
    )
    assert "?tenant=a&" in url


def test_authorize_url_rejects_empty_client():
    with pytest.raises(ValueError):
        oauth.authorize_url("https://id", "", "https://app/cb", "read", "s", oauth.code_verifier(seed=3))


def test_parse_callback():
    result = oauth.parse_callback("https://app.example.com/cb?code=abc&state=xyz")
    assert result == {"code": "abc", "state": "xyz"}


def test_parse_callback_raises_on_error():
    with pytest.raises(ValueError):
        oauth.parse_callback("https://app.example.com/cb?error=access_denied&state=xyz")


def test_parse_callback_requires_code_and_state():
    with pytest.raises(ValueError):
        oauth.parse_callback("https://app.example.com/cb?code=abc")


def test_token_form():
    form = oauth.token_form("client-1", "abc", "https://app/cb", "v" * 43)
    assert form["grant_type"] == "authorization_code"
    assert form["code_verifier"] == "v" * 43


def test_token_form_rejects_empty_code():
    with pytest.raises(ValueError):
        oauth.token_form("client-1", "", "https://app/cb", "v" * 43)


def test_expiry_before_boundary():
    assert oauth.is_expired(expires_at=1000, now=939) is False


def test_expiry_at_skew_boundary():
    assert oauth.is_expired(expires_at=1000, now=940) is True


def test_expiry_rejects_negative_skew():
    with pytest.raises(ValueError):
        oauth.is_expired(1000, 900, skew=-1)
