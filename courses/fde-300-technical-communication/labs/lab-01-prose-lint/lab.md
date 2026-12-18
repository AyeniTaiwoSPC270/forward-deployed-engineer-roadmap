# Lab 1 — The prose linter

**4 hours · 21 hidden tests · pass 70**

## Goal

Build `prose.py`, a linter for documents that someone must act on under pressure. It finds the three defects that most often make a procedure ambiguous: sentences too long to hold in working memory, passive constructions that hide who acts, and acronyms the reader has never seen.

## Required interface

```python
def words(text) -> list[str]              # lowercase word tokens
def word_count(text) -> int
def split_sentences(text) -> list[str]    # split on . ! ?
def long_sentences(text, limit=20) -> list[tuple[str, int]]
def passive_phrases(text) -> list[str]
def jargon_hits(text, terms) -> list[str]
def undefined_acronyms(text) -> list[str]
def lint(text, sentence_limit=20) -> dict
```

### Rules

- `long_sentences` returns the sentence and its word count when the count exceeds `limit`; limit must be a positive integer.
- `passive_phrases` matches a form of *to be* (was, were, is, are, been, be, being) followed by a word ending in `ed` or an irregular participle from the module's list. It returns the matched pair, e.g. `"was written"`.
- `jargon_hits` is case-insensitive and whole-word, preserves the order of `terms`, and rejects a non-list.
- `undefined_acronyms` finds uppercase tokens of 2–5 letters that are not defined as `XYZ (Full Name)` or `(XYZ)`, and excludes a small list of universally known terms (API, URL, HTTP, JSON, SQL, UTC, …).
- `lint` returns `words`, `sentences`, `long_sentences` (text only), `passive`, `undefined_acronyms`, and `clean` (true only when all three lists are empty).
- Any non-string input raises `ValueError`.

## What the hidden tests check

- Tokenisation and sentence splitting, including an empty string.
- The long-sentence boundary: exactly at the limit is not flagged, one over is.
- Passive detection for regular (`was written`) and irregular (`were sent`) forms, and no false positive on `is healthy` or active voice.
- Acronyms in both definition forms, the common-term exclusion, and an unknown acronym.
- A clean lint result and a document with every defect at once.
- Rejections: limit 0, non-list terms, non-string text.

:::terminal
$ python -c "import prose; print(prose.lint('The write was done by the RAG service.'))"
{'words': 8, 'sentences': 1, ...}
:::

:::checklist
- I can explain why a 30-word sentence is a defect in a runbook but not in an essay.
- I know what passive voice hides, and when it is the right choice.
- My linter has no false positive on ordinary active prose.
:::
