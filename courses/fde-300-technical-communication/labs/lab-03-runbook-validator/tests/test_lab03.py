import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import runbook  # noqa: E402

GOOD = """# Restart the worker

## Purpose and trigger

Fires when the queue depth alert pages.

## Pre-check

1. Run `kubectl get pods` and confirm the worker is running.

## Procedure

1. Run `kubectl rollout restart deploy/worker`. Expected: `deployment.apps/worker restarted`.
2. Run `kubectl rollout status deploy/worker`. Expected: "successfully rolled out".

## Verification

1. Run `kubectl logs deploy/worker --tail=20`. Expected: no ERROR lines.

## Rollback

1. Run `kubectl rollout undo deploy/worker`. Expected: previous revision is active.

## Escalation

Page the platform lead if the rollout does not complete in 10 minutes.
"""


def test_headings():
    assert (2, "Procedure") in runbook.headings(GOOD)


def test_sections():
    assert "rollback" in runbook.sections(GOOD)


def test_steps_extracted():
    found = runbook.steps(GOOD)
    assert len(found) == 2
    assert found[0]["number"] == 1
    assert "rollout restart" in found[0]["text"]


def test_steps_only_from_procedure_section():
    md = "## Procedure\n1. Run `a`.\n## Verification\n1. Run `b`.\n"
    assert len(runbook.steps(md)) == 1


def test_steps_accepts_paren_numbering():
    md = "## Steps\n1) Run `a`. Expected: ok.\n"
    assert runbook.steps(md)[0]["number"] == 1


def test_placeholders():
    assert runbook.placeholders("Set <CLIENT_ID> and <REGION>.") == ["CLIENT_ID", "REGION"]


def test_missing_sections_good():
    assert runbook.missing_sections(GOOD) == []


def test_missing_sections_reports():
    missing = runbook.missing_sections("# Thing\n\n## Procedure\n1. Run `x`.\n")
    assert "rollback" in missing
    assert "escalation" in missing


def test_check_good_runbook():
    result = runbook.check(GOOD)
    assert result["ok"] is True
    assert result["problems"] == []


def test_check_flags_missing_sections():
    result = runbook.check("# Thing\n\n## Procedure\n1. Run `x`. Expected: y.\n")
    assert "missing_sections" in result["problems"]


def test_check_flags_placeholder():
    md = GOOD.replace("deploy/worker", "deploy/<WORKER>")
    assert "placeholders" in runbook.check(md)["problems"]


def test_check_flags_step_without_expected_output():
    md = "## Procedure\n1. Run `make deploy`.\n"
    assert "no_expected_output:1" in runbook.check(md)["problems"]


def test_check_flags_multi_action():
    md = "## Procedure\n1. Run `make build` and `make deploy`. Expected: ok.\n"
    assert "multi_action:1" in runbook.check(md)["problems"]


def test_check_flags_unmarked_destructive():
    md = "## Procedure\n1. Run `psql -c 'drop table jobs'`. Expected: table dropped.\n"
    assert "unmarked_destructive:1" in runbook.check(md)["problems"]


def test_check_accepts_marked_destructive():
    md = "## Procedure\n1. Run `psql -c 'drop table jobs'` — irreversible. Expected: table dropped.\n"
    assert not any(p.startswith("unmarked_destructive") for p in runbook.check(md)["problems"])


def test_check_counts_steps():
    assert runbook.check(GOOD)["steps"] == 2


def test_check_rejects_non_string():
    with pytest.raises(ValueError):
        runbook.check(None)
