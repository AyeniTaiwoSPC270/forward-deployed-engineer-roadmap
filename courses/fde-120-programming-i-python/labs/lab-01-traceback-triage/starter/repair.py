"""Starter file for FDE-120 Lab 1.

Six functions, all broken in ways a colleague can trigger in an afternoon.
Copy this file to submission/repair.py and fix the behaviour. Do not change
the names or the signatures.
"""


def parse_quantity(text: str) -> int:
    cleaned = text.strip().replace("_", "")
    return int(cleaned)


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def append_tag(tags: list[str] = [], tag: str = "") -> list[str]:
    tags.append(tag)
    return tags


def count_words(text: str) -> dict[str, int]:
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def setting(config: dict, key: str, default=None):
    return config.get(key, default)


def safe_divide(total: float, count: int) -> float:
    return total / count
