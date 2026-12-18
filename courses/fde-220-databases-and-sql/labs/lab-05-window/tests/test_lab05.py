"""Hidden tests for FDE-220 Lab 5 — queries.sql (window functions).

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
FILE = LAB / "submission" / "queries.sql"
KEYS = [
    "q1_latest_event", "q2_running_total", "q3_ranks",
    "q4_delta", "q5_priority_share", "q6_top_two",
]

FIXTURE = """
create table ticket_events (
    id integer primary key,
    ticket_id integer not null,
    status text not null,
    changed_at text not null
);
create table daily_revenue (day text primary key, amount_cents integer not null);
create table players (name text primary key, score integer not null);
create table tickets (id integer primary key, customer_id integer not null, priority integer not null);

insert into ticket_events values
 (1, 1, 'open',     '2026-05-01T09:00:00Z'),
 (2, 1, 'waiting',  '2026-05-01T09:00:00Z'),
 (3, 1, 'closed',   '2026-05-01T10:00:00Z'),
 (4, 1, 'reopened', '2026-05-01T10:00:00Z'),
 (5, 2, 'open',     '2026-05-02T09:00:00Z');

insert into daily_revenue values
 ('2026-05-01', 100), ('2026-05-02', 200), ('2026-05-03', 50), ('2026-05-04', 150);

insert into players values ('Ada', 100), ('Grace', 90), ('Alan', 90), ('Katherine', 80);

insert into tickets values
 (1, 1, 3), (2, 1, 1), (3, 2, 2), (4, 3, 1), (5, 3, 3), (6, 2, 3);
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


def test_q1_one_row_per_ticket(db, queries):
    assert rows(db, queries, "q1_latest_event") == [
        (1, "reopened", "2026-05-01T10:00:00Z"),
        (2, "open", "2026-05-02T09:00:00Z"),
    ]


def test_q1_tie_is_deterministic(db, queries):
    first = rows(db, queries, "q1_latest_event")
    for _ in range(5):
        assert rows(db, queries, "q1_latest_event") == first


def test_q2(db, queries):
    assert rows(db, queries, "q2_running_total") == [
        ("2026-05-01", 100, 100),
        ("2026-05-02", 200, 300),
        ("2026-05-03", 50, 350),
        ("2026-05-04", 150, 500),
    ]


def test_q3(db, queries):
    assert rows(db, queries, "q3_ranks") == [
        ("Ada", 100, 1, 1, 1),
        ("Alan", 90, 2, 2, 2),
        ("Grace", 90, 3, 2, 2),
        ("Katherine", 80, 4, 4, 3),
    ]


def test_q4(db, queries):
    assert rows(db, queries, "q4_delta") == [
        ("2026-05-01", 100, None),
        ("2026-05-02", 200, 100),
        ("2026-05-03", 50, -150),
        ("2026-05-04", 150, 100),
    ]


def test_q5(db, queries):
    assert rows(db, queries, "q5_priority_share") == [
        (1, 2, 33.3),
        (2, 1, 16.7),
        (3, 3, 50.0),
    ]


def test_q6(db, queries):
    assert rows(db, queries, "q6_top_two") == [
        (1, 1, 3),
        (1, 2, 1),
        (2, 6, 3),
        (2, 3, 2),
        (3, 5, 3),
        (3, 4, 1),
    ]
