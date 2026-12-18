"""P1 · support-analytics query pack — 20 points.

Query *results* cannot be graded against your own dataset, so this suite checks
the things that can be: every query file exists, every query executes, none of
them is a `SELECT *`, each carries its required header, and the business
definitions live in views rather than being copy-pasted ten times.
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pytest

from conftest import submission, work_root

POINTS = 20


@pytest.fixture(scope="module")
def queries_dir() -> Path:
    path = work_root() / "P1" / "queries"
    if not path.is_dir():
        pytest.skip(f"no query pack at {path} — P1 not attempted yet")
    return path


def test_ten_query_files(queries_dir):
    files = sorted(queries_dir.glob("q*.sql"))
    assert len(files) >= 10, f"found {len(files)} query files; the brief asks for 10"


def test_each_query_has_a_header(queries_dir):
    problems = []
    for f in sorted(queries_dir.glob("q*.sql")):
        text = f.read_text(encoding="utf-8", errors="replace")
        head = "\n".join(text.splitlines()[:12]).lower()
        if "question" not in head:
            problems.append(f"{f.name}: no 'question' comment")
        elif "caveat" not in head and "assumption" not in head and "definition" not in head:
            problems.append(f"{f.name}: no definition/assumption/caveat line")
    assert not problems, "headers incomplete:\n" + "\n".join(problems)


def test_no_select_star(queries_dir):
    offenders = []
    for f in sorted(queries_dir.glob("q*.sql")):
        body = re.sub(r"--.*", "", f.read_text(encoding="utf-8", errors="replace"))
        if re.search(r"select\s+\*", body, re.IGNORECASE):
            offenders.append(f.name)
    assert not offenders, f"SELECT * in {offenders} — name the columns"


def test_queries_are_read_only(queries_dir):
    banned = ("delete ", "update ", "insert ", "drop ", "alter ", "truncate ")
    offenders = []
    for f in sorted(queries_dir.glob("q*.sql")):
        body = re.sub(r"--.*", "", f.read_text(encoding="utf-8", errors="replace")).lower()
        hits = [b for b in banned if b in body]
        if hits:
            offenders.append((f.name, hits))
    assert not offenders, f"the analytics pack must be read-only: {offenders}"


def test_every_query_parses(queries_dir):
    """Runs each query against an empty schema to catch syntax errors.

    Empty tables mean no results, but the parser still has to accept the SQL.
    """
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        "CREATE TABLE tickets (id INTEGER, status TEXT, priority INTEGER, created_at TEXT, "
        "closed_at TEXT, team_id INTEGER, agent_id INTEGER, customer_id INTEGER, title TEXT);"
        "CREATE TABLE agents (id INTEGER, name TEXT, team_id INTEGER);"
        "CREATE TABLE teams (id INTEGER, name TEXT);"
        "CREATE TABLE customers (id INTEGER, name TEXT, email TEXT);"
        "CREATE TABLE comments (id INTEGER, ticket_id INTEGER, body TEXT, created_at TEXT);"
        "CREATE TABLE tags (id INTEGER, name TEXT);"
        "CREATE TABLE ticket_tags (ticket_id INTEGER, tag_id INTEGER);"
        "CREATE TABLE status_history (id INTEGER, ticket_id INTEGER, status TEXT, changed_at TEXT);"
    )
    problems = []
    for f in sorted(queries_dir.glob("q*.sql")):
        try:
            conn.execute(f.read_text(encoding="utf-8", errors="replace")).fetchall()
        except sqlite3.Error as exc:
            problems.append(f"{f.name}: {exc}")
    conn.close()
    # Postgres-only syntax (window FILTER, DISTINCT ON) is expected to differ;
    # only a syntax error on a plain SELECT counts against you.
    hard = [p for p in problems if "syntax error" in p.lower()]
    assert not hard, "queries with syntax errors:\n" + "\n".join(hard)


def test_definitions_live_in_views(queries_dir):
    path = queries_dir / "views.sql"
    if not path.exists():
        pytest.fail("no queries/views.sql — the brief asks for 2-3 shared views")
    text = path.read_text(encoding="utf-8").lower()
    assert text.count("create view") + text.count("create or replace view") >= 2, (
        "fewer than 2 views defined; business definitions must live in one place"
    )


def test_data_quality_report_exists():
    path = submission("P1", "DATA-QUALITY.md")
    text = path.read_text(encoding="utf-8", errors="replace")
    findings = [ln for ln in text.splitlines() if ln.strip().startswith("|") and "---" not in ln]
    assert len(findings) >= 9, (
        f"DATA-QUALITY.md has {len(findings)} rows; the brief asks for 8 findings plus a header"
    )


def test_explain_section_exists():
    path = submission("P1", "EXPLAIN.md")
    text = path.read_text(encoding="utf-8", errors="replace").lower()
    assert "index" in text, "EXPLAIN.md does not discuss any index"
    assert text.count("scan") >= 1, "EXPLAIN.md contains no plan output (look for SCAN/SEQ SCAN)"
