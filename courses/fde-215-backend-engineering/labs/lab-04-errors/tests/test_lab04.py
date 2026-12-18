"""Hidden tests for FDE-215 Lab 4 — errors.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "errors.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/errors.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def payload(raised, exceptions=None, handlers=None):
    return {
        "exceptions": exceptions if exceptions is not None else [
            {"name": "AppError", "bases": []},
            {"name": "NotFound", "bases": ["AppError"]},
            {"name": "Conflict", "bases": ["AppError"]},
        ],
        "handlers": handlers if handlers is not None else [
            {"exception": "AppError", "status": 400, "detail": "Bad request"},
            {"exception": "NotFound", "status": 404, "detail": "Not found"},
        ],
        "raised": raised,
    }


def respond(tmp_path, body):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(body), encoding="utf-8")
    proc = run(target)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def status_of(tmp_path, body):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(body), encoding="utf-8")
    return run(target)


def test_exact_handler_wins(tmp_path):
    out = respond(tmp_path, payload({"exception": "NotFound", "message": "no"}))
    assert out["status"] == 404
    assert out["detail"] == "Not found"
    assert out["handler"] == "NotFound"


def test_nearest_ancestor_handler_is_used(tmp_path):
    out = respond(tmp_path, payload({"exception": "Conflict", "message": "x"}))
    assert out["status"] == 400
    assert out["handler"] == "AppError"


def test_parent_beats_grandparent(tmp_path):
    exceptions = [
        {"name": "Base", "bases": []},
        {"name": "Middle", "bases": ["Base"]},
        {"name": "Leaf", "bases": ["Middle"]},
    ]
    handlers = [
        {"exception": "Base", "status": 500, "detail": "base"},
        {"exception": "Middle", "status": 409, "detail": "middle"},
    ]
    out = respond(tmp_path, payload({"exception": "Leaf"},
                                    exceptions, handlers))
    assert out["status"] == 409


def test_sibling_handler_is_not_used(tmp_path):
    out = respond(tmp_path, payload({"exception": "Conflict"},
                                    handlers=[{"exception": "NotFound",
                                               "status": 404, "detail": "nf"}]))
    assert out["status"] == 500
    assert out["handler"] is None


def test_unhandled_exception_is_generic_500(tmp_path):
    out = respond(tmp_path, payload(
        {"exception": "Conflict", "message": "secret db password"},
        handlers=[{"exception": "NotFound", "status": 404, "detail": "nf"}]))
    assert out["status"] == 500
    assert out["detail"] == "Internal Server Error"
    assert "secret" not in json.dumps(out)


def test_unknown_exception_class_is_generic_500(tmp_path):
    out = respond(tmp_path, payload({"exception": "Mystery", "message": "boom"}))
    assert out == {"status": 500, "detail": "Internal Server Error",
                   "headers": {"Content-Type": "application/json"},
                   "handler": None}


def test_success_always_sets_content_type(tmp_path):
    out = respond(tmp_path, payload({"exception": "NotFound"}))
    assert out["headers"]["Content-Type"] == "application/json"


def test_401_gets_a_challenge_header(tmp_path):
    handlers = [{"exception": "AppError", "status": 401, "detail": "auth"}]
    out = respond(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert out["headers"]["WWW-Authenticate"] == "Bearer"


def test_handler_can_override_the_challenge(tmp_path):
    handlers = [{"exception": "AppError", "status": 401, "detail": "auth",
                 "headers": {"WWW-Authenticate": 'Basic realm="api"'}}]
    out = respond(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert out["headers"]["WWW-Authenticate"] == 'Basic realm="api"'


def test_429_sets_retry_after(tmp_path):
    handlers = [{"exception": "AppError", "status": 429, "detail": "slow down"}]
    out = respond(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert out["headers"]["Retry-After"] == "1"


def test_other_statuses_add_no_extra_headers(tmp_path):
    out = respond(tmp_path, payload({"exception": "NotFound"}))
    assert out["headers"] == {"Content-Type": "application/json"}


def test_405_without_allow_is_a_bad_handler(tmp_path):
    handlers = [{"exception": "AppError", "status": 405, "detail": "no"}]
    proc = status_of(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_405_with_allow_is_fine(tmp_path):
    handlers = [{"exception": "AppError", "status": 405, "detail": "no",
                 "headers": {"Allow": "GET, POST"}}]
    out = respond(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert out["headers"]["Allow"] == "GET, POST"


def test_custom_headers_are_kept(tmp_path):
    handlers = [{"exception": "AppError", "status": 400, "detail": "bad",
                 "headers": {"X-Trace": "abc"}}]
    out = respond(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert out["headers"] == {"Content-Type": "application/json", "X-Trace": "abc"}


def test_static_detail_wins_over_the_message(tmp_path):
    out = respond(tmp_path, payload({"exception": "NotFound", "message": "ticket 7"}))
    assert out["detail"] == "Not found"


def test_use_message_passes_the_exception_text(tmp_path):
    handlers = [{"exception": "NotFound", "status": 404, "use_message": True}]
    out = respond(tmp_path, payload({"exception": "NotFound", "message": "ticket 7 missing"},
                                    handlers=handlers))
    assert out["detail"] == "ticket 7 missing"


def test_default_detail_is_generic(tmp_path):
    handlers = [{"exception": "AppError", "status": 400}]
    out = respond(tmp_path, payload({"exception": "AppError", "message": "leak me"},
                                    handlers=handlers))
    assert out["detail"] == "Error"
    assert "leak" not in json.dumps(out)


def test_leftmost_base_wins_under_multiple_inheritance(tmp_path):
    exceptions = [
        {"name": "Left", "bases": []},
        {"name": "Right", "bases": []},
        {"name": "Both", "bases": ["Left", "Right"]},
    ]
    handlers = [
        {"exception": "Right", "status": 409, "detail": "right"},
        {"exception": "Left", "status": 422, "detail": "left"},
    ]
    out = respond(tmp_path, payload({"exception": "Both"}, exceptions, handlers))
    assert out["handler"] == "Left"
    assert out["status"] == 422


def test_exact_class_beats_both_bases(tmp_path):
    exceptions = [
        {"name": "Left", "bases": []},
        {"name": "Right", "bases": []},
        {"name": "Both", "bases": ["Left", "Right"]},
    ]
    handlers = [
        {"exception": "Left", "status": 422, "detail": "left"},
        {"exception": "Both", "status": 418, "detail": "both"},
    ]
    out = respond(tmp_path, payload({"exception": "Both"}, exceptions, handlers))
    assert out["status"] == 418


def test_diamond_inheritance_resolves(tmp_path):
    exceptions = [
        {"name": "Base", "bases": []},
        {"name": "A", "bases": ["Base"]},
        {"name": "B", "bases": ["Base"]},
        {"name": "C", "bases": ["A", "B"]},
    ]
    handlers = [{"exception": "Base", "status": 400, "detail": "base"}]
    out = respond(tmp_path, payload({"exception": "C"}, exceptions, handlers))
    assert out["status"] == 400
    assert out["handler"] == "Base"


def test_duplicate_handler_is_65(tmp_path):
    handlers = [
        {"exception": "AppError", "status": 400, "detail": "a"},
        {"exception": "AppError", "status": 409, "detail": "b"},
    ]
    proc = status_of(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert proc.returncode == 65


def test_handler_for_unknown_class_is_65(tmp_path):
    handlers = [{"exception": "Ghost", "status": 400, "detail": "x"}]
    proc = status_of(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
    assert proc.returncode == 65


def test_inheritance_cycle_is_65(tmp_path):
    exceptions = [
        {"name": "A", "bases": ["B"]},
        {"name": "B", "bases": ["A"]},
    ]
    proc = status_of(tmp_path, payload({"exception": "A"}, exceptions, []))
    assert proc.returncode == 65


def test_unknown_base_is_65(tmp_path):
    exceptions = [{"name": "A", "bases": ["Missing"]}]
    proc = status_of(tmp_path, payload({"exception": "A"}, exceptions, []))
    assert proc.returncode == 65


def test_status_must_be_a_real_http_code(tmp_path):
    for bad in (700, 99, "404", True):
        handlers = [{"exception": "AppError", "status": bad, "detail": "x"}]
        proc = status_of(tmp_path, payload({"exception": "AppError"}, handlers=handlers))
        assert proc.returncode == 65, bad


def test_usage_error_is_64():
    assert run().returncode == 64


def test_bad_json_is_65(tmp_path):
    target = tmp_path / "input.json"
    target.write_text("nope", encoding="utf-8")
    assert run(target).returncode == 65
