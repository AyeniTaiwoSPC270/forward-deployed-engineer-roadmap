import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import version_gate  # noqa: E402


def test_parse_version():
    assert version_gate.parse_version("1.4.2") == (1, 4, 2)


def test_parse_version_strips_v():
    assert version_gate.parse_version("v2.0.10") == (2, 0, 10)


def test_parse_rejects_two_parts():
    with pytest.raises(ValueError):
        version_gate.parse_version("1.4")


def test_parse_rejects_prerelease():
    with pytest.raises(ValueError):
        version_gate.parse_version("1.4.2-beta")


def test_compare_less():
    assert version_gate.compare("1.2.3", "1.10.0") == -1


def test_compare_equal():
    assert version_gate.compare("1.2.3", "1.2.3") == 0


def test_compare_greater():
    assert version_gate.compare("2.0.0", "1.99.99") == 1


def test_supported_at_minimum():
    assert version_gate.is_supported("1.5.0", "1.5.0") is True


def test_unsupported_below_minimum():
    assert version_gate.is_supported("1.4.9", "1.5.0") is False


def test_update_none():
    assert version_gate.update_kind("1.6.0", "1.6.0", "1.2.0") == "none"


def test_update_optional():
    assert version_gate.update_kind("1.4.0", "1.6.0", "1.2.0") == "optional"


def test_update_forced():
    assert version_gate.update_kind("1.1.0", "1.6.0", "1.2.0") == "forced"


def test_runtime_compatible():
    assert version_gate.runtime_compatible("1.0.0", "1.0.0") is True
    assert version_gate.runtime_compatible("1.0.0", "1.1.0") is False


def test_runtime_rejects_empty():
    with pytest.raises(ValueError):
        version_gate.runtime_compatible("", "1.0.0")


def test_next_build():
    assert version_gate.next_build(41) == 42


def test_next_build_rejects_bool():
    with pytest.raises(ValueError):
        version_gate.next_build(True)
