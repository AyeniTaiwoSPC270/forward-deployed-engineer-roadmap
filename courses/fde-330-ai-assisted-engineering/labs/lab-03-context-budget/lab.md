# Lab 3 — Context budget

**3 hours · 14 hidden tests · pass 70**

Build `context.py`: estimate tokens, deduplicate files by path, pack the highest-priority files that fit a budget, and chunk long text on line boundaries.

## Interface

```python
def estimate_tokens(text) -> int
def dedupe(files) -> list[dict]
def pack(files, budget) -> dict
def chunk(text, max_tokens) -> list[str]
```

## Rules

- Token estimate is `ceil(characters ÷ 4)`.
- Every file has a non-empty `path`; duplicates keep the first occurrence.
- `pack` sorts by priority descending then path, includes while the budget allows, and reports `included`, `skipped`, `used`, `budget`. It never exceeds the budget.
- `chunk` splits on lines, keeps every character, and allows one over-budget chunk only when a single line exceeds the limit.

## Tests check

Estimates and rounding, dedupe, priority ordering, overflow skip, zero-fit, used total, budget validation, chunk reconstruction, an oversized single line, and empty/limit validation.

:::checklist
- The window holds the task and the interfaces, not the whole repo.
- No secrets or customer data in the prompt.
- I verified the files the retrieval returned.
:::
