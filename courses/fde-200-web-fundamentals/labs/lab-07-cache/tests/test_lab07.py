"""Hidden tests for FDE-200 Lab 7 — cache.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "cache.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/cache.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def result(path):
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def write(tmp_path, payload, name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_fresh_within_max_age(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=60", "age": 30}))
    assert out == {"fresh": True, "action": "use", "reason": "within max-age", "max_age": 60}


def test_stale_with_etag_revalidates(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=60", "age": 61, "has_etag": True}))
    assert out["action"] == "revalidate"
    assert out["fresh"] is False


def test_stale_without_etag_fetches(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=60", "age": 61}))
    assert out["action"] == "fetch"


def test_no_store_never_uses_the_cache(tmp_path):
    out = result(write(tmp_path, {"cache_control": "no-store", "age": 0}))
    assert out["action"] == "fetch"
    assert out["reason"] == "no-store"


def test_no_cache_revalidates(tmp_path):
    out = result(write(tmp_path, {"cache_control": "no-cache", "age": 0, "has_etag": True}))
    assert out["action"] == "revalidate"


def test_no_cache_without_validator_fetches(tmp_path):
    out = result(write(tmp_path, {"cache_control": "no-cache", "age": 0}))
    assert out["action"] == "fetch"


def test_no_store_beats_max_age(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=600, no-store", "age": 1}))
    assert out["action"] == "fetch"


def test_directives_are_case_insensitive(tmp_path):
    out = result(write(tmp_path, {"cache_control": "Max-Age=60, No-Cache", "age": 10,
                                  "has_etag": True}))
    assert out["action"] == "revalidate"


def test_quoted_max_age(tmp_path):
    out = result(write(tmp_path, {"cache_control": 'max-age="120"', "age": 100}))
    assert out["fresh"] is True
    assert out["max_age"] == 120


def test_no_directives_fetches(tmp_path):
    out = result(write(tmp_path, {"cache_control": "", "age": 0}))
    assert out["action"] == "fetch"
    assert out["max_age"] is None


def test_request_reload_forces_fetch(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=600", "age": 0,
                                  "request_cache": "reload"}))
    assert out["action"] == "fetch"


def test_request_force_cache_uses_the_store(tmp_path):
    out = result(write(tmp_path, {"cache_control": "no-store", "age": 0,
                                  "request_cache": "force-cache"}))
    assert out["action"] == "use"


def test_age_equal_to_max_age_is_stale(tmp_path):
    out = result(write(tmp_path, {"cache_control": "max-age=60", "age": 60}))
    assert out["action"] == "fetch"


def test_negative_age_is_65(tmp_path):
    path = write(tmp_path, {"cache_control": "max-age=60", "age": -1})
    assert run(path).returncode == 65


def test_non_integer_age_is_65(tmp_path):
    path = write(tmp_path, {"cache_control": "max-age=60", "age": "30"})
    assert run(path).returncode == 65


def test_bad_max_age_is_65(tmp_path):
    path = write(tmp_path, {"cache_control": "max-age=soon", "age": 0})
    assert run(path).returncode == 65


def test_bad_request_cache_is_65(tmp_path):
    path = write(tmp_path, {"cache_control": "max-age=60", "request_cache": "sometimes"})
    assert run(path).returncode == 65


def test_usage_is_64():
    assert run().returncode == 64
