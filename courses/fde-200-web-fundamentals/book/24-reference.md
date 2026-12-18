# Elements, properties, and the checklist

> The page you come back to when you cannot remember whether it is `aria-describedby` or `aria-description`, or what `flex-basis: auto` resolves to.

## Document skeleton

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page — Site</title>
  <meta name="description" content="One sentence.">
  <link rel="stylesheet" href="/styles.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header>…</header>
  <main id="main">…</main>
  <footer>…</footer>
</body>
</html>
```

## Elements by purpose

| Purpose | Element |
|---|---|
| site header / footer | `header` / `footer` |
| navigation | `nav` + `aria-label` when repeated |
| main content | `main`, exactly one |
| thematic section | `section` + heading |
| tangential content | `aside` |
| heading levels 1–6 | `h1`…`h6`, no skips |
| paragraph, emphasis | `p`, `strong` (importance), `em` (stress) |
| unordered / ordered list | `ul` / `ol` + `li` |
| description list | `dl` + `dt` + `dd` |
| quotation | `blockquote` + `cite` |
| figure with caption | `figure` + `figcaption` |
| code, keyboard, sample output | `code`, `kbd`, `samp` |
| line break, thematic break | `br`, `hr` |
| link / button / submit | `a[href]` / `button[type=button]` / `button[type=submit]` |
| form, label, fieldset | `form`, `label[for]`, `fieldset` + `legend` |
| text, email, number, date, file | `input[type=…]` |
| long text | `textarea` |
| choice list | `select` + `option` |
| tabular data | `table` + `caption` + `thead`/`tbody` + `th[scope]` |
| image / decorative image | `img[alt="…"]` / `img[alt=""]` |
| inline frame | `iframe[title]` |
| disclosure | `details` + `summary` |
| dialog | `dialog` + `.showModal()` |

## Attributes that matter

| Attribute | On | Effect |
|---|---|---|
| `lang` | `html`, any element | pronunciation, hyphenation |
| `alt` | `img` | accessible name; empty means decorative |
| `for` | `label` | associates with `id` |
| `name` | form controls | key in submitted data |
| `required`, `min`, `max`, `step`, `pattern`, `minlength`, `maxlength` | inputs | native validation |
| `type` | `input`, `button` | behaviour and keyboard |
| `autocomplete` | inputs | browser autofill; `off` for secrets |
| `aria-label`, `aria-labelledby`, `aria-describedby` | any | accessible name and description |
| `aria-expanded`, `aria-controls` | disclosure buttons | state of a controlled region |
| `aria-live="polite"`, `role="alert"` | status regions | announcement of changes |
| `aria-hidden="true"` | decorative nodes | removed from the a11y tree |
| `hidden` | any | not rendered |
| `inert` | containers | not focusable or clickable |
| `loading="lazy"` | `img`, `iframe` | defer offscreen loading |
| `fetchpriority="high"` | `img`, `link` | raise priority for the LCP image |
| `rel="noopener"` | `a[target=_blank]` | prevent `window.opener` access |
| `defer` | `script` | execute after parsing, in order |
| `async` | `script` | execute when ready, unordered |

## The box model

```
content-box:  visible = width + padding + border
              occupied = visible + margin
border-box:   content = width − padding − border
              visible = width
              occupied = visible + margin
```

Vertical margins collapse (adjacent siblings, parent/first child, parent/last child, empty boxes) to the larger value; flex/grid containers disable collapsing. Horizontal margins never collapse. Negative margins collapse to the more negative.

## Flexbox quick reference

| Property | Values |
|---|---|
| `display` | `flex`, `inline-flex` |
| `flex-direction` | `row`, `row-reverse`, `column`, `column-reverse` |
| `flex-wrap` | `nowrap`, `wrap`, `wrap-reverse` |
| `justify-content` | `flex-start`, `center`, `flex-end`, `space-between`, `space-around`, `space-evenly` |
| `align-items` | `stretch`, `flex-start`, `center`, `flex-end`, `baseline` |
| `align-content` | distribution of wrapped lines |
| `gap` | row/column gap, no edge spacing |
| `flex` | `grow shrink basis`: `1` = `1 1 0%`, `auto` = `1 1 auto`, `none` = `0 0 auto` |
| `min-width` | `auto` by default on flex items — set `0` to allow shrinking |

Distribution: `free = container − gaps − Σbasis`; grow adds `free × grow_i / Σgrow`; shrink removes `|free| × (shrink_i × basis_i) / Σ(shrink × basis)`.

## Grid quick reference

| Property | Values |
|---|---|
| `grid-template-columns` | `repeat(3, 1fr)`, `repeat(auto-fit, minmax(240px, 1fr))` |
| `grid-template-areas` | ASCII layout + `grid-area` on children |
| `gap` | track spacing |
| `grid-column` | `1 / 3`, `span 2` |
| `grid-auto-flow` | `row`, `column`, `dense` |
| `place-items` | shorthand for align/justify-items |

## Specificity

`(ids, classes/attributes/pseudo-classes, types/pseudo-elements)`, compared left to right.

```
#id  (1,0,0)
.class:hover  (0,2,0)
p.note  (0,1,1)
div > a  (0,0,2)
*  (0,0,0)
:where(…)  (0,0,0)      :is(…) takes its most specific argument
```

Cascade order: UA normal < user normal < author normal < animations < author `!important` < user `!important` < UA `!important` < transitions. Inline styles outrank author rules but not author `!important`.

## HTTP reference

| Status | Meaning |
|---|---|
| 200 / 201 / 204 | ok / created / no content |
| 301 / 302 / 304 / 307 / 308 | moved permanently / found / not modified / temporary preserve method / permanent preserve method |
| 400 / 401 / 403 / 404 | bad request / unauthenticated / forbidden / not found |
| 409 / 422 / 429 | conflict / unprocessable / too many requests |
| 500 / 502 / 503 / 504 | server error / bad gateway / unavailable / gateway timeout |

| Header | Meaning |
|---|---|
| `Cache-Control: max-age=N` | fresh for N seconds |
| `Cache-Control: no-cache` | store, revalidate before use |
| `Cache-Control: no-store` | do not store |
| `ETag` + `If-None-Match` | validator → 304 |
| `Access-Control-Allow-Origin` | CORS permission |
| `Content-Security-Policy` | restricts scripts and sources |
| `Vary` | cache key depends on a request header |

## Contrast

```
channel: c ≤ 0.03928 ? c/12.92 : ((c + 0.055)/1.055)^2.4
L = 0.2126·R + 0.7152·G + 0.0722·B
ratio = (L_light + 0.05) / (L_dark + 0.05)
```

4.5 : 1 body text · 3 : 1 large text and UI edges.

## The shipping checklist

- [ ] unique title and meta description
- [ ] `lang` and viewport meta
- [ ] one `main`, one `h1`, no skipped levels
- [ ] every image has `alt`; decorative ones empty
- [ ] every input has a label; errors associated
- [ ] keyboard reaches and activates everything; focus visible
- [ ] contrast passes; 200% zoom and 320 px work
- [ ] `prefers-reduced-motion` respected
- [ ] no console errors; API failure and empty states designed
- [ ] scripts deferred; LCP image preloaded with dimensions
- [ ] performance budget met; bundle delta recorded
- [ ] hashed assets with long `Cache-Control`
- [ ] server-side validation mirrors the client
- [ ] security headers set; rollback documented

:::resources
WATCH | Elements, properties, and the checklist — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+elements+properties+checklist | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
