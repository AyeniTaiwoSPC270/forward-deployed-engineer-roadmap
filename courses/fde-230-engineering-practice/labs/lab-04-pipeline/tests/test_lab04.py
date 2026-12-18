"""Hidden tests for FDE-230 Lab 4 — plan.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "plan.py"
sys.path.insert(0, str(LAB / "submission"))

from plan import plan, InputError  # noqa: E402


def job(name, minutes=1, needs=None):
    return {"name": name, "minutes": minutes, "needs": needs or []}


def payload(*jobs, budget=10):
    return {"budget_minutes": budget, "jobs": list(jobs)}


def run(tmp_path, data):
    target = tmp_path / "pipeline.json"
    target.write_text(json.dumps(data), encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )


def test_linear_pipeline():
    report = plan(payload(job("lint", 1), job("test", 4, ["lint"]), job("deploy", 2, ["test"])))
    assert report["order"] == ["lint", "test", "deploy"]
    assert report["stages"] == [["lint"], ["test"], ["deploy"]]
    assert report["minutes"] == 7
    assert report["critical_path"] == ["lint", "test", "deploy"]
    assert report["status"] == "ok"
    assert report["exit"] == 0


def test_parallel_jobs_share_a_stage():
    report = plan(payload(job("lint", 1), job("types", 1), job("test", 2, ["lint", "types"])))
    assert report["order"] == ["lint", "types", "test"]
    assert report["stages"] == [["lint", "types"], ["test"]]
    assert report["minutes"] == 3


def test_alphabetical_ordering_of_ready_jobs():
    report = plan(payload(job("zeta", 1), job("alpha", 1), job("mike", 1)))
    assert report["order"] == ["alpha", "mike", "zeta"]
    assert report["stages"] == [["alpha", "mike", "zeta"]]


def test_longest_path_sets_the_minutes():
    # fast branch: 1 minute; slow branch: 9 minutes
    report = plan(
        payload(
            job("start", 0),
            job("fast", 1, ["start"]),
            job("slow", 9, ["start"]),
            job("join", 1, ["fast", "slow"]),
            budget=20,
        )
    )
    assert report["minutes"] == 10
    assert report["critical_path"] == ["start", "slow", "join"]


def test_critical_path_tie_breaks_lexicographically():
    report = plan(
        payload(job("a", 3), job("b", 3), budget=20)
    )
    assert report["minutes"] == 3
    assert report["critical_path"] == ["a"]


def test_critical_path_not_just_the_last_stage():
    report = plan(
        payload(
            job("a", 5),
            job("b", 1, ["a"]),
            job("c", 1),
            budget=20,
        )
    )
    assert report["critical_path"] == ["a", "b"]
    assert report["minutes"] == 6


def test_empty_pipeline():
    report = plan(payload())
    assert report["order"] == []
    assert report["stages"] == []
    assert report["critical_path"] == []
    assert report["minutes"] == 0
    assert report["within_budget"] is True


def test_exact_budget_is_within():
    report = plan(payload(job("test", 10), budget=10))
    assert report["within_budget"] is True
    assert report["status"] == "ok"


def test_over_budget_reports_and_exits_1():
    report = plan(payload(job("test", 11), budget=10))
    assert report["within_budget"] is False
    assert report["status"] == "over_budget"
    assert report["exit"] == 1


def test_zero_minute_jobs_are_allowed():
    report = plan(payload(job("noop", 0), job("test", 1, ["noop"])))
    assert report["minutes"] == 1
    assert report["stages"] == [["noop"], ["test"]]


def test_unknown_dependency_raises():
    try:
        plan(payload(job("test", 1, ["missing"])))
    except InputError as exc:
        assert "unknown dependency" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_self_dependency_is_a_cycle():
    try:
        plan(payload(job("test", 1, ["test"])))
    except InputError as exc:
        assert "cycle" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_cycle_detected():
    try:
        plan(payload(job("a", 1, ["b"]), job("b", 1, ["a"])))
    except InputError as exc:
        assert "cycle" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_duplicate_name_raises():
    try:
        plan(payload(job("test", 1), job("test", 2)))
    except InputError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_negative_minutes_raises():
    try:
        plan(payload(job("test", -1)))
    except InputError as exc:
        assert "minutes" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_boolean_minutes_rejected():
    try:
        plan(payload(job("test", True)))
    except InputError as exc:
        assert "minutes" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_missing_budget_raises():
    try:
        plan({"jobs": []})
    except InputError as exc:
        assert "budget_minutes" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_missing_name_raises():
    try:
        plan({"budget_minutes": 5, "jobs": [{"minutes": 1}]})
    except InputError as exc:
        assert "name" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_report_shape():
    report = plan(payload())
    assert set(report) == {
        "order", "stages", "critical_path", "minutes",
        "budget_minutes", "within_budget", "status", "exit",
    }


def test_diamond_stages():
    report = plan(
        payload(
            job("lint", 1),
            job("unit", 2, ["lint"]),
            job("integration", 2, ["lint"]),
            job("e2e", 1, ["unit", "integration"]),
            budget=20,
        )
    )
    assert report["stages"] == [["lint"], ["integration", "unit"], ["e2e"]]


def test_cli_ok_exits_0(tmp_path):
    proc = run(tmp_path, payload(job("test", 1)))
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["status"] == "ok"


def test_cli_over_budget_exits_1(tmp_path):
    proc = run(tmp_path, payload(job("test", 100), budget=10))
    assert proc.returncode == 1
    assert json.loads(proc.stdout)["status"] == "over_budget"


def test_cli_cycle_exits_2(tmp_path):
    proc = run(tmp_path, payload(job("a", 1, ["b"]), job("b", 1, ["a"])))
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "cycle" in proc.stderr


def test_cli_bad_json_exits_2(tmp_path):
    target = tmp_path / "pipeline.json"
    target.write_text("[", encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "invalid input" in proc.stderr


def test_cli_usage_exits_2(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "usage" in proc.stderr
