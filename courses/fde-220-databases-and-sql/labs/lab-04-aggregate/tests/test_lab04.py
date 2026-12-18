"""Hidden tests for FDE-220 Lab 4 — queries.sql (aggregation).

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
FILE = LAB / "submission" / "queries.sql"
KEYS = [
    "q1_status_counts", "q2_customer_coverage", "q3_having",
    "q4_priority_split", "q5_averages", "q6_event_span", "q7_share",
]

FIXTURE = """
create table customers (id integer primary key, name text not null);
create table tickets (
    id integer primary key,
    customer_id integer not null references customers(id),
    status text not null,
    priority integer not null,
    resolved_minutes integer
);
create table ticket_events (
    id integer primary key,
    ticket_id integer not null references tickets(id),
    changed_at text not null
);

insert into customers values (1, 'Acme'), (2, 'Beta'), (3, 'Gamma'), (4, 'Delta');
insert into tickets values
 (1, 1, 'open',    3, null),
 (2, 1, 'open',    2, 30),
 (3, 1, 'closed',  1, 50),
 (4, 2, 'closed',  2, 10),
 (5, 2, 'open',    3, null),
 (6, 3, 'waiting', 2, 20),
 (7, 3, 'closed',  1, 60),
 (8, 4, 'open',    1, null);
insert into ticket_events values
 (1, 1, '2026-05-01T09:00:00Z'),
 (2, 1, '2026-05-02T09:00:00Z'),
 (3, 1, '2026-05-03T09:00:00Z'),
 (4, 2, '2026-05-02T10:00:00Z'),
 (5, 2, '2026-05-02T12:00:00Z'),
 (6, 3, '2026-05-04T08:00:00Z');
"""

MARK = re.compile(r"^\s*--\s*name:\s*([A-Za-z0-9_]+)\s*$", re.M)


def load():
    assert FILE.is_file(), "expected submission/queries.sql"
    parts = MARK.split(FILE.read_text(encoding="utf-8"))
    assert len(parts) > 1, "no '-- name: key' markers found"
    queries = {}
    for key, body in zip(parts[1::2], parts[2::2]):
        assert key not in queries, f"duplicate key {key}"
        queries[key] = body.strip().rstrip(";").strip()
    return queries


@pytest.fixture(scope="module")
def queries():
    return load()


@pytest.fixture()
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(FIXTURE)
    yield conn
    conn.close()


def rows(db, queries, key):
    sql = queries[key]
    assert sql.lower().startswith("select"), f"{key} must be a single select"
    return db.execute(sql).fetchall()


def test_all_keys_present(queries):
    assert set(queries) == set(KEYS), sorted(set(KEYS) ^ set(queries))


def test_no_select_star(queries):
    offenders = [k for k, sql in queries.items() if re.search(r"select\s+\*", sql, re.I)]
    assert not offenders, offenders


@pytest.mark.parametrize("key", KEYS)
def test_key_runs(db, queries, key):
    db.execute(queries[key]).fetchall()


def test_q1(db, queries):
    assert rows(db, queries, "q1_status_counts") == [
        ("open", 4), ("closed", 3), ("waiting", 1),
    ]


def test_q1_counts_every_ticket(db, queries):
    assert sum(n for _, n in rows(db, queries, "q1_status_counts")) == 8


def test_q2(db, queries):
    assert rows(db, queries, "q2_customer_coverage") == [
        (1, 3, 2, 66.7),
        (2, 2, 1, 50.0),
        (3, 2, 2, 100.0),
        (4, 1, 0, 0.0),
    ]


def test_q3(db, queries):
    assert rows(db, queries, "q3_having") == [
        ("Acme", 3), ("Beta", 2), ("Gamma", 2),
    ]


def test_q4(db, queries):
    assert rows(db, queries, "q4_priority_split") == [
        (1, 1, 2),
        (2, 1, 1),
        (3, 2, 0),
    ]


def test_q5(db, queries):
    got = rows(db, queries, "q5_averages")
    assert len(got) == 1
    avg_resolved, avg_all = got[0]
    assert abs(avg_resolved - 34.0) < 1e-9
    assert abs(avg_all - 21.25) < 1e-9


def test_q6(db, queries):
    assert rows(db, queries, "q6_event_span") == [
        (1, "2026-05-01T09:00:00Z", "2026-05-03T09:00:00Z", 3),
        (2, "2026-05-02T10:00:00Z", "2026-05-02T12:00:00Z", 2),
    ]


def test_q7(db, queries):
    assert rows(db, queries, "q7_share") == [
        ("open", 4, 50.0),
        ("closed", 3, 37.5),
        ("waiting", 1, 12.5),
    ]
