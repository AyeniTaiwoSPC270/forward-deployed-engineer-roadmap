# Lab 1 — Coding interviews

**3 hours · 15 hidden tests · pass 70**

Build `interviews.py`: turn tagged notes into per-theme counts by participant, decide whether a theme is a pattern, find themes you did not expect, and pull the quotes.

## Interface

```python
THEMES = {"trigger", "workaround", "cost", "stakeholder", "failure"}
def code_notes(notes) -> dict
def is_pattern(coded, total_participants, threshold=0.5) -> bool
def unexpected(coded, expected) -> list[str]
def quotes_for(notes, theme) -> list[str]
```

## Rules

- Every note is `{participant, tags, text?}`; participant non-empty, tags a non-empty list of known themes, unknown themes raise.
- Counts are per participant, not per tag: the same theme twice in one note counts once.
- Output always contains every theme, with `count` and a sorted `participants` list.
- `is_pattern` compares distinct participants ÷ total against the threshold.
- `unexpected` returns non-empty themes outside the expected set, sorted.
- `quotes_for` requires non-empty text on matching notes.

## Tests check

Participant counts, duplicate tags, the full theme set, unknown theme and empty participant rejection, threshold at and below, zero participants, bad threshold, unexpected themes, quote extraction, and missing text.

:::checklist
- Every quote can be traced to a participant and a date.
- I kept the contradicting quotes.
- I know which theme came from one person only.
:::
