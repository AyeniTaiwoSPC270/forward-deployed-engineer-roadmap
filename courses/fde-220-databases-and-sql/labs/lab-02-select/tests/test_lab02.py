"""Hidden tests for FDE-220 Lab 2 — queries.sql.

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
FILE = LAB / "submission" / "queries.sql"
KEYS = [f"q{i}_{n}" for i, n in [
    (1, "open_titles"), (2, "unassigned"), (3, "may"), (4, "printer"),
    (5, "bucket"), (6, "counts"), (7, "top"),
]]

FIXTURE = """
create table customers (id integer primary key, name text not null, email text not null unique);
create table users (id integer primary key, name text not null, email text not null unique);
create table tickets (
    id integer primary key,
    customer_id integer not null references customers(id),
    title text not null,
    status text not null,
    priority integer not null,
    assignee_id integer references users(id),
    opened_at text not null
);
create index ix_tickets_opened on tickets(opened_at);

insert into customers values (1, 'Acme', 'acme@x.com'), (2, 'Beta', 'beta@x.com'), (3, 'Gamma', 'gamma@x.com');
insert into users values (1, 'Ada', 'ada@x.com'), (2, 'Grace', 'grace@x.com');

insert into tickets values
 (1, 1, 'Printer on fire',       'open',    3, 1,    '2026-05-01T09:00:00Z'),
 (2, 1, 'VPN drops hourly',      'open',    2, 2,    '2026-05-02T10:30:00Z'),
 (3, 1, 'Invoice total doubled', 'closed',  1, null, '2026-05-03T11:00:00Z'),
 (4, 2, 'Printer jams',          'waiting', 2, null, '2026-05-04T08:15:00Z'),
 (5, 2, 'SSO login loop',        'open',    3, 1,    '2026-05-05T16:45:00Z'),
 (6, 3, 'Keyboard replacement',  'closed',  1, 2,    '2026-04-28T13:00:00Z'),
 (7, 3, 'Email not syncing',     'open',    2, null, '2026-05-06T09:10:00Z'),
 (8, 3, 'printer driver crash',  'open',    3, 1,    '2026-05-06T09:10:00Z'),
 (9, 1, 'Slow dashboard',        'waiting', 1, 2,    '2026-06-01T12:00:00Z'),
 (10,2, 'Printer offline',       'closed',  2, null, '2026-04-20T07:00:00Z');
"""

MARK = re.compile(r"^\s*--\s*name:\s*([A-Za-z0-9_]+)\s*$", re.M)


def load():
    assert FILE.is_file(), "expected submission/queries.sql"
    text = FILE.read_text(encoding="utf-8")
    parts = MARK.split(text)
    assert len(parts) > 1, "no '-- name: key' markers found"
    pairs = list(zip(parts[1::2], parts[2::2]))
    queries = {}
    for key, body in pairs:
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


def test_q1(db, queries):
    assert rows(db, queries, "q1_open_titles") == [
        ("Printer on fire",),
        ("SSO login loop",),
        ("printer driver crash",),
        ("VPN drops hourly",),
        ("Email not syncing",),
    ]


def test_q2(db, queries):
    assert rows(db, queries, "q2_unassigned") == [
        (3, "Invoice total doubled"),
        (4, "Printer jams"),
        (7, "Email not syncing"),
        (10, "Printer offline"),
    ]


def test_q3_rows(db, queries):
    assert rows(db, queries, "q3_may") == [(8,), (7,), (5,), (4,), (3,), (2,), (1,)]


def test_q3_uses_index(db, queries):
    plan = " ".join(str(r[3]) for r in db.execute("explain query plan " + queries["q3_may"]))
    assert "ix_tickets_opened" in plan and "SCAN tickets" not in plan, plan


def test_q4(db, queries):
    assert rows(db, queries, "q4_printer") == [
        (1, "Printer on fire"),
        (4, "Printer jams"),
        (8, "printer driver crash"),
        (10, "Printer offline"),
    ]


def test_q5(db, queries):
    assert rows(db, queries, "q5_bucket") == [
        (1, "active"), (2, "active"), (3, "done"), (4, "pending"), (5, "active"),
        (6, "done"), (7, "active"), (8, "active"), (9, "pending"), (10, "done"),
    ]


def test_q6(db, queries):
    assert rows(db, queries, "q6_counts") == [(10, 6, 4)]


def test_q7(db, queries):
    assert rows(db, queries, "q7_top") == [(8,), (5,), (1,)]


@pytest.mark.parametrize("key", KEYS)
def test_key_runs(db, queries, key):
    db.execute(queries[key]).fetchall()
