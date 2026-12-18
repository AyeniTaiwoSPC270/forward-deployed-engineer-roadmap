"""Aggregations over parsed entries."""

from collections import Counter

from .parser import LEVELS, Entry


class Report:
    def __init__(self, entries: list[Entry], malformed: int = 0, source: str = ""):
        self.entries = list(entries)
        self.malformed = malformed
        self.source = source

    def __len__(self) -> int:
        return len(self.entries)

    def counts(self) -> dict[str, int]:
        seen = Counter(e.level for e in self.entries)
        return {level: seen.get(level, 0) for level in LEVELS}

    def errors(self) -> list[Entry]:
        return [e for e in self.entries if e.level == "ERROR"]

    def services(self) -> list[tuple[str, int]]:
        seen = Counter(e.service for e in self.entries)
        return sorted(seen.items(), key=lambda pair: (-pair[1], pair[0]))

    def top_messages(self, limit: int = 3) -> list[tuple[str, int]]:
        seen = Counter(e.message.strip() for e in self.entries if e.level in ("WARN", "ERROR"))
        ranked = sorted(seen.items(), key=lambda pair: (-pair[1], pair[0]))
        return ranked[:limit]

    def as_dict(self, limit: int = 3) -> dict:
        return {
            "source": self.source,
            "lines": len(self.entries) + self.malformed,
            "parsed": len(self.entries),
            "malformed": self.malformed,
            "levels": self.counts(),
            "errors": len(self.errors()),
            "top": [{"message": m, "count": c} for m, c in self.top_messages(limit)],
            "services": {name: count for name, count in self.services()},
        }
