# Lab 3 — The runbook validator

**5 hours · 17 hidden tests · pass 70**

## Goal

Build `runbook.py`, which decides whether a runbook is safe to follow at 3 a.m. It checks the mandatory sections, unknown placeholders, steps without expected output, steps that bundle two actions, and destructive commands that are not marked irreversible.

## Required interface

```python
def headings(md) -> list[tuple[int, str]]
def sections(md) -> dict[str, str]
def steps(md) -> list[dict]           # {"number", "text"}
def placeholders(md) -> list[str]
def missing_sections(md) -> list[str]
def check(md) -> dict                 # {"steps", "problems", "ok"}
```

### Rules

- Required sections, matched by aliases in the heading text: purpose/trigger, pre-check, procedure/steps, verification/verify/success, rollback/undo, escalation/who to call.
- `steps` reads only the procedure section and accepts `1.` or `1)` numbering.
- `placeholders` returns the names inside `<LIKE_THIS>`.
- `check` problem codes:
  - `missing_sections` when any required section is absent;
  - `placeholders` when any placeholder remains;
  - `no_expected_output:N` when a step contains a backticked command but no word "expected";
  - `multi_action:N` when a step contains two or more backticked commands and the word "and";
  - `unmarked_destructive:N` when a step contains drop/delete/truncate/remove/destroy/revoke but not "irreversible".
- `ok` is true only when `problems` is empty. Non-string input raises `ValueError`.

## What the hidden tests check

- Section and step extraction, including `1)` numbering and ignoring later sections.
- Placeholder extraction and the full list of missing sections for a bare document.
- A complete runbook passes with zero problems.
- Each failure mode is detected with the right step number.
- A destructive step marked "irreversible" is accepted.
- Step counting and non-string rejection.

:::terminal
$ python -c "import runbook; print(runbook.check(open('runbooks/restart-worker.md').read()))"
{'steps': 2, 'problems': [], 'ok': True}
:::

:::checklist
- I wrote a runbook for a real failure and validated it.
- Every command step has an expected output.
- I marked the point of no return explicitly.
- Someone else followed it without asking me a question.
:::
