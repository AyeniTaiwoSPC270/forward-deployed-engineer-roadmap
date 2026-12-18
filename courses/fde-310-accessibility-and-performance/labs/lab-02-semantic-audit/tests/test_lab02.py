import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import semantics  # noqa: E402

GOOD = """
<main>
  <h1>Checkout</h1>
  <h2>Payment</h2>
  <img src="card.png" alt="Accepted cards">
  <label for="email">Email</label>
  <input id="email" type="email">
  <button>Pay now</button>
</main>
"""


def test_headings_extracted():
    assert semantics.headings(GOOD) == [
        {"level": 1, "text": "Checkout"},
        {"level": 2, "text": "Payment"},
    ]


def test_headings_ignore_inline_markup_text():
    found = semantics.headings("<h1>Hello <em>world</em></h1>")
    assert found[0]["text"] == "Hello world"


def test_images_report_alt():
    assert semantics.images(GOOD) == [{"src": "card.png", "alt": "Accepted cards"}]


def test_image_without_alt_is_none():
    assert semantics.images('<img src="x.png">')[0]["alt"] is None


def test_buttons_text_and_aria():
    found = semantics.buttons('<button aria-label="Close">×</button><button>Save</button>')
    assert found[0]["aria_label"] == "Close"
    assert found[1]["text"] == "Save"


def test_inputs_labelled_by_for():
    found = semantics.inputs(GOOD)
    assert found[0]["labelled"] is True


def test_inputs_aria_label_counts():
    found = semantics.inputs('<input aria-label="Search">')
    assert found[0]["labelled"] is True


def test_inputs_unlabelled():
    found = semantics.inputs('<input placeholder="Email">')
    assert found[0]["labelled"] is False


def test_hidden_inputs_need_no_label():
    found = semantics.inputs('<input type="hidden" name="token">')
    assert found[0]["labelled"] is True


def test_audit_good_page():
    result = semantics.audit(GOOD)
    assert result["ok"] is True
    assert result["problems"] == []


def test_audit_no_h1():
    assert "no_h1" in semantics.audit("<h2>Title</h2>")["problems"]


def test_audit_multiple_h1():
    assert "multiple_h1" in semantics.audit("<h1>A</h1><h1>B</h1>")["problems"]


def test_audit_heading_skip():
    problems = semantics.audit("<h1>A</h1><h3>C</h3>")["problems"]
    assert "heading_skip:1->3" in problems


def test_audit_missing_alt():
    assert "image_missing_alt" in semantics.audit('<h1>A</h1><img src="x">')["problems"]


def test_audit_button_without_name():
    assert "button_missing_name" in semantics.audit("<h1>A</h1><button></button>")["problems"]


def test_audit_input_without_label():
    assert "input_missing_label" in semantics.audit('<h1>A</h1><input id="x">')["problems"]


def test_audit_div_button():
    assert "div_button" in semantics.audit('<h1>A</h1><div onclick="go()">Go</div>')["problems"]


def test_audit_counts():
    result = semantics.audit(GOOD)
    assert result["headings"] == 2
    assert result["images"] == 1
    assert result["buttons"] == 1
    assert result["inputs"] == 1


def test_audit_rejects_non_string():
    with pytest.raises(ValueError):
        semantics.audit(None)
