"""Hidden tests for FDE-210 Lab 1 — render.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "render.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/render.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def render(tmp_path, element, components=None):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": element, "components": components or {}}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)["html"]


def el(tag, props=None, children=None):
    out = {"type": tag}
    if props is not None:
        out["props"] = props
    if children is not None:
        out["children"] = children
    return out


def test_empty_div(tmp_path):
    assert render(tmp_path, el("div")) == "<div></div>"


def test_text_child_is_escaped(tmp_path):
    assert render(tmp_path, el("p", None, ["a < b & c"])) == "<p>a &lt; b &amp; c</p>"


def test_nested_elements(tmp_path):
    tree = el("ul", None, [el("li", None, ["one"]), el("li", None, ["two"])])
    assert render(tmp_path, tree) == "<ul><li>one</li><li>two</li></ul>"


def test_numbers_render_as_text(tmp_path):
    assert render(tmp_path, el("span", None, [3, 1.5])) == "<span>31.5</span>"


def test_null_and_false_children_are_skipped(tmp_path):
    assert render(tmp_path, el("p", None, [None, False, "x"])) == "<p>x</p>"


def test_boolean_attribute_renders_bare(tmp_path):
    assert render(tmp_path, el("input", {"disabled": True, "type": "text"})) in (
        '<input disabled type="text">', '<input type="text" disabled>')


def test_false_and_null_attributes_are_omitted(tmp_path):
    assert render(tmp_path, el("input", {"disabled": False, "value": None})) == "<input>"


def test_class_name_becomes_class(tmp_path):
    assert render(tmp_path, el("div", {"className": "card"})) == '<div class="card"></div>'


def test_html_for_becomes_for(tmp_path):
    assert render(tmp_path, el("label", {"htmlFor": "email"})) == '<label for="email"></label>'


def test_attribute_quotes_are_escaped(tmp_path):
    assert render(tmp_path, el("div", {"title": 'a "b"'})) == '<div title="a &quot;b&quot;"></div>'


def test_void_element_has_no_closing_tag(tmp_path):
    assert render(tmp_path, el("br")) == "<br>"


def test_void_element_with_children_is_an_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": el("br", None, ["x"])}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "void" in proc.stderr


def test_component_is_expanded_with_props(tmp_path):
    components = {"Card": el("section", {"className": "card", "title": {"$ref": "heading"}},
                            [el("h2", None, [{"$ref": "heading"}]), el("div", None, [{"$ref": "children"}])])}
    tree = {"type": {"component": "Card"}, "props": {"heading": "Total"}, "children": ["42"]}
    assert render(tmp_path, tree, components) == (
        '<section class="card" title="Total"><h2>Total</h2><div>42</div></section>')


def test_component_can_return_a_child_list(tmp_path):
    components = {"Slot": {"$ref": "children"}}
    tree = {"type": {"component": "Slot"}, "children": [el("b", None, ["x"]), "y"]}
    assert render(tmp_path, tree, components) == "<b>x</b>y"


def test_component_without_children_renders_empty_body(tmp_path):
    components = {"Box": el("div", None, [{"$ref": "children"}])}
    tree = {"type": {"component": "Box"}}
    assert render(tmp_path, tree, components) == "<div></div>"


def test_unknown_component_is_an_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": {"type": {"component": "Nope"}}}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "Nope" in proc.stderr


def test_unknown_ref_is_an_error(tmp_path):
    components = {"Card": el("div", None, [{"$ref": "missing"}])}
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": {"type": {"component": "Card"}},
                                "components": components}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "missing" in proc.stderr


def test_children_prop_is_rejected(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": el("div", {"children": "x"})}), encoding="utf-8")
    assert run(path).returncode == 65


def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_invalid_json_exits_65(tmp_path):
    path = tmp_path / "input.json"
    path.write_text("{nope", encoding="utf-8")
    assert run(path).returncode == 65


def test_boolean_child_is_an_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"element": el("p", None, [True])}), encoding="utf-8")
    assert run(path).returncode == 65
