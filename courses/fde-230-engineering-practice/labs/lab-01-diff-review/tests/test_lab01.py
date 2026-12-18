"""Hidden tests for FDE-230 Lab 1 — review.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "review.py"
sys.path.insert(0, str(LAB / "submission"))

from review import review  # noqa: E402


def make(path, lines, start=1):
    body = "\n".join("+" + line for line in lines)
    return (
        f"diff --git a/{path} b/{path}\n"
        f"--- a/{path}\n"
        f"+++ b/{path}\n"
        f"@@ -{start},0 +{start},{len(lines)} @@\n"
        f"{body}\n"
    )


def clean():
    return make("src/app.py", ["x = 1"]) + make("tests/test_app.py", ["def test_x(): pass"])


def run(tmp_path, text):
    target = tmp_path / "change.diff"
    target.write_text(text, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )


def codes(report):
    return [f["code"] for f in report["findings"]]


def test_clean_diff_passes():
    report = review(clean())
    assert report["findings"] == []
    assert report["status"] == "clean"
    assert report["exit"] == 0


def test_output_shape():
    report = review(clean())
    assert set(report) == {"summary", "findings", "status", "exit"}
    assert set(report["summary"]) == {"files", "added", "removed", "blocking"}


def test_summary_counts():
    text = (
        "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n"
        "@@ -1,2 +1,3 @@\n keep\n-drop\n+add\n+add2\n"
    )
    report = review(text)
    assert report["summary"]["added"] == 2
    assert report["summary"]["removed"] == 1
    assert report["summary"]["files"] == 1


def test_password_literal_is_blocking():
    report = review(make("src/db.py", ['password = "hunter2hunter2"']))
    assert "secret" in codes(report)
    assert report["status"] == "blocked"
    finding = next(f for f in report["findings"] if f["code"] == "secret")
    assert finding["severity"] == "blocking"
    assert finding["file"] == "src/db.py"
    assert finding["line"] == 1


def test_aws_key_is_blocking():
    report = review(make("deploy.sh", ["export AWS_KEY=AKIAIOSFODNN7EXAMPLE"]))
    assert "secret" in codes(report)


def test_private_key_block_is_blocking():
    report = review(make("keys.py", ["KEY = '''-----BEGIN RSA PRIVATE KEY-----'''"]))
    assert "secret" in codes(report)


def test_secret_in_deleted_line_is_ignored():
    text = (
        "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n"
        "@@ -1,1 +1,1 @@\n-password = \"hunter2hunter2\"\n+safe = 1\n"
    )
    report = review(text)
    assert "secret" not in codes(report)


def test_debug_print_is_blocking():
    report = review(make("src/app.py", ['print("here")']))
    assert "debug_output" in codes(report)
    assert report["status"] == "blocked"


def test_console_log_is_blocking():
    report = review(make("web/app.js", ["console.log('debug', value)"]))
    assert "debug_output" in codes(report)


def test_breakpoint_is_blocking():
    report = review(make("src/app.py", ["breakpoint()"]))
    assert "debug_output" in codes(report)


def test_todo_is_a_nit_and_does_not_block():
    report = review(make("src/app.py", ["# TODO: handle refunds"]))
    finding = next(f for f in report["findings"] if f["code"] == "todo")
    assert finding["severity"] == "nit"
    assert report["status"] == "clean"
    assert report["exit"] == 0


def test_broad_except_warns():
    report = review(make("src/app.py", ["    except Exception:", "        pass"]))
    assert "broad_except" in codes(report)
    assert report["status"] == "clean"


def test_specific_except_is_not_flagged():
    report = review(make("src/app.py", ["    except ValueError:"]))
    assert "broad_except" not in codes(report)


def test_missing_tests_warns():
    report = review(make("src/pricing.py", ["def total(): return 0"]))
    finding = next(f for f in report["findings"] if f["code"] == "missing_tests")
    assert finding["severity"] == "warning"
    assert finding["file"] == "-"
    assert finding["line"] == 0
    assert report["exit"] == 0


def test_change_with_tests_does_not_warn():
    text = make("src/pricing.py", ["def total(): return 0"]) + make(
        "tests/test_pricing.py", ["def test_total(): assert total() == 0"]
    )
    assert "missing_tests" not in codes(review(text))


def test_non_python_change_does_not_warn_about_tests():
    report = review(make("docs/readme.md", ["new paragraph"]))
    assert "missing_tests" not in codes(report)


def test_large_diff_warns():
    lines = [f"x{i} = {i}" for i in range(410)]
    report = review(make("src/big.py", lines) + make("tests/test_big.py", ["pass"]))
    finding = next(f for f in report["findings"] if f["code"] == "large_change")
    assert "411" in finding["message"]
    assert report["status"] == "clean"


def test_two_findings_on_one_line():
    report = review(make("src/app.py", ['print(password = "hunter2hunter2")']))
    flagged = [f["code"] for f in report["findings"] if f["code"] in ("secret", "debug_output")]
    assert flagged == ["debug_output", "secret"]


def test_findings_are_sorted():
    text = make("z.py", ["print(1)"]) + make("a.py", ["# TODO later", "print(2)"])
    keys = [(f["file"], f["line"], f["code"]) for f in review(text)["findings"]]
    assert keys == sorted(keys)


def test_line_numbers_account_for_context_and_deletions():
    text = (
        "diff --git a/src/app.py b/src/app.py\n--- a/src/app.py\n+++ b/src/app.py\n"
        "@@ -10,3 +10,4 @@\n"
        " context\n"
        "-old\n"
        "+new\n"
        '+print("x")\n'
        " context2\n"
    )
    finding = next(f for f in review(text)["findings"] if f["code"] == "debug_output")
    assert finding["line"] == 12


def test_files_counts_distinct_paths():
    text = make("a.py", ["print(1)"]) + make("a.py", ["# TODO"])
    assert review(text)["summary"]["files"] == 1


def test_blocked_diff_exits_1(tmp_path):
    proc = run(tmp_path, make("src/app.py", ['print("x")']))
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["status"] == "blocked"
    assert report["exit"] == 1


def test_clean_diff_exits_0(tmp_path):
    proc = run(tmp_path, clean())
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["status"] == "clean"


def test_input_without_headers_exits_2(tmp_path):
    proc = run(tmp_path, "not a diff\n")
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "invalid diff" in proc.stderr


def test_missing_file_exits_2(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path / "nope.diff")],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "invalid input" in proc.stderr


def test_usage_exits_2(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "usage" in proc.stderr
