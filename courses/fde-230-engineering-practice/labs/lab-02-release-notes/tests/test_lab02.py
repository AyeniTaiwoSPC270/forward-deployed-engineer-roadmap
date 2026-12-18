"""Hidden tests for FDE-230 Lab 2 — notes.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "notes.py"
sys.path.insert(0, str(LAB / "submission"))

from notes import build, InputError  # noqa: E402


def commit(hash, subject, body=""):
    return {"hash": hash, "subject": subject, "body": body}


def payload(*commits, previous="1.4.2"):
    return {"previous_version": previous, "commits": list(commits)}


def run(tmp_path, data):
    target = tmp_path / "commits.json"
    target.write_text(json.dumps(data), encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )


def test_feature_bumps_minor():
    report = build(payload(commit("a1", "feat(checkout): saved cards")))
    assert report["version"] == {"previous": "1.4.2", "next": "1.5.0", "bump": "minor"}


def test_fix_bumps_patch():
    report = build(payload(commit("a1", "fix: guard empty cart")))
    assert report["version"]["next"] == "1.4.3"
    assert report["version"]["bump"] == "patch"


def test_docs_only_bumps_patch():
    report = build(payload(commit("a1", "docs: explain rollback")))
    assert report["version"]["bump"] == "patch"


def test_breaking_bang_bumps_major():
    report = build(payload(commit("a1", "feat(api)!: drop v1 charges")))
    assert report["version"]["next"] == "2.0.0"
    assert report["version"]["bump"] == "major"


def test_breaking_change_footer_bumps_major():
    report = build(payload(commit("a1", "fix: rename field", "BREAKING CHANGE: client must send cents")))
    assert report["version"]["bump"] == "major"
    assert report["sections"]["breaking"][0]["hash"] == "a1"


def test_breaking_wins_over_feature():
    report = build(payload(commit("a1", "feat: new"), commit("b2", "fix!: remove old")))
    assert report["version"]["next"] == "2.0.0"


def test_minor_carry():
    report = build(payload(commit("a1", "feat: x"), previous="1.9.9"))
    assert report["version"]["next"] == "1.10.0"


def test_major_resets_minor_and_patch():
    report = build(payload(commit("a1", "feat!: x"), previous="3.7.9"))
    assert report["version"]["next"] == "4.0.0"


def test_patch_carry():
    report = build(payload(commit("a1", "fix: x"), previous="9.9.9"))
    assert report["version"]["next"] == "9.9.10"


def test_empty_commits_bump_patch():
    report = build(payload())
    assert report["version"]["next"] == "1.4.3"
    assert report["skipped"] == []
    assert report["changelog"] == "## 1.4.3\n"


def test_sections_keys_always_present_in_order():
    report = build(payload())
    assert list(report["sections"]) == [
        "breaking", "feat", "fix", "perf", "refactor",
        "docs", "test", "build", "ci", "chore", "revert",
    ]


def test_scope_and_hash_in_changelog():
    report = build(payload(commit("abc1234", "feat(checkout): saved cards")))
    assert "- **checkout**: saved cards (`abc1234`)" in report["changelog"]


def test_no_scope_has_no_bold_prefix():
    report = build(payload(commit("def5678", "fix: guard empty cart")))
    assert "- guard empty cart (`def5678`)" in report["changelog"]


def test_changelog_section_order():
    report = build(
        payload(
            commit("a1", "docs: readme"),
            commit("b2", "fix: bug"),
            commit("c3", "feat: thing"),
            commit("d4", "feat!: break"),
        )
    )
    text = report["changelog"]
    positions = [text.index(h) for h in ("### Breaking", "### Features", "### Bug fixes", "### Documentation")]
    assert positions == sorted(positions)


def test_empty_sections_omitted_from_changelog():
    report = build(payload(commit("a1", "fix: bug")))
    assert "### Features" not in report["changelog"]
    assert "### Bug fixes" in report["changelog"]


def test_changelog_starts_with_version_header():
    report = build(payload(commit("a1", "fix: bug")))
    assert report["changelog"].startswith("## 1.4.3\n")


def test_breaking_commit_not_repeated_in_type_section():
    report = build(payload(commit("a1", "feat(api)!: drop v1")))
    assert len(report["sections"]["breaking"]) == 1
    assert report["sections"]["feat"] == []


def test_unknown_type_is_skipped():
    report = build(payload(commit("a1", "wip: half done")))
    assert report["skipped"] == [
        {"hash": "a1", "subject": "wip: half done", "reason": "unknown type: wip"}
    ]
    assert report["version"]["bump"] == "patch"


def test_non_conventional_is_skipped():
    report = build(payload(commit("a1", "Update stuff")))
    assert report["skipped"][0]["reason"] == "not a conventional commit"


def test_skipped_not_in_changelog():
    report = build(payload(commit("a1", "wip: half")))
    assert "half" not in report["changelog"]


def test_entries_keep_input_order():
    report = build(payload(commit("a1", "fix: first"), commit("b2", "fix: second")))
    assert [e["hash"] for e in report["sections"]["fix"]] == ["a1", "b2"]


def test_description_with_colon_kept_whole():
    report = build(payload(commit("a1", "fix: guard: empty cart")))
    assert report["sections"]["fix"][0]["description"] == "guard: empty cart"


def test_bad_previous_version_raises():
    try:
        build(payload(commit("a1", "fix: x"), previous="1.4"))
    except InputError as exc:
        assert "previous_version" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_missing_hash_raises():
    try:
        build({"previous_version": "1.0.0", "commits": [{"subject": "fix: x"}]})
    except InputError as exc:
        assert "hash" in str(exc)
    else:
        raise AssertionError("expected InputError")


def test_cli_prints_report_and_exits_0(tmp_path):
    proc = run(tmp_path, payload(commit("a1", "feat: x")))
    assert proc.returncode == 0
    report = json.loads(proc.stdout)
    assert report["version"]["next"] == "1.5.0"


def test_cli_bad_json_exits_2(tmp_path):
    target = tmp_path / "commits.json"
    target.write_text("{not json", encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "invalid input" in proc.stderr


def test_cli_bad_version_exits_2(tmp_path):
    proc = run(tmp_path, payload(commit("a1", "fix: x"), previous="v1"))
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "invalid input" in proc.stderr


def test_cli_usage_exits_2(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "usage" in proc.stderr
