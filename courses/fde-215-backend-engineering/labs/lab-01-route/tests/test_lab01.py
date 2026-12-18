"""Hidden tests for FDE-215 Lab 1 — route.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "route.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/route.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def check(tmp_path, routes, method, path):
    payload = {"routes": routes, "request": {"method": method, "path": path}}
    target = tmp_path / "input.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    proc = run(target)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


R = [
    {"method": "GET", "path": "/tickets/me"},
    {"method": "GET", "path": "/tickets/{id:int}"},
    {"method": "PATCH", "path": "/tickets/{id:int}"},
    {"method": "GET", "path": "/tickets"},
    {"method": "POST", "path": "/tickets"},
]


def test_static_wins_by_registration_order(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/me") == {
        "status": 200, "route": 0, "params": {}}


def test_parameterised_route_captures(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/7") == {
        "status": 200, "route": 1, "params": {"id": "7"}}


def test_converter_rejects_non_digits(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/seven") == {"status": 404}


def test_int_converter_rejects_negative(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/-1") == {"status": 404}


def test_first_match_wins_not_most_specific(tmp_path):
    routes = [
        {"method": "GET", "path": "/tickets/{id}"},
        {"method": "GET", "path": "/tickets/me"},
    ]
    assert check(tmp_path, routes, "GET", "/tickets/me")["route"] == 0


def test_method_mismatch_is_405_with_allow(tmp_path):
    out = check(tmp_path, R, "DELETE", "/tickets/7")
    assert out == {"status": 405, "allow": ["GET", "PATCH"]}


def test_allow_is_sorted_and_unique(tmp_path):
    routes = [
        {"method": "PUT", "path": "/x"},
        {"method": "GET", "path": "/x"},
        {"method": "GET", "path": "/x"},
    ]
    assert check(tmp_path, routes, "POST", "/x") == {
        "status": 405, "allow": ["GET", "PUT"]}


def test_unknown_path_is_404(tmp_path):
    assert check(tmp_path, R, "GET", "/invoices") == {"status": 404}


def test_trailing_slash_does_not_match(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/") == {"status": 404}


def test_root_route(tmp_path):
    routes = [{"method": "GET", "path": "/"}]
    assert check(tmp_path, routes, "GET", "/") == {
        "status": 200, "route": 0, "params": {}}


def test_query_string_is_ignored_for_matching(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/7?expand=user")["route"] == 1


def test_method_is_case_insensitive(tmp_path):
    assert check(tmp_path, R, "get", "/tickets/7")["route"] == 1


def test_two_parameters_in_one_path(tmp_path):
    routes = [{"method": "GET", "path": "/teams/{team}/members/{member}"}]
    assert check(tmp_path, routes, "GET", "/teams/3/members/9")["params"] == {
        "team": "3", "member": "9"}


def test_length_mismatch_is_404(tmp_path):
    assert check(tmp_path, R, "GET", "/tickets/7/comments") == {"status": 404}


def test_empty_path_list_is_404_for_non_root(tmp_path):
    assert check(tmp_path, [{"method": "GET", "path": "/x"}], "GET", "/") == {
        "status": 404}


def test_405_beats_404_when_a_path_matches(tmp_path):
    routes = [{"method": "POST", "path": "/orders/{id:int}"}]
    assert check(tmp_path, routes, "GET", "/orders/4")["status"] == 405
    assert check(tmp_path, routes, "GET", "/orders/x")["status"] == 404


def test_usage_error_is_64(tmp_path):
    proc = run()
    assert proc.returncode == 64
    assert proc.stdout == ""


def test_bad_json_is_65(tmp_path):
    target = tmp_path / "bad.json"
    target.write_text("{not json", encoding="utf-8")
    assert run(target).returncode == 65


def test_missing_request_key_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text(json.dumps({"routes": R}), encoding="utf-8")
    assert run(target).returncode == 65


def test_path_without_leading_slash_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(
        {"routes": R, "request": {"method": "GET", "path": "tickets/7"}}),
        encoding="utf-8")
    assert run(target).returncode == 65


def test_unknown_converter_is_65(tmp_path):
    routes = [{"method": "GET", "path": "/x/{id:uuid}"}]
    target = tmp_path / "input.json"
    target.write_text(json.dumps(
        {"routes": routes, "request": {"method": "GET", "path": "/x/1"}}),
        encoding="utf-8")
    assert run(target).returncode == 65


def test_missing_file_is_65(tmp_path):
    assert run(tmp_path / "nope.json").returncode == 65
