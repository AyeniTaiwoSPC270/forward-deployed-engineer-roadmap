"""Fixtures for the FDE-240 suite.

Builds a fresh SQLite database from the student's `A2/schema.sql`, so the tests
grade the schema they actually wrote rather than a copy of it.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest


def work_root() -> Path:
    env = os.environ.get("FDE_WORK")
    if env:
        return Path(env).expanduser().resolve()
    return (Path(__file__).resolve().parent.parent.parent.parent / "work" / "FDE-240").resolve()


def submission(sub_id: str, filename: str) -> Path:
    path = work_root() / sub_id / filename
    if not path.exists():
        pytest.skip(f"no submission at {path} — {sub_id} not attempted yet")
    return path


@pytest.fixture(scope="session")
def schema_sql() -> str:
    return submission("A2", "schema.sql").read_text(encoding="utf-8")


@pytest.fixture()
def db(schema_sql: str) -> sqlite3.Connection:
    """A fresh in-memory database with foreign keys enforced."""
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.executescript(schema_sql)
    except sqlite3.Error as exc:
        conn.close()
        pytest.fail(f"schema.sql does not execute: {exc}")
    yield conn
    conn.close()


def table_names(conn: sqlite3.Connection) -> set[str]:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return {r[0] for r in rows if not r[0].startswith("sqlite_")}


def columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def pick(conn: sqlite3.Connection, candidates: list[str], kind: str) -> str:
    """Find the table whose name matches one of the candidates (loose match)."""
    names = table_names(conn)
    for cand in candidates:
        if cand in names:
            return cand
    for name in names:
        for cand in candidates:
            if cand in name.lower():
                return name
    pytest.skip(f"no {kind} table found (looked for {candidates}); found {sorted(names)}")
