"""A2 · Schema design and constraints — 20 points.

The rubric says the marks are for constraints that *actually reject bad data*,
not constraints that are merely declared. Each test here attempts an invalid
insert and expects the database to refuse it.

Everything is name-tolerant: the suite finds your tables by loose match, so
`customer`/`customers` and `ticket_tag`/`ticket_tags` both work.
"""

from __future__ import annotations

import sqlite3

import pytest

from conftest import columns, pick, submission, table_names

POINTS = 20


def test_required_tables_exist(db):
    names = table_names(db)
    expected = {
        "customers": ["customer"],
        "teams": ["team"],
        "agents": ["agent", "user"],
        "tickets": ["ticket"],
        "comments": ["comment"],
        "tags": ["tag"],
    }
    missing = [k for k, cands in expected.items() if not any(c in names for c in cands)]
    assert not missing, f"missing tables for {missing}; found {sorted(names)}"


def test_tickets_have_the_expected_columns(db):
    tickets = pick(db, ["tickets", "ticket"], "tickets")
    cols = columns(db, tickets)
    for required in ("status", "priority", "created_at"):
        assert required in cols, f"{tickets} has no {required!r} column (found {sorted(cols)})"


def test_foreign_key_on_comments(db):
    comments = pick(db, ["comments", "comment"], "comments")
    cols = columns(db, comments)
    assert any("ticket" in c for c in cols), f"{comments} has no ticket reference column"

    fks = db.execute(f"PRAGMA foreign_key_list({comments})").fetchall()
    assert fks, f"{comments} declares no foreign keys — orphaned comments are possible"


def test_rejects_orphaned_foreign_key(db):
    comments = pick(db, ["comments", "comment"], "comments")
    fks = db.execute(f"PRAGMA foreign_key_list({comments})").fetchall()
    if not fks:
        pytest.fail("no foreign key to violate — see test_foreign_key_on_comments")

    target_col = fks[0][3] or "id"
    other_cols = [c for c in columns(db, comments) if c not in {"id", "body", "created_at"}]
    values = {}
    for col in other_cols:
        values[col] = 999_999 if col == target_col else ("x" if "body" in col else 1)
    values.setdefault(target_col, 999_999)
    values.setdefault("body", "orphan")
    cols = ", ".join(values)
    marks = ", ".join("?" for _ in values)

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(f"INSERT INTO {comments} ({cols}) VALUES ({marks})", tuple(values.values()))


def test_rejects_invalid_status(db):
    tickets = pick(db, ["tickets", "ticket"], "tickets")
    cols = columns(db, tickets)
    row = {c: None for c in cols if c != "id"}
    for c in row:
        if "status" in c:
            row[c] = "banana"
        elif "priority" in c:
            row[c] = 2
        elif "title" in c or "subject" in c:
            row[c] = "t"
        elif "created" in c:
            row[c] = "2027-01-01"
        else:
            row[c] = 1
    placeholders = ", ".join("?" for _ in row)
    try:
        db.execute(f"INSERT INTO {tickets} ({', '.join(row)}) VALUES ({placeholders})", tuple(row.values()))
    except sqlite3.IntegrityError:
        return
    pytest.fail("an invalid status value was accepted — add a CHECK constraint or a status lookup table")


def test_rejects_closed_before_created(db):
    tickets = pick(db, ["tickets", "ticket"], "tickets")
    cols = columns(db, tickets)
    if not {"created_at", "closed_at"} <= cols:
        pytest.skip("no created_at/closed_at pair to check")

    row = {c: None for c in cols if c != "id"}
    for c in row:
        row[c] = {
            "created_at": "2027-05-01",
            "closed_at": "2027-01-01",
        }.get(c, 1 if not c.endswith("_id") else 1)
    for c in row:
        if c in ("title", "subject"):
            row[c] = "t"
        elif c == "status":
            row[c] = "closed"
        elif c == "priority":
            row[c] = 2
    placeholders = ", ".join("?" for _ in row)
    try:
        db.execute(f"INSERT INTO {tickets} ({', '.join(row)}) VALUES ({placeholders})", tuple(row.values()))
    except sqlite3.IntegrityError:
        return
    pytest.fail("a ticket closed before it was created was accepted — add CHECK (closed_at >= created_at)")


def test_seed_script_exists():
    path = submission("A2", "seed.py")
    text = path.read_text(encoding="utf-8", errors="replace")
    assert text.strip(), "seed.py is empty"
    assert "insert" in text.lower(), "seed.py contains no INSERT statements"


def test_integrity_document_exists():
    path = submission("A2", "INTEGRITY.md")
    text = path.read_text(encoding="utf-8", errors="replace")
    rows = [ln for ln in text.splitlines() if ln.strip().startswith("|") and "---" not in ln]
    assert len(rows) >= 6, (
        f"INTEGRITY.md has {len(rows)} table rows; the brief asks for each constraint → what it prevents"
    )
