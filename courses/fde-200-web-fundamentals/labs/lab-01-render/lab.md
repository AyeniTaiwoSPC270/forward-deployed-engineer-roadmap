# Lab 1 — Render a page from data

**4 hours · 17 hidden tests · pass 70**

## Goal

Build `render.py`, which turns a JSON description of a page into semantic HTML with the accessibility guarantees enforced rather than hoped for: one `h1`, a `main#main`, a skip link, `alt` on every image, a label for every field, and all text escaped.

## Required interface

```
python render.py <data.json> <out.html>
```

```json
{"site": "Acme", "title": "Invoices — Acme", "lang": "en",
 "heading": "Invoices", "intro": "Waiting for approval.",
 "items": [{"name": "Order #1042", "href": "/m/1"}],
 "images": [{"src": "/logo.png", "alt": "Acme", "width": 32, "height": 32}],
 "form": {"action": "/invoices",
          "fields": [{"name": "Amount (USD)", "label": "Amount", "type": "number", "required": true}]}}
```

stdout: `{"op":"render","bytes":n}` (UTF-8 length). The document needs `<!doctype html>`, `html[lang]`, charset and viewport metas, `title`, skip link to `#main`, `header`, `main#main`, exactly one `h1`, `footer`, a `ul` of links, one `img` per image, and a `form` with `label[for]` for each control.

Rules: standard library only; `html.escape` for every value; ids are slugs of field names (`Amount (USD)` → `amount-usd`); `alt` must be present but may be empty; exit `0` ok, `64` usage, `65` bad input; errors to stderr with empty stdout.

## Errors

Missing arguments → 64. Invalid JSON, missing `title`/`lang`/`heading`/`intro`, non-list `items`/`images`, an image without an `alt` key, or an empty `form.fields` → 65.

## Acceptance criteria

1. Skeleton: doctype, lang, metas, title, landmarks, one `h1`, skip link.
2. One `li > a` per item, with the given `href`.
3. `alt` always present; dimensions only when both are given.
4. Every control has a matching `label[for]`, `required` where asked, `textarea` for that type.
5. `<script>` in any value appears escaped in the file and never as a tag.
6. Exact exit codes; empty stdout on failure.

## Marking

Skeleton 20 · lists/images 20 · forms 20 · escaping and empty collections 25 · validation 15.

## Hint ladder

1. Collect lines in a list, join once.
2. Escape at the boundary; `quote=True` inside attributes.
3. Slug: lowercase, non-alphanumerics to `-`, collapse, strip.
4. Emit the label immediately before its control.
5. Check `"alt" in image`, not truthiness.
6. Verify by parsing the output, not by reading it.

## Fixtures

`fixtures/page.json` — a complete page with two items, one image and three fields.

## Professional detail

Rendering is where untrusted text becomes markup: escaping is the default, and the audit parses the result rather than trusting the eye.
