"""Solution for FDE-120 Lab 1 — traceback triage."""

PUNCTUATION = ".,!?;:\"'()"


def parse_quantity(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError(f"not an integer: {text!r}")
    cleaned = text.strip().replace("_", "")
    if not cleaned:
        raise ValueError(f"not an integer: {text!r}")
    try:
        return int(cleaned)
    except ValueError:
        raise ValueError(f"not an integer: {text!r}") from None


def mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return float(sum(values) / len(values))


def append_tag(tags: list[str] | None, tag: str) -> list[str]:
    if tags is None:
        return [tag]
    return list(tags) + [tag]


def count_words(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for raw in text.lower().split():
        token = raw.strip(PUNCTUATION)
        if not token:
            continue
        counts[token] = counts.get(token, 0) + 1
    return counts


def setting(config: dict, key: str, default=None):
    current = config
    for part in key.split("."):
        if not isinstance(current, dict) or part not in current:
            return default
        current = current[part]
    return current


def safe_divide(total: float, count: int) -> float:
    if count == 0:
        return 0.0
    return round(total / count, 6)
