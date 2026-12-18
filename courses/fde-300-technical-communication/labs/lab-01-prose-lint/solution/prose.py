"""prose.py — a small linter for documents a tired reader must act on."""

from __future__ import annotations

import re

WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")
ACRONYM = re.compile(r"\b[A-Z]{2,5}\b")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

COMMON = {
    "API", "URL", "HTTP", "HTTPS", "JSON", "CSV", "PDF", "SQL", "AWS",
    "CPU", "RAM", "UTC", "ID", "OK", "CI", "CD", "SDK", "CLI", "UI",
    "README", "YAML", "HTML", "DNS", "TLS", "SSH",
}

IRREGULAR = {
    "done", "made", "sent", "built", "written", "given", "taken", "found",
    "run", "held", "kept", "shown", "thrown", "seen", "known", "left",
}


def words(text: str) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    return [match.group(0).lower() for match in WORD.finditer(text)]


def word_count(text: str) -> int:
    return len(words(text))


def split_sentences(text: str) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    stripped = text.strip()
    if not stripped:
        return []
    return [part.strip() for part in SENTENCE_END.split(stripped) if part.strip()]


def long_sentences(text: str, limit: int = 20) -> list[tuple[str, int]]:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    return [
        (sentence, word_count(sentence))
        for sentence in split_sentences(text)
        if word_count(sentence) > limit
    ]


def passive_phrases(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z'\-]*", text)
    hits = []
    for index, token in enumerate(tokens[:-1]):
        lower = token.lower()
        following = tokens[index + 1].lower()
        if lower in {"was", "were", "is", "are", "been", "be", "being"}:
            if following.endswith("ed") or following in IRREGULAR:
                hits.append(f"{token} {tokens[index + 1]}")
    return hits


def jargon_hits(text: str, terms: list[str]) -> list[str]:
    if not isinstance(terms, list) or not all(isinstance(term, str) for term in terms):
        raise ValueError("terms must be a list of strings")
    lowered = text.lower()
    return [term for term in terms if re.search(rf"\b{re.escape(term.lower())}\b", lowered)]


def undefined_acronyms(text: str) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    defined = set()
    for match in re.finditer(r"\b([A-Z]{2,5})\s*\(([^)]+)\)", text):
        defined.add(match.group(1))
    for match in re.finditer(r"\(([A-Z]{2,5})\)", text):
        defined.add(match.group(1))
    found = set(ACRONYM.findall(text))
    return sorted(found - defined - COMMON)


def lint(text: str, sentence_limit: int = 20) -> dict:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    long = long_sentences(text, sentence_limit)
    passive = passive_phrases(text)
    acronyms = undefined_acronyms(text)
    sentences = split_sentences(text)
    return {
        "words": word_count(text),
        "sentences": len(sentences),
        "long_sentences": [sentence for sentence, _ in long],
        "passive": passive,
        "undefined_acronyms": acronyms,
        "clean": not long and not passive and not acronyms,
    }
