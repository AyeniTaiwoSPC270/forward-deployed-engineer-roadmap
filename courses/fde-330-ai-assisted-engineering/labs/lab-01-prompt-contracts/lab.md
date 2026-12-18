# Lab 1 — Prompt contracts

**3 hours · 15 hidden tests · pass 70**

Build `prompts.py`: extract and render template variables, lint a request for the failures that produce bad code, and scan retrieved text for instruction injection.

## Interface

```python
def extract_variables(template) -> list[str]
def render(template, values) -> str
def lint_prompt(text) -> list[str]
def scan_injection(text) -> list[str]
```

## Rules

- Placeholders are `{lower_snake_case}`; unbalanced or invalid braces raise. Variables are unique and sorted.
- `render` raises when a value is missing, naming every missing key; extra values are ignored.
- `lint_prompt` flags vague goals (improve, better, clean up, somehow, make it nice, optimise), a missing definition of done (no "test" or "acceptance"), and a missing explicit interface or placeholder.
- `scan_injection` returns the matched patterns in a fixed order; matching is case-insensitive.

## Tests check

Extraction and deduplication, unbalanced braces, empty input, rendering and missing values, extra values, all three lint rules and their pass cases, injection detection and clean text, and non-string rejection.

:::checklist
- The request has a goal, an interface, and a check.
- Retrieved text is treated as untrusted.
- I corrected the prompt, not just the output.
:::
