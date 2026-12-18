"""Hidden tests for FDE-220 Lab 7 — transfer.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "transfer.py"

SCHEMA = """
create table accounts (id integer primary key, balance integer not null check (balance >= 0));
create table transfers_log (request_id text primary key, applied_at text not null);
insert into accounts values (1, 100), (2, 50), (3, 0);
"""


@pytest.fixture()
def db(tmp_path):
    path = tmp_path / "accounts.db"
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
    return path


def run(tmp_path, payload=None, raw=None, extra_args=()):
    target = tmp_path / "input.json"
    if raw is not None:
        target.write_text(raw, encoding="utf-8")
    elif payload is not None:
        target.write_text(json.dumps(payload), encoding="utf-8")
    assert SCRIPT.is_file(), "expected submission/transfer.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    args = [sys.executable, str(SCRIPT), *extra_args]
    if payload is not None or raw is not None:
        args.append(str(target))
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          cwd=str(LAB), env=env)


def balances(path):
    conn = sqlite3.connect(path)
    try:
        return {str(i): b for i, b in conn.execute("select id, balance from accounts order by id")}
    finally:
        conn.close()


def payload(db, request_id="req-1", transfers=None):
    return {
        "db": str(db),
        "request_id": request_id,
        "transfers": transfers if transfers is not None else [
            {"from": 1, "to": 2, "amount": 30},
        ],
    }


def test_success(tmp_path, db):
    proc = run(tmp_path, payload(db))
    assert proc.returncode == 0, proc.stderr
    got = json.loads(proc.stdout)
    assert got == {
        "status": "committed",
        "balances": {"1": 70, "2": 80, "3": 0},
        "failed_step": None,
    }


def test_success_persisted(tmp_path, db):
    run(tmp_path, payload(db))
    assert balances(db) == {"1": 70, "2": 80, "3": 0}


def test_multi_step(tmp_path, db):
    proc = run(tmp_path, payload(db, transfers=[
        {"from": 1, "to": 2, "amount": 30},
        {"from": 2, "to": 3, "amount": 25},
    ]))
    got = json.loads(proc.stdout)
    assert got["status"] == "committed"
    assert got["balances"] == {"1": 70, "2": 55, "3": 25}


def test_insufficient_rolls_back_everything(tmp_path, db):
    proc = run(tmp_path, payload(db, transfers=[
        {"from": 1, "to": 2, "amount": 30},
        {"from": 3, "to": 1, "amount": 10},
    ]))
    assert proc.returncode == 0, proc.stderr
    got = json.loads(proc.stdout)
    assert got["status"] == "rolled_back"
    assert got["failed_step"] == 1
    assert got["balances"] == {"1": 100, "2": 50, "3": 0}


def test_rollback_not_persisted(tmp_path, db):
    run(tmp_path, payload(db, transfers=[{"from": 3, "to": 1, "amount": 10}]))
    assert balances(db) == {"1": 100, "2": 50, "3": 0}


def test_oversized_single_transfer(tmp_path, db):
    got = json.loads(run(tmp_path, payload(db, transfers=[
        {"from": 2, "to": 1, "amount": 51},
    ])).stdout)
    assert got["status"] == "rolled_back"
    assert got["failed_step"] == 0


def test_duplicate_request(tmp_path, db):
    first = run(tmp_path, payload(db))
    assert json.loads(first.stdout)["status"] == "committed"
    second = run(tmp_path, payload(db))
    assert second.returncode == 0
    got = json.loads(second.stdout)
    assert got["status"] == "duplicate"
    assert got["balances"] == {"1": 70, "2": 80, "3": 0}
    assert balances(db) == {"1": 70, "2": 80, "3": 0}


def test_duplicate_after_rollback_can_succeed(tmp_path, db):
    run(tmp_path, payload(db, transfers=[{"from": 3, "to": 1, "amount": 10}]))
    proc = run(tmp_path, payload(db, transfers=[{"from": 1, "to": 3, "amount": 10}]))
    got = json.loads(proc.stdout)
    assert got["status"] == "committed"
    assert got["balances"] == {"1": 90, "2": 50, "3": 10}


def test_one_row_in_log(tmp_path, db):
    run(tmp_path, payload(db))
    run(tmp_path, payload(db))
    conn = sqlite3.connect(db)
    assert conn.execute("select count(*) from transfers_log").fetchone()[0] == 1
    conn.close()


@pytest.mark.parametrize("transfers", [
    [{"from": 1, "to": 2, "amount": 0}],
    [{"from": 1, "to": 2, "amount": -5}],
    [{"from": 1, "to": 1, "amount": 5}],
    [{"from": 1, "to": 2, "amount": 5.5}],
    [{"from": 1, "to": 2, "amount": True}],
])
def test_bad_input_exits_65(tmp_path, db, transfers):
    proc = run(tmp_path, payload(db, transfers=transfers))
    assert proc.returncode == 65, proc.stdout
    assert balances(db) == {"1": 100, "2": 50, "3": 0}


def test_missing_account_exits_65(tmp_path, db):
    proc = run(tmp_path, payload(db, transfers=[{"from": 1, "to": 99, "amount": 5}]))
    assert proc.returncode == 65
    assert balances(db) == {"1": 100, "2": 50, "3": 0}


def test_missing_request_id_exits_65(tmp_path, db):
    proc = run(tmp_path, {"db": str(db), "transfers": []})
    assert proc.returncode == 65


def test_invalid_json_exits_65(tmp_path, db):
    proc = run(tmp_path, raw="{not json")
    assert proc.returncode == 65


def test_no_argument_exits_64(tmp_path):
    proc = run(tmp_path, extra_args=())
    assert proc.returncode == 64


def test_stdout_is_one_json_object(tmp_path, db):
    proc = run(tmp_path, payload(db))
    text = proc.stdout.strip()
    assert text.startswith("{") and text.endswith("}")
    json.loads(text)
    assert "\n" not in text
