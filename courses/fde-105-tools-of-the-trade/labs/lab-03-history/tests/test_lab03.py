"""Hidden acceptance tests for Lab 3: a history someone can read.

The tests inspect the leaseholder's repository with git plumbing. Nothing is executed from the
submission; the artefacts and their history are the submission.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
REPO = LAB / "submission" / "repo"

GIT = shutil.which("git")

pytestmark = pytest.mark.skipif(GIT is None, reason="git not found — install Git for Windows")

EXPECTED_FIRST_PARENT = [
    "Add summary heading",
    "Merge branch 'feature/docs'",
    "Restore notes",
    "Remove notes by mistake",
    "Add notes",
    "Ignore generated files",
    "Add pipeline script",
    "Add README",
]


def git(*args: str) -> str:
    result = subprocess.run(
        [GIT, "-C", str(REPO), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, f"git {' '.join(args)} failed: {result.stderr.strip()}"
    return result.stdout


@pytest.fixture(scope="module", autouse=True)
def require_repo() -> None:
    assert REPO.exists(), "submission/repo is missing"
    assert (REPO / ".git").exists(), "submission/repo is not a git repository"


def test_head_is_main() -> None:
    assert git("rev-parse", "--abbrev-ref", "HEAD").strip() == "main"


def test_required_commits_in_order() -> None:
    subjects = git("log", "--first-parent", "--format=%s", "main").splitlines()
    assert subjects == EXPECTED_FIRST_PARENT


def test_working_tree_is_clean() -> None:
    assert git("status", "--porcelain").strip() == ""


def test_generated_log_never_committed() -> None:
    tracked = git("ls-files").splitlines()
    assert "app.log" not in tracked, "app.log must never be tracked"
    everywhere = git("log", "--all", "--name-only", "--format=").splitlines()
    assert "app.log" not in everywhere, "app.log appears in the history"
    assert (REPO / "app.log").exists(), "the ignored file should still exist in the working tree"
    git("check-ignore", "-q", "app.log")  # asserts exit 0 via helper


def test_gitignore_committed() -> None:
    text = git("show", "HEAD:.gitignore")
    for pattern in ("*.log", ".venv/", "__pycache__/"):
        assert pattern in text, f".gitignore missing {pattern!r}"


def test_notes_deleted_and_restored() -> None:
    assert (REPO / "notes.txt").read_text(encoding="utf-8").strip() == "keep me"
    deletions = git("log", "--diff-filter=D", "--format=%s", "--", "notes.txt")
    assert "Remove notes by mistake" in deletions
    assert "Add notes" in git("log", "--format=%s", "--", "notes.txt")


def test_merge_structure() -> None:
    merges = git("rev-list", "--merges", "--count", "main").strip()
    assert int(merges) >= 1, "no merge commit on main"
    parents = git("log", "-1", "--merges", "--format=%P", "main").split()
    assert len(parents) == 2, "the feature merge must not be a fast-forward"
    assert "feature/docs" in git("branch", "--merged", "main")


def test_tag_points_at_merge() -> None:
    tags = git("tag", "-l").splitlines()
    assert "v1.0" in tags, "tag v1.0 missing"
    tagged = git("rev-list", "-n1", "v1.0").strip()
    merge = git("rev-list", "--merges", "-n1", "main").strip()
    assert tagged == merge, "v1.0 must point at the merge commit"


def test_amend_removed_the_bad_message() -> None:
    all_subjects = git("log", "--all", "--format=%s").splitlines()
    assert "wip" not in all_subjects, "the pre-amend message is still in history"
    assert all_subjects[0] == "Add summary heading"


def test_script_executable_bit() -> None:
    entry = git("ls-files", "-s", "report.sh").strip()
    assert entry, "report.sh is not tracked"
    assert entry.startswith("100755"), f"report.sh mode is {entry.split()[0]}, expected 100755"
