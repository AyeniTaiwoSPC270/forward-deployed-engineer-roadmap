"""FDE-220 Lab 7 — reference implementation.

    python transfer.py <input.json>

One transaction for the whole list, idempotent by request_id.
"""

import json
import sqlite3
import sys
from pathlib import Path

USAGE = 64
BAD_INPUT = 65


def balances(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("select id, balance from accounts order by id").fetchall()
    return {str(rid): balance for rid, balance in rows}


def emit(payload: dict) -> None:
    print(json.dumps(payload, separators=(",", ":")))


def validate(data) -> tuple[str, str, list] | None:
    if not isinstance(data, dict):
        return None
    db = data.get("db")
    request_id = data.get("request_id")
    transfers = data.get("transfers")
    if not isinstance(db, str) or not isinstance(request_id, str) or not isinstance(transfers, list):
        return None
    for step in transfers:
        if not isinstance(step, dict):
            return None
        src, dst, amount = step.get("from"), step.get("to"), step.get("amount")
        if not isinstance(src, int) or isinstance(src, bool):
            return None
        if not isinstance(dst, int) or isinstance(dst, bool):
            return None
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            return None
        if src == dst:
            return None
    return db, request_id, transfers


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        return USAGE
    try:
        data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return BAD_INPUT

    parsed = validate(data)
    if parsed is None:
        return BAD_INPUT
    db, request_id, transfers = parsed

    try:
        conn = sqlite3.connect(db, timeout=5.0, isolation_level=None)
    except sqlite3.Error:
        return BAD_INPUT

    try:
        conn.execute("pragma foreign_keys = on")
        conn.execute("begin immediate")

        seen = conn.execute(
            "select 1 from transfers_log where request_id = ?", (request_id,)
        ).fetchone()
        if seen:
            conn.execute("rollback")
            emit({"status": "duplicate", "balances": balances(conn), "failed_step": None})
            return 0

        for index, step in enumerate(transfers):
            src, dst, amount = step["from"], step["to"], step["amount"]
            row = conn.execute("select balance from accounts where id = ?", (src,)).fetchone()
            target = conn.execute("select 1 from accounts where id = ?", (dst,)).fetchone()
            if row is None or target is None:
                conn.execute("rollback")
                return BAD_INPUT
            if row[0] < amount:
                conn.execute("rollback")
                emit({
                    "status": "rolled_back",
                    "balances": balances(conn),
                    "failed_step": index,
                })
                return 0
            conn.execute("update accounts set balance = balance - ? where id = ?", (amount, src))
            conn.execute("update accounts set balance = balance + ? where id = ?", (amount, dst))

        conn.execute(
            "insert into transfers_log (request_id, applied_at) values (?, strftime('%Y-%m-%dT%H:%M:%SZ','now'))",
            (request_id,),
        )
        conn.execute("commit")
        emit({"status": "committed", "balances": balances(conn), "failed_step": None})
        return 0
    except sqlite3.Error:
        try:
            conn.execute("rollback")
        except sqlite3.Error:
            pass
        return BAD_INPUT
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except BrokenPipeError:
        sys.exit(0)
