"""Hidden tests for FDE-220 Lab 6 — indexes.sql.

Run from the lab directory:  python -m pytest tests/ -q
"""

import datetime as dt
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
FILE = LAB / "submission" / "indexes.sql"

SCHEMA = """
create table tickets (
    id integer primary key,
    customer_id integer not null,
    assignee_id integer,
    status text not null,
    priority integer not null,
    title text not null,
    created_at text not null
);
"""

STATUSES = ("open", "waiting", "closed")


def build(with_indexes: bool) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    start = dt.date(2026, 1, 1)
    rows = []
    for i in range(1, 2001):
        day = start + dt.timedelta(days=i % 120)
        rows.append((
            i,
            i % 40,
            None if i % 7 == 0 else i % 10,
            STATUSES[i % 3],
            (i % 3) + 1,
            f"Ticket {i:04d}",
            f"{day.isoformat()}T09:00:00Z",
        ))
    conn.executemany("insert into tickets values (?, ?, ?, ?, ?, ?, ?)", rows)
    if with_indexes:
        assert FILE.is_file(), "expected submission/indexes.sql"
        conn.executescript(FILE.read_text(encoding="utf-8"))
    return conn


@pytest.fixture(scope="module")
def indexed():
    conn = build(True)
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def plain():
    conn = build(False)
    yield conn
    conn.close()


Q_A = ("select id, title from tickets where customer_id = 7 and status = 'open' "
       "order by created_at desc")
Q_B = "select id from tickets where assignee_id = 3 and status = 'waiting'"
Q_C = ("select id from tickets where created_at >= '2026-03-01T00:00:00Z' "
       "order by created_at desc")
Q_D = "select count(*) from tickets where status = 'open'"


def plan(conn, sql):
    return " ".join(str(r[3]) for r in conn.execute("explain query plan " + sql))


def names(conn):
    return {row[1] for row in conn.execute("pragma index_list(tickets)")}


def cols(conn, name):
    return [row[2] for row in conn.execute(f"pragma index_info({name})")]


def test_three_indexes_exactly(indexed):
    assert names(indexed) == {"ix_a", "ix_b", "ix_c"}


def test_index_a_columns(indexed):
    assert cols(indexed, "ix_a") == ["customer_id", "status", "created_at"]


def test_index_b_columns(indexed):
    assert cols(indexed, "ix_b") == ["assignee_id", "status"]


def test_index_c_columns(indexed):
    assert cols(indexed, "ix_c") == ["created_at"]


def test_a_uses_index(indexed):
    p = plan(indexed, Q_A)
    assert "ix_a" in p, p


def test_a_does_not_sort(indexed):
    p = plan(indexed, Q_A)
    assert "TEMP B-TREE" not in p, p


def test_b_uses_index(indexed):
    p = plan(indexed, Q_B)
    assert "ix_b" in p, p


def test_c_uses_index(indexed):
    p = plan(indexed, Q_C)
    assert "ix_c" in p, p


def test_c_does_not_sort(indexed):
    p = plan(indexed, Q_C)
    assert "TEMP B-TREE" not in p, p


def test_status_only_still_scans(indexed):
    p = plan(indexed, Q_D)
    assert "SCAN tickets" in p and "USING INDEX" not in p, p


def test_no_index_starts_with_status(indexed):
    for name in names(indexed):
        assert cols(indexed, name)[0] != "status", f"{name} starts with status"


@pytest.mark.parametrize("sql", [Q_A, Q_B, Q_C, Q_D])
def test_results_unchanged(indexed, plain, sql):
    # order ties are resolved differently by different plans; the row set must match
    assert sorted(indexed.execute(sql).fetchall()) == sorted(plain.execute(sql).fetchall())


def test_a_returns_rows(indexed):
    assert indexed.execute(Q_A).fetchall()


def test_b_returns_rows(indexed):
    assert indexed.execute(Q_B).fetchall()
