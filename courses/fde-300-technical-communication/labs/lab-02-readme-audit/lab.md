# Lab 2 — The README audit

**4 hours · 18 hidden tests · pass 70**

## Goal

Build `readme.py`, which parses a README and answers the only question that matters: can a stranger follow it to a running system? The audit checks required sections, code-fence integrity, TODO markers, bare commands, and relative links.

## Required interface

```python
def headings(md) -> list[tuple[int, str]]
def sections(md) -> dict[str, str]
def code_blocks(md) -> list[dict]     # {"lang", "code", "closed"}
def links(md) -> list[tuple[str, str]]
def has_section(md, name) -> bool
def todo_markers(md) -> list[str]
def commands_without_prompt(md) -> list[str]
def audit(md) -> dict
```

### Rules

- Headings are ATX (`#` to `######`) and must be ignored inside fenced code blocks.
- `sections` keys are lowercased heading titles; a section runs to the next heading or the end.
- `code_blocks` tracks opening and closing fences; an unclosed block is returned with `closed: False`.
- `links` extracts `[text](url)` pairs, including images and anchors.
- `has_section` is a case-insensitive substring match on heading titles and rejects an empty name.
- `todo_markers` finds TODO, TBD, FIXME, XXX as whole words.
- `commands_without_prompt` scans bash/sh/shell/plain fences for lines beginning with common tools (`pip`, `npm`, `git`, `python`, `docker`, `make`, `curl`) that are neither commented nor prefixed with `$`.
- `audit` requires sections matching install, run, and test; returns `headings`, `missing_sections`, `unclosed_code_blocks`, `todos`, `bare_commands`, `relative_links`, and `ok` (no missing sections, no unclosed blocks, no TODO markers).
- Non-string input raises `ValueError`.

## What the hidden tests check

- Heading parsing with a `#` inside a fence, and section bodies.
- Closed and unclosed code blocks, language capture, and link extraction.
- Case-insensitive section lookup and the empty-name rejection.
- TODO detection and bare-command detection, including the non-shell fence exclusion.
- A good README audits clean; a bare one lists all three missing sections.
- `relative_links` excludes http(s), anchors, and mailto.

:::terminal
$ python -c "import readme; print(readme.audit(open('README.md').read())['missing_sections'])"
[]
:::

:::checklist
- I ran the audit on a real README and fixed what it found.
- I know why every command in a README should show its prompt or a comment.
- I can explain the 30-minute clone-to-running test.
:::
