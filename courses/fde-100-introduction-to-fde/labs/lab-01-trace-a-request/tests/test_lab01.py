"""Hidden acceptance tests for Lab 1: trace a request.

Checks evidence, not eloquence. A report that names the issuer, the expiry and the codes
passes; a report full of adjectives does not.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent / "submission" / "report.md"


@pytest.fixture(scope="module")
def text() -> str:
    if not REPORT.exists():
        pytest.fail(f"missing {REPORT.relative_to(HERE.parent)} — write the report first")
    return REPORT.read_text(encoding="utf-8")


def test_has_seven_sections(text: str) -> None:
    for n in range(1, 8):
        assert re.search(rf"^#{{1,3}}\s*{n}[.\s)]", text, re.M), (
            f"section {n} missing — the seven numbered headings are part of the spec"
        )


def test_has_ip_address(text: str) -> None:
    ips = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)
    real = [ip for ip in ips if not ip.startswith(("0.", "127.", "255."))]
    assert real, "no IPv4 address found — section 2 needs the resolved address"


def test_has_tls_expiry(text: str) -> None:
    has_date = re.search(r"\b(20\d{2})-?\d{2}-?\d{2}\b", text) or re.search(
        r"\b\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+20\d{2}\b",
        text,
    )
    assert has_date, "no certificate expiry date found — section 4 needs the real date"
    assert re.search(r"issuer|issued by|CN\s*=|Let'?s Encrypt|DigiCert|Google Trust|Sectigo|Amazon",
                     text, re.I), "no certificate issuer named"


def test_has_status_codes(text: str) -> None:
    codes = set(re.findall(r"\b([1-5]\d{2})\b", text))
    assert "200" in codes or "301" in codes or "302" in codes, "no successful status code recorded"
    assert "404" in codes, "the 404 from section 7 is missing"


def test_has_command_evidence(text: str) -> None:
    blocks = re.findall(r"```.*?```", text, re.S)
    assert len(blocks) >= 2, "expected at least two fenced code blocks with real command output"


def test_separates_dns_from_404(text: str) -> None:
    lowered = text.lower()
    assert "resolve" in lowered or "dns" in lowered, "section 7 must mention resolution"
    assert "404" in lowered, "section 7 must mention the 404"
    assert re.search(r"(not the same|different|unlike|distinct|whereas)", lowered), (
        "section 7 must say how a DNS failure differs from a 404, in your own words"
    )


def test_not_a_stub(text: str) -> None:
    words = len(text.split())
    assert words >= 350, f"report is only {words} words — evidence takes space"
