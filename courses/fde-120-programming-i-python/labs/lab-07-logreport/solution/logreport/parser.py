"""Line parsing and file loading."""

import re
from dataclasses import dataclass
from pathlib import Path

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")
LINE_RE = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s+"
    r"(?P<level>DEBUG|INFO|WARN|ERROR)\s+"
    r"(?P<service>[A-Za-z0-9_.-]+):\s+"
    r"(?P<message>.+)$"
)


class LogError(Exception):
    """Raised when a file cannot be read as a log."""


@dataclass(frozen=True, slots=True)
class Entry:
    timestamp: str
    level: str
    service: str
    message: str

    def as_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "level": self.level,
            "service": self.service,
            "message": self.message,
        }


def parse_line(line: str) -> Entry | None:
    match = LINE_RE.match(line.strip())
    if match is None:
        return None
    return Entry(**match.groupdict())


def load(path: Path) -> tuple[list[Entry], int]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    entries: list[Entry] = []
    malformed = 0
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.strip():
            continue
        entry = parse_line(raw)
        if entry is None:
            malformed += 1
        else:
            entries.append(entry)
    if not entries and malformed == 0:
        raise LogError("no log lines")
    return entries, malformed
