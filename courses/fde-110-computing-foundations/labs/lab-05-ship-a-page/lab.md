# Lab 5 — Ship a page, then measure it

**Time:** 3 hours · **Weight:** 20% of the lab mark · **Due:** Saturday of week 8

## Goal

Build a three-page static site by hand — no framework, no build step — serve it locally, expose it
with a tunnel, and record what the network said. Then submit both the site and the measurements.

The point is not the design. The point is that "it works" becomes three numbers you can quote:
status, time to first byte, bytes transferred.

## What to submit

```
submission/
├── site/
│   ├── index.html
│   ├── about.html
│   ├── 404.html
│   └── style.css
├── measure.tsv
└── notes.md
```

`site/` must work opened directly from disk **and** served by a static server: only relative
paths, no `file://` or `http://localhost` in links.

## The page requirements

An accessible, tiny page. Tests check structure, not taste.

1. `<!doctype html>`, `<html lang="en">`, `<meta charset="utf-8">`,
   `<meta name="viewport" content="width=device-width, initial-scale=1">`.
2. A `<title>` of 10–70 characters, and a `<meta name="description">` of at least 40 characters.
3. Exactly one `<h1>` per page; `<h2>` used below it, never a heading level skipped.
4. `<header>`, `<nav>` with at least two links, `<main>`, `<footer>` on every page.
5. Every `<img>` has a non-empty `alt`. If you use no images, that is fine.
6. A single linked stylesheet: `<link rel="stylesheet" href="style.css">`.
7. No inline `style="..."` attributes and no `<font>`/`<center>`.
8. Every internal `href` and `src` resolves to a file that exists in `site/`.
9. The whole site is under 200 KB.
10. `404.html` links back to `index.html`.

## measure.tsv

Serve the site (`python -m http.server 8000`), expose it (`ssh -R` to a tunnel, or a service),
and measure each page three times with `curl`:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w "%{http_code}\t%{time_starttransfer}\t%{size_download}\n" \
    http://localhost:8000/index.html
done
```

`measure.tsv` has a header line and nine data rows — three pages × three loads:

```
url	status	ttfb_ms	bytes
/index.html	200	3	4120
```

- `ttfb_ms` is a number with up to three decimal places, or an integer;
- `bytes` is an integer greater than zero;
- every `status` is `200` (a 404 page served as 200 is a failed lab — say so in `notes.md` if
  your server cannot produce a real 404);
- `url` starts with `/`.

## notes.md

At least 200 words covering: what you served, how you exposed it, the three measurements for the
home page, which page is slowest and why you think so, and one thing you would change to make the
page smaller or faster. Include the exact command you used for the tunnel.

## Acceptance criteria

All ten page requirements, a valid `measure.tsv` with nine rows, and `notes.md` at the required
length. The site must load without a network connection.

## How it is marked

| Criterion | Points |
|---|---|
| Valid, complete HTML on all three pages | 25 |
| Semantics, headings, alt text | 20 |
| Working internal links, no dead ends | 20 |
| Stylesheet linked, no inline styles | 10 |
| `measure.tsv` valid and consistent | 15 |
| `notes.md` explains the measurements | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Copy `index.html` to `about.html` and edit** — a shared stylesheet means one change updates
   every page. Duplicating CSS is how sites drift.
2. **`href="index.html"`, not `href="/index.html"`.** A leading slash breaks `file://` opening
   and breaks the site if it is ever served from a subpath.
3. **Check links by clicking them.** The tests check that files exist; only you can check that the
   target is the page you meant.
4. **`curl -w` needs a literal tab**: use `-w "%{http_code}\t..."` with a real backslash-t inside
   double quotes — curl expands `\t` itself.
5. **Nine rows, not three.** Three loads per page is how you see variance; a single measurement
   is an anecdote.
6. **If your tunnel gives HTTPS only**, measure the tunnel URL and say so in `notes.md`.

## The professional detail

"I deployed it" is a claim. "It returns 200 in 34 ms with 4 KB over the wire, from this URL" is
evidence. This lab is the smallest possible version of the reporting an FDE does after every
change — and the habit of measuring before and after is what separates tuning from guessing.
