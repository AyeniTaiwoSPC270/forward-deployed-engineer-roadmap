"""Hidden tests for FDE-225 Lab 1 — expect.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "submission"))

import expect  # noqa: E402


def fails(actual, expected, path="value"):
    with pytest.raises(expect.ExpectationError) as info:
        expect.equal(actual, expected, path)
    return info.value


def test_equal_accepts_identical_scalars():
    for value in (None, 0, "", [], {}, "x", 3.5):
        expect.equal(value, value)


def test_equal_accepts_deeply_equal_structures():
    a = {"id": 7, "items": [{"sku": "A-1", "qty": 2}], "tags": ["rush"]}
    b = {"id": 7, "items": [{"sku": "A-1", "qty": 2}], "tags": ["rush"]}
    expect.equal(a, b, "order")


def test_scalar_difference_reports_caller_path():
    err = fails(3, 2, "order.total_cents")
    assert err.path == "order.total_cents"
    assert "expected: 2" in str(err)
    assert "actual:   3" in str(err)


def test_nested_dict_difference_reports_deepest_path():
    err = fails({"a": {"b": {"c": 1}}}, {"a": {"b": {"c": 2}}}, "payload")
    assert err.path == "payload.a.b.c"


def test_list_difference_reports_index():
    err = fails([10, 20, 30], [10, 20, 31], "values")
    assert err.path == "values[2]"


def test_difference_inside_list_of_records():
    actual = [{"sku": "A-1", "qty": 1}, {"sku": "B-2", "qty": 4}]
    expected = [{"sku": "A-1", "qty": 1}, {"sku": "B-2", "qty": 3}]
    assert fails(actual, expected, "order.items").path == "order.items[1].qty"


def test_message_contains_path_expected_and_actual_in_order():
    text = str(fails({"n": 1}, {"n": 2}, "body"))
    assert text.index("body.n") < text.index("expected: 2") < text.index("actual:   1")


def test_key_order_does_not_change_the_diagnosis():
    a = {"z": 1, "a": 2}
    b = {"a": 2, "z": 9}
    assert fails(a, b, "m").path == "m.z"


def test_bool_is_not_an_int():
    assert fails(1, True, "flag").path == "flag"
    assert fails(True, 1, "flag").path == "flag"
    expect.equal(True, True)
    expect.equal(0, 0)


def test_int_is_not_a_float():
    fails(1, 1.0, "ratio")


def test_length_mismatch_reports_container_path_and_lengths():
    err = fails([1, 2], [1, 2, 3], "items")
    assert err.path == "items"
    assert "3 items" in str(err)
    assert "2 items" in str(err)


def test_missing_key_says_missing():
    err = fails({"total": 100}, {"total": 100, "currency": "USD"}, "order")
    assert err.path == "order.currency"
    assert "<missing>" in str(err)


def test_extra_key_says_missing_on_the_expected_side():
    err = fails({"total": 100, "debug": True}, {"total": 100}, "order")
    assert err.path == "order.debug"
    assert "<missing>" in str(err)


def test_top_level_path_defaults_to_value():
    assert fails(1, 2).path == "value"


def test_raises_returns_the_exception():
    boom = ValueError("bad input")
    got = expect.raises(ValueError, lambda: (_ for _ in ()).throw(boom))
    assert got is boom


def test_raises_accepts_subclasses():
    expect.raises(LookupError, lambda: {}["x"])


def test_raises_reports_nothing_raised():
    with pytest.raises(expect.ExpectationError) as info:
        expect.raises(ValueError, lambda: None)
    assert "nothing was raised" in str(info.value)


def test_raises_reports_wrong_type_with_both_names():
    with pytest.raises(expect.ExpectationError) as info:
        expect.raises(ValueError, lambda: 1 / 0)
    text = str(info.value)
    assert "ValueError" in text
    assert "ZeroDivisionError" in text


def test_raises_match_reports_pattern_and_message():
    with pytest.raises(expect.ExpectationError) as info:
        expect.raises(ValueError, lambda: (_ for _ in ()).throw(ValueError("nope")), match="empty")
    text = str(info.value)
    assert "empty" in text
    assert "nope" in text


def test_raises_match_passes_when_substring_present():
    expect.raises(ValueError, lambda: (_ for _ in ()).throw(ValueError("empty document")), match="empty")


def test_contains_strings_lists_and_dicts():
    expect.contains("abcdef", "cd", "text")
    expect.contains([1, 2, 3], 2, "values")
    expect.contains({"a": 1}, "a", "mapping")


def test_contains_failure_names_the_path():
    with pytest.raises(expect.ExpectationError) as info:
        expect.contains(["a"], "b", "order.tags")
    assert info.value.path == "order.tags"
    assert "order.tags" in str(info.value)


def test_contains_does_not_confuse_substring_with_membership():
    with pytest.raises(expect.ExpectationError):
        expect.contains(["ab"], "a")
