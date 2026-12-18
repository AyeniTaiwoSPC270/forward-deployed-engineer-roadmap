# Lab 8 — Audit a page

**6 hours · 22 hidden tests · pass 70**

## Goal

Build `audit.py`: the mechanical accessibility checks from chapter 4, plus the contrast formula. It is the tool you run in CI before a customer sees a page.

## Required interface

```
python audit.py <page.html>
python audit.py contrast <foreground> <background>
```

Audit output: `{"issues": [{"rule": "...", "detail": "..."}], "count": n}` sorted by rule then detail.

| Rule | Fires when |
|---|---|
| `html-lang-missing` | `<html>` has no `lang` |
| `title-missing` | no `<title>` text |
| `main-missing` / `main-multiple` | zero / more than one `<main>` |
| `h1-count` | not exactly one `<h1>` |
| `heading-skip` | a heading jumps by more than one level |
| `img-missing-alt` | `<img>` without an `alt` attribute (empty is fine) |
| `control-missing-label` | input/select/textarea with no label, no `aria-label`, no `aria-labelledby`; hidden inputs exempt |
| `link-empty` | `<a>` with no text |
| `link-generic-text` | text is "click here", "here", "read more", "more", "link" |

Contrast output: `{"ratio": 4.54, "passes_normal": true, "passes_large": true, "passes_ui": true}` for `#767676` on `#ffffff`.

## Rules

- Standard library only; `html.parser` is the parser.
- Escape decoding is on (`convert_charrefs=True`): text is compared after entities are decoded.
- Rules sort deterministically; ties by detail.
- Exit `0` ok, `64` usage, `65` bad input (unreadable file, colour not `#rrggbb`).

## Acceptance criteria

1. A clean page reports zero issues.
2. Missing lang, title, main, `h1` count, heading skip, image alt, control label, generic link text each fire the right rule with a useful detail.
3. `aria-label` satisfies the label rule; `type="hidden"` is exempt.
4. Issues are sorted.
5. Contrast: `#767676` on white is 4.54 and passes normal; `#777777` is 4.48 and fails normal but passes large; black on white is 21.0.
6. Exit codes exact.

## Marking

Audit rules 45 · label exemptions and `aria-label` 15 · sorting 5 · contrast 20 · validation 15.

## Hint ladder

1. One `HTMLParser` subclass collecting: lang, title text, headings, images, controls, `label[for]`, links and their text.
2. Track link text by index; `handle_data` appends to the current open link.
3. Label present if `control.id in label_for`, or `aria-label`/`aria-labelledby`, or a wrapping label exists.
4. Heading skip compares consecutive levels in document order.
5. Contrast: linearise each channel, then luminance, then `(L1+0.05)/(L2+0.05)`.
6. Sort issues at the end, not during collection.

## Fixtures

`fixtures/broken.html` — missing alt, a heading skip, an unlabelled input, and a generic link.

## Professional detail

Automated checks catch the mechanical 30–40% of accessibility problems; the rest need a keyboard and a screen reader. Running this in CI makes the mechanical part non-negotiable, which is exactly the right split.
