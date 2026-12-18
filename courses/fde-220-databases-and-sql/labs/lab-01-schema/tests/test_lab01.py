"""Hidden tests for FDE-220 Lab 1 — schema.sql.

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
import sqlite3
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCHEMA = LAB / "submission" / "schema.sql"

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

TABLES = {
    "customers": {"id", "name", "email", "created_at"},
    "users": {"id", "name", "email"},
    "tickets": {
        "id",
        "customer_id",
        "title",
        "status",
        "priority",
        "created_at",
        "updated_at",
        "deleted_at",
    },
    "ticket_events": {"id", "ticket_id", "kind", "payload", "actor_id", "created_at"},
}


@pytest.fixture()
def db():
    assert SCHEMA.is_file(), "expected submission/schema.sql"
    conn = sqlite3.connect(":memory:")
    conn.execute("pragma foreign_keys = on")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    yield conn
    conn.close()


def columns(conn, table):
    return {row[1]: row for row in conn.execute(f"pragma table_info({table})")}


def notnull(conn, table):
    return {name for name, row in columns(conn, table).items() if row[3]}


def customer(conn, email="a@example.com", name="Ada"):
    cur = conn.execute("insert into customers (name, email) values (?, ?)", (name, email))
    return cur.lastrowid


def ticket(conn, customer_id, **kw):
    fields = {"customer_id": customer_id, "title": "Printer on fire"}
    fields.update(kw)
    cols = ", ".join(fields)
    marks = ", ".join("?" * len(fields))
    cur = conn.execute(f"insert into tickets ({cols}) values ({marks})", tuple(fields.values()))
    return cur.lastrowid


# ---------------------------------------------------------------- structure


@pytest.mark.parametrize("table", sorted(TABLES))
def test_table_exists(db, table):
    cols = columns(db, table)
    assert cols, f"missing table {table}"


@pytest.mark.parametrize("table", sorted(TABLES))
def test_columns_are_exact(db, table):
    assert set(columns(db, table)) == TABLES[table]


def test_primary_keys(db):
    for table in TABLES:
        pk = [name for name, row in columns(db, table).items() if row[5]]
        assert pk == ["id"], f"{table} should have id as its only primary key"


def test_required_not_null(db):
    for table in TABLES:
        cols = columns(db, table)
        for name, row in cols.items():
            if name in {"id", "payload", "deleted_at", "actor_id"}:
                continue  # integer primary key is implicitly not null
            assert row[3] == 1, f"{table}.{name} must be not null"


# ---------------------------------------------------------------- constraints


def test_unique_customer_email(db):
    customer(db, "dup@example.com")
    with pytest.raises(sqlite3.IntegrityError):
        customer(db, "dup@example.com", "Grace")


def test_unique_user_email(db):
    db.execute("insert into users (name, email) values ('Ada', 'u@example.com')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("insert into users (name, email) values ('Grace', 'u@example.com')")


@pytest.mark.parametrize("status", ["open", "waiting", "closed"])
def test_status_values_accepted(db, status):
    cid = customer(db)
    ticket(db, cid, status=status)


@pytest.mark.parametrize("status", ["sentt", "OPEN", ""])
def test_status_values_refused(db, status):
    cid = customer(db)
    with pytest.raises(sqlite3.IntegrityError):
        ticket(db, cid, status=status)


@pytest.mark.parametrize("priority", [0, 4, -1])
def test_priority_range_refused(db, priority):
    cid = customer(db)
    with pytest.raises(sqlite3.IntegrityError):
        ticket(db, cid, priority=priority)


def test_title_length(db):
    cid = customer(db)
    with pytest.raises(sqlite3.IntegrityError):
        ticket(db, cid, title="ab")
    with pytest.raises(sqlite3.IntegrityError):
        ticket(db, cid, title="x" * 201)
    ticket(db, cid, title="abc")


@pytest.mark.parametrize("kind", ["created", "status", "comment", "assigned"])
def test_event_kind_accepted(db, kind):
    tid = ticket(db, customer(db))
    db.execute("insert into ticket_events (ticket_id, kind) values (?, ?)", (tid, kind))


def test_event_kind_refused(db):
    tid = ticket(db, customer(db))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("insert into ticket_events (ticket_id, kind) values (?, 'deleted')", (tid,))


# ---------------------------------------------------------------- defaults


def test_defaults_applied(db):
    tid = ticket(db, customer(db))
    row = db.execute(
        "select status, priority, created_at, updated_at, deleted_at from tickets where id = ?",
        (tid,),
    ).fetchone()
    assert row[0] == "open"
    assert row[1] == 2
    assert ISO.match(row[2]), row[2]
    assert ISO.match(row[3]), row[3]
    assert row[4] is None


def test_event_default_timestamp(db):
    tid = ticket(db, customer(db))
    db.execute("insert into ticket_events (ticket_id, kind) values (?, 'created')", (tid,))
    ts = db.execute("select created_at from ticket_events").fetchone()[0]
    assert ISO.match(ts), ts


# ---------------------------------------------------------------- foreign keys


def test_ticket_requires_existing_customer(db):
    with pytest.raises(sqlite3.IntegrityError):
        ticket(db, 999)


def test_event_requires_existing_ticket(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("insert into ticket_events (ticket_id, kind) values (999, 'created')")


def test_delete_customer_is_restricted(db):
    cid = customer(db)
    ticket(db, cid)
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("delete from customers where id = ?", (cid,))


def test_delete_ticket_cascades_events(db):
    cid = customer(db)
    tid = ticket(db, cid)
    db.execute("insert into ticket_events (ticket_id, kind) values (?, 'created')", (tid,))
    db.execute("delete from tickets where id = ?", (tid,))
    assert db.execute("select count(*) from ticket_events").fetchone()[0] == 0


def test_delete_user_sets_actor_null(db):
    cid = customer(db)
    tid = ticket(db, cid)
    uid = db.execute("insert into users (name, email) values ('Ada', 'a@x.com')").lastrowid
    db.execute(
        "insert into ticket_events (ticket_id, kind, actor_id) values (?, 'assigned', ?)",
        (tid, uid),
    )
    db.execute("delete from users where id = ?", (uid,))
    assert db.execute("select actor_id from ticket_events").fetchone()[0] is None


# ---------------------------------------------------------------- indexes


def index_rows(conn, table):
    return {row[1]: row for row in conn.execute(f"pragma index_list({table})")}


def index_columns(conn, name):
    return [row[2] for row in conn.execute(f"pragma index_info({name})")]


def test_customer_status_index(db):
    assert "ix_tickets_customer_status" in index_rows(db, "tickets")
    assert index_columns(db, "ix_tickets_customer_status") == ["customer_id", "status"]


def test_events_index_columns(db):
    assert "ix_events_ticket_created" in index_rows(db, "ticket_events")
    assert index_columns(db, "ix_events_ticket_created") == ["ticket_id", "created_at"]


def test_events_index_is_descending(db):
    info = db.execute("pragma index_xinfo(ix_events_ticket_created)").fetchall()
    created = [row for row in info if row[2] == "created_at"]
    assert created and created[0][3] == 1, "created_at must be indexed descending"
