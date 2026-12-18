# Lab 2 — Semantic audit

**4 hours · 19 hidden tests · pass 70**

Build `semantics.py` with `html.parser`: extract headings, images, buttons, and labelled inputs, then audit the structural defects an automated tool can catch.

## Interface

```python
def headings(html) -> list[dict]       # {"level", "text"}
def images(html) -> list[dict]         # {"src", "alt" or None}
def buttons(html) -> list[dict]        # {"text", "aria_label", "title"}
def inputs(html) -> list[dict]         # + {"labelled": bool}
def audit(html) -> dict                # counts, problems, ok
```

## Rules

- Heading text concatenates inline text (`Hello <em>world</em>` → `Hello world`).
- `alt=""` is valid (decorative); a missing `alt` attribute is `None` and a defect.
- An input is labelled when it has `aria-label` or a `<label for>` matching its `id`. Hidden/submit/button/reset inputs are exempt.
- A button needs visible text, `aria-label`, or `title`.
- `audit` problems: `no_h1`, `multiple_h1`, `heading_skip:N->M`, `image_missing_alt`, `button_missing_name`, `input_missing_label`, `div_button` (div with `onclick` or `role="button"`).
- Non-string input raises `ValueError`.

## Tests check

Heading and inline text extraction, alt handling, aria labels, label association, input exemptions, every audit code, counts, and the clean page.

:::checklist
- I ran the audit on a real page and fixed one defect.
- I know what automated checks cannot find.
- I tested the keyboard path, not only the markup.
:::
