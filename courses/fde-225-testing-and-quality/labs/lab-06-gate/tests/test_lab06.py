"""Hidden tests for FDE-225 Lab 6 — gate.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "gate.py"

GREEN = {
    "tests": {"passed": 118, "failed": 0},
    "coverage": {"changed_lines": 40, "covered": 34},
    "mutation": {"killed": 8, "total": 10},
    "flake": {"runs": 500, "flaky": 3},
}


def run(tmp_path, payload):
    target = tmp_path / "results.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def gate(tmp_path, **changes):
    payload = json.loads(json.dumps(GREEN))
    payload.update(changes)
    proc = run(tmp_path, payload)
    assert proc.returncode in (0, 1), proc.stderr
    return json.loads(proc.stdout)


def by_name(report):
    return {check["name"]: check for check in report["checks"]}


def test_green_input_passes(tmp_path):
    proc = run(tmp_path, GREEN)
    assert proc.returncode == 0
    report = json.loads(proc.stdout)
    assert report["status"] == "pass"
    assert report["exit"] == 0
    assert all(c["ok"] for c in report["checks"])


def test_checks_are_in_fixed_order(tmp_path):
    report = gate(tmp_path)
    assert [c["name"] for c in report["checks"]] == ["tests", "coverage", "mutation", "flake"]


def test_failed_test_fails_the_gate(tmp_path):
    report = gate(tmp_path, tests={"passed": 100, "failed": 2})
    check = by_name(report)["tests"]
    assert check["ok"] is False
    assert check["value"] == 2
    assert check["threshold"] == 0
    assert "2 failed test(s), limit 0" == check["detail"]
    assert report["exit"] == 1


def test_coverage_just_below_threshold_fails(tmp_path):
    report = gate(tmp_path, coverage={"changed_lines": 40, "covered": 31})
    check = by_name(report)["coverage"]
    assert check["value"] == 0.775
    assert check["ok"] is False


def test_coverage_at_threshold_passes(tmp_path):
    report = gate(tmp_path, coverage={"changed_lines": 40, "covered": 32})
    check = by_name(report)["coverage"]
    assert check["value"] == 0.8
    assert check["ok"] is True


def test_mutation_below_threshold_fails_with_detail(tmp_path):
    report = gate(tmp_path, mutation={"killed": 5, "total": 10})
    check = by_name(report)["mutation"]
    assert check["ok"] is False
    assert check["detail"] == "5/10 mutants killed"
    assert check["value"] == 0.5


def test_flake_above_threshold_fails(tmp_path):
    report = gate(tmp_path, flake={"runs": 100, "flaky": 5})
    check = by_name(report)["flake"]
    assert check["ok"] is False
    assert check["value"] == 0.05
    assert check["detail"] == "5 flaky of 100 runs"


def test_flake_at_threshold_passes(tmp_path):
    report = gate(tmp_path, flake={"runs": 100, "flaky": 2})
    assert by_name(report)["flake"]["ok"] is True


def test_one_failure_fails_the_whole_gate(tmp_path):
    report = gate(tmp_path, flake={"runs": 100, "flaky": 50})
    assert report["status"] == "fail"
    assert report["exit"] == 1
    assert sum(1 for c in report["checks"] if c["ok"]) == 3


def test_zero_denominators_fail_as_no_data(tmp_path):
    payload = {
        "tests": {"passed": 1, "failed": 0},
        "coverage": {"changed_lines": 0, "covered": 0},
        "mutation": {"killed": 0, "total": 0},
        "flake": {"runs": 0, "flaky": 0},
    }
    report = json.loads(run(tmp_path, payload).stdout)
    checks = by_name(report)
    for name in ("coverage", "mutation", "flake"):
        assert checks[name]["value"] is None
        assert checks[name]["ok"] is False
        assert checks[name]["detail"].startswith("no data")
    assert report["status"] == "fail"


def test_policy_override_can_tighten(tmp_path):
    payload = json.loads(json.dumps(GREEN))
    payload["policy"] = {"min_changed_coverage": 0.95}
    report = json.loads(run(tmp_path, payload).stdout)
    assert by_name(report)["coverage"]["ok"] is False


def test_policy_override_can_relax(tmp_path):
    payload = json.loads(json.dumps(GREEN))
    payload["tests"] = {"passed": 1, "failed": 2}
    payload["policy"] = {"max_failed_tests": 3}
    report = json.loads(run(tmp_path, payload).stdout)
    assert by_name(report)["tests"]["ok"] is True
    assert report["status"] == "pass"


@pytest.mark.parametrize("bad", [
    {"tests": {"passed": 1, "failed": 0}},
    {"tests": {"passed": 1, "failed": -1}},
    {"tests": {"passed": 1, "failed": "0"}},
    {"tests": {"passed": 1, "failed": 0}, "coverage": {"changed_lines": 1, "covered": 0},
     "mutation": {"killed": 0, "total": 1}, "flake": {"runs": 1, "flaky": 0},
     "policy": {"nonsense": 1}},
])
def test_invalid_input_exits_two(tmp_path, bad):
    proc = run(tmp_path, bad)
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert proc.stderr.startswith("invalid input:")


def test_missing_file_exits_two(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path / "nope.json")],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )
    assert proc.returncode == 2
    assert proc.stderr.startswith("invalid input:")


def test_output_keys_are_sorted(tmp_path):
    text = run(tmp_path, GREEN).stdout
    assert text.index('"checks"') < text.index('"exit"') < text.index('"status"')


def test_extra_top_level_keys_are_ignored(tmp_path):
    payload = json.loads(json.dumps(GREEN))
    payload["comment"] = "from CI"
    proc = run(tmp_path, payload)
    assert proc.returncode == 0
