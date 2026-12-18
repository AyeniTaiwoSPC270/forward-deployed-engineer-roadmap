"""Hidden tests for FDE-120 Lab 1 — repair.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SUBMISSION = LAB / "submission"

sys.path.insert(0, str(SUBMISSION))

if not (SUBMISSION / "repair.py").is_file():
    pytest.skip("expected submission/repair.py", allow_module_level=True)

import repair  # noqa: E402


@pytest.mark.parametrize("text,expected", [
    ("12", 12),
    (" 12 ", 12),
    ("1_000", 1000),
    ("-4", -4),
    ("+7", 7),
    (" 0007 ", 7),
])
def test_parse_quantity_ok(text, expected):
    assert repair.parse_quantity(text) == expected


@pytest.mark.parametrize("bad", ["7.5", "twelve", "", "   ", "1 0", "0x10"])
def test_parse_quantity_rejects_text(bad):
    with pytest.raises(ValueError) as exc:
        repair.parse_quantity(bad)
    assert repr(bad) in str(exc.value)


@pytest.mark.parametrize("bad", [None, 12, [], 3.5])
def test_parse_quantity_never_typeerror(bad):
    with pytest.raises(ValueError) as exc:
        repair.parse_quantity(bad)
    assert repr(bad) in str(exc.value)


def test_mean_empty_is_zero():
    assert repair.mean([]) == 0.0


def test_mean_single_is_float():
    result = repair.mean([4])
    assert result == 4.0
    assert isinstance(result, float)


def test_mean_values():
    assert repair.mean([1, 2, 3, 4]) == pytest.approx(2.5)
    assert repair.mean((2, 4)) == pytest.approx(3.0)


def test_mean_does_not_mutate():
    values = [1.0, 2.0]
    repair.mean(values)
    assert values == [1.0, 2.0]


def test_append_tag_returns_new_list():
    tags = ["a"]
    result = repair.append_tag(tags, "b")
    assert result == ["a", "b"]
    assert tags == ["a"]


def test_append_tag_no_shared_default():
    repair.append_tag(None, "x")
    assert repair.append_tag(None, "y") == ["y"]


def test_append_tag_none():
    assert repair.append_tag(None, "first") == ["first"]
    assert repair.append_tag([], "first") == ["first"]


def test_count_words_basic():
    assert repair.count_words("The cat, the hat!") == {"the": 2, "cat": 1, "hat": 1}


def test_count_words_quotes_and_brackets():
    assert repair.count_words('"Hello" (hello) HELLO;') == {"hello": 3}


def test_count_words_empty():
    assert repair.count_words("") == {}
    assert repair.count_words("   \n\t ") == {}


def test_count_words_order_is_first_appearance():
    assert list(repair.count_words("b a b c").keys()) == ["b", "a", "c"]


def test_count_words_hyphen_kept():
    assert repair.count_words("forward-deployed engineer") == {
        "forward-deployed": 1,
        "engineer": 1,
    }


def test_setting_present_falsy_values():
    assert repair.setting({"a": 0}, "a", 9) == 0
    assert repair.setting({"a": ""}, "a", "x") == ""
    assert repair.setting({"a": False}, "a", True) is False
    assert repair.setting({"a": None}, "a", "fallback") is None


def test_setting_missing_returns_default():
    assert repair.setting({}, "a") is None
    assert repair.setting({}, "a", 5) == 5


def test_setting_dotted_path():
    config = {"db": {"host": "localhost", "port": 5432}}
    assert repair.setting(config, "db.host") == "localhost"
    assert repair.setting(config, "db.port") == 5432


def test_setting_dotted_miss_and_non_dict():
    assert repair.setting({"db": {}}, "db.host", "none") == "none"
    assert repair.setting({"db": "sqlite"}, "db.host", "none") == "none"
    assert repair.setting({}, "db.host", "none") == "none"


def test_safe_divide():
    assert repair.safe_divide(10, 4) == 2.5
    assert repair.safe_divide(1, 3) == 0.333333
    assert repair.safe_divide(0.3, 1) == 0.3


def test_safe_divide_zero():
    assert repair.safe_divide(5, 0) == 0.0
    assert repair.safe_divide(5, 0.0) == 0.0


def test_no_prints_and_no_bare_pass():
    text = (SUBMISSION / "repair.py").read_text(encoding="utf-8")
    assert "print(" not in text
    assert "except:" not in text
