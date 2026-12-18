"""context.py — put the useful 200 lines in the window, not the whole file."""

from __future__ import annotations

import math


def estimate_tokens(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    return math.ceil(len(text) / 4)


def dedupe(files: list[dict]) -> list[dict]:
    if not isinstance(files, list):
        raise ValueError("files must be a list")
    seen = set()
    result = []
    for item in files:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not item["path"]:
            raise ValueError("each file needs a path")
        if item["path"] in seen:
            continue
        seen.add(item["path"])
        result.append(dict(item))
    return result


def pack(files: list[dict], budget: int) -> dict:
    if isinstance(budget, bool) or not isinstance(budget, int) or budget <= 0:
        raise ValueError("budget must be a positive integer")
    unique = dedupe(files)
    for item in unique:
        if not isinstance(item.get("text"), str):
            raise ValueError("each file needs text")
        priority = item.get("priority", 0)
        if isinstance(priority, bool) or not isinstance(priority, (int, float)):
            raise ValueError("priority must be a number")
    ordered = sorted(unique, key=lambda item: (-item.get("priority", 0), item["path"]))
    included, skipped = [], []
    used = 0
    for item in ordered:
        cost = estimate_tokens(item["text"])
        if used + cost <= budget:
            included.append({"path": item["path"], "tokens": cost})
            used += cost
        else:
            skipped.append({"path": item["path"], "tokens": cost})
    return {"included": included, "skipped": skipped, "used": used, "budget": budget}


def chunk(text: str, max_tokens: int) -> list[str]:
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non-empty string")
    if isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or max_tokens <= 0:
        raise ValueError("max_tokens must be a positive integer")
    chunks, current = [], []
    used = 0
    for line in text.splitlines(keepends=True):
        cost = estimate_tokens(line)
        if current and used + cost > max_tokens:
            chunks.append("".join(current))
            current, used = [], 0
        current.append(line)
        used += cost
    if current:
        chunks.append("".join(current))
    return chunks
