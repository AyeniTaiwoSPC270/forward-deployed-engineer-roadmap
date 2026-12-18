"""Doubles that state exactly what they stand in for."""

from __future__ import annotations

import copy


class UnexpectedCall(Exception):
    def __init__(self, name: str, args: tuple):
        super().__init__(name, args)
        self.name = name
        self.args = args

    def __str__(self) -> str:
        return f"unexpected call: {self.name}{self.args!r}"


class Spy:
    def __init__(self):
        self.calls: list[tuple[str, tuple, dict]] = []

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)

        def record(*args, **kwargs):
            self.calls.append((name, args, kwargs))
            return None

        return record

    def call_count(self, name: str | None = None) -> int:
        if name is None:
            return len(self.calls)
        return sum(1 for call in self.calls if call[0] == name)

    def called_with(self, name: str, *args, **kwargs) -> bool:
        for call_name, call_args, call_kwargs in self.calls:
            if call_name != name:
                continue
            if call_args != args:
                continue
            if all(call_kwargs.get(k) == v for k, v in kwargs.items()):
                return True
        return False

    def assert_called_once_with(self, name: str, *args, **kwargs) -> None:
        matching = [
            (a, k)
            for call_name, a, k in self.calls
            if call_name == name and a == args
            and all(k.get(key) == value for key, value in kwargs.items())
        ]
        count = self.call_count(name)
        if count == 1 and matching:
            return
        expected = f"{name}{args!r}"
        if kwargs:
            expected += f" with {kwargs!r}"
        raise AssertionError(
            f"expected exactly one call to {expected}, "
            f"but {name!r} was called {count} time(s)"
        )


class Stub:
    def __init__(self, **script):
        self._script = {name: list(values) for name, values in script.items()}

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        if name not in self._script:
            raise UnexpectedCall(name, ())
        queue = self._script[name]

        def respond(*args, **kwargs):
            if not queue:
                raise UnexpectedCall(name, args)
            value = queue.pop(0)
            if isinstance(value, BaseException):
                raise value
            return value

        return respond


class FakeRepo:
    def __init__(self):
        self._rows: dict[str, dict] = {}

    def add(self, record: dict) -> None:
        record_id = record["id"]
        if record_id in self._rows:
            raise ValueError(f"duplicate id: {record_id!r}")
        self._rows[record_id] = copy.deepcopy(record)

    def get(self, record_id: str) -> dict | None:
        row = self._rows.get(record_id)
        return copy.deepcopy(row) if row is not None else None

    def list(self, **filters) -> list[dict]:
        rows = [
            copy.deepcopy(row)
            for row in self._rows.values()
            if all(row.get(k) == v for k, v in filters.items())
        ]
        return sorted(rows, key=lambda r: r["id"])

    def delete(self, record_id: str) -> bool:
        return self._rows.pop(record_id, None) is not None

    def count(self) -> int:
        return len(self._rows)
