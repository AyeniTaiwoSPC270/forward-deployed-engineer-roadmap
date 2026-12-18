"""Hidden tests for FDE-220 Lab 3 — queries.sql (joins).

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
FILE = LAB / "submission" / "queries.sql"
KEYS = [
    "q1_ticket_customer", "q2_no_tickets", "q3_message_counts",
    "q4_no_comments", "q5_employee_manager", "q6_customer_open",
    "q7_join_vs_where",
]

FIXTURE = """
create table customers (id integer primary key, name text not null);
create table tickets (
    id integer primary key,
    customer_id integer not null references customers(id),
    title text not null,
    status text not null
);
create table comments (
    id integer primary key,
    ticket_id integer not null references tickets(id),
    body text not null
);
create table attachments (
    id integer primary key,
    ticket_id integer not null references tickets(id),
    name text not null
);
create table employees (
    id integer primary key,
    name text not null,
    manager_id integer references employees(id)
);

insert into customers values (1, 'Acme'), (2, 'Beta'), (3, 'Gamma'), (4, 'Delta');
insert into tickets values
 (1, 1, 'Printer on fire',      'open'),
 (2, 1, 'VPN drops hourly',     'open'),
 (3, 2, 'Invoice total doubled','closed'),
 (4, 2, 'SSO login loop',       'open'),
 (5, 3, 'Email not syncing',    'open'),
 (6, 3, 'Slow dashboard',       'waiting');
insert into comments values
 (1, 1, 'seen it'), (2, 1, 'me too'), (3, 1, 'escalating'), (4, 2, 'again?');
insert into attachments values (1, 1, 'log.txt'), (2, 1, 'screen.png'), (3, 3, 'invoice.pdf');
insert into employees values (1, 'Ada', null), (2, 'Grace', 1), (3, 'Alan', 1), (4, 'Katherine', 2);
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
    assert rows(db, queries, "q1_ticket_customer") == [
        (1, "Printer on fire", "Acme"),
        (2, "VPN drops hourly", "Acme"),
        (3, "Invoice total doubled", "Beta"),
        (4, "SSO login loop", "Beta"),
        (5, "Email not syncing", "Gamma"),
        (6, "Slow dashboard", "Gamma"),
    ]


def test_q2(db, queries):
    assert rows(db, queries, "q2_no_tickets") == [("Delta",)]


def test_q3_no_fan_out(db, queries):
    assert rows(db, queries, "q3_message_counts") == [
        (1, 3, 2),
        (2, 1, 0),
        (3, 0, 1),
        (4, 0, 0),
        (5, 0, 0),
        (6, 0, 0),
    ]


def test_q3_counts_are_integers(db, queries):
    for _, comments, attachments in rows(db, queries, "q3_message_counts"):
        assert isinstance(comments, int) and isinstance(attachments, int)


def test_q4(db, queries):
    assert rows(db, queries, "q4_no_comments") == [(3,), (4,), (5,), (6,)]


def test_q5(db, queries):
    assert rows(db, queries, "q5_employee_manager") == [
        ("Ada", None),
        ("Alan", "Ada"),
        ("Grace", "Ada"),
        ("Katherine", "Grace"),
    ]


def test_q6(db, queries):
    assert rows(db, queries, "q6_customer_open") == [
        ("Acme", 1),
        ("Acme", 2),
        ("Beta", 4),
        ("Delta", None),
        ("Gamma", 5),
    ]


def test_q7(db, queries):
    assert rows(db, queries, "q7_join_vs_where") == [
        ("Acme", 1),
        ("Acme", 2),
        ("Beta", 4),
        ("Gamma", 5),
    ]
