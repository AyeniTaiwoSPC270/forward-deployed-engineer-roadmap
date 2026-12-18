# What the browser actually does

> A page is not a file the browser "shows". It is bytes the browser parses into two trees, then paints. Every layout bug and every slow page is a consequence of that pipeline.

You already know how to write a web page. This course is about what happens after you press Enter, because that is where the bugs are: a heading that is not a heading to a screen reader, a `div` that will not centre, a click that fires twice, a page that takes four seconds because of one font.

## The pipeline, in order

1. **DNS and connection.** The name becomes an IP; TCP and TLS are established. (FDE-110 covered this.)
2. **Request.** `GET /index.html` with headers: `Host`, `Accept`, `User-Agent`, cookies.
3. **Response.** Status, headers (`Content-Type: text/html; charset=utf-8`), body.
4. **Parsing.** The HTML is tokenised and turned into the **DOM** — a tree of nodes.
5. **Style.** Each CSS rule is matched against the DOM; the result is a **computed style** for every element.
6. **Layout.** Every element gets a box: x, y, width, height. This is where the cascade becomes pixels.
7. **Paint and composite.** Pixels are drawn into layers and composited by the GPU.
8. **Script.** JavaScript runs between and during those steps, and can change the trees, forcing a re-layout.

The two trees are the important idea. **DOM** is structure and content; **CSSOM** is the rules; together they produce the **render tree** of visible boxes. An element with `display: none` is in the DOM and absent from the render tree — which is why `querySelector` finds it and a screenshot does not.

## The parsing is forgiving, which is the first trap

HTML is not XML. Unclosed tags, a `<p>` inside a `<p>`, a `<div>` inside a `<span>`: the parser fixes them with rules written down in the specification, and it does not tell you. The DOM you get may not be the DOM you wrote.

```html
<p>one<p>two
```

becomes two sibling paragraphs, not a nested one. And:

```html
<table><div>hello</div></table>
```

moves the `div` before the table. This is why "it looked fine in the browser" is not evidence about the structure, and why the Elements panel is the source of truth: **it shows the parsed DOM, not your source file**.

:::box "Three things the parser will change without asking"
1. Unclosed elements are closed at the point the grammar requires.
2. Elements with content models (a `p`, a `ul`, a `table`) reject disallowed children, and the parser relocates them.
3. Whitespace is text; inline formatting collapses it in rendering, but it is still there in the DOM.
:::

## The request you did not write

Every page also fetches more than the HTML. A typical document pulls a stylesheet, a script, fonts, images. Each is a request with its own cost, and the browser's default behaviour is worth knowing:

- `<link rel="stylesheet">` in `<head>` **blocks rendering**: the browser will not paint until it has the CSS, because painting with the wrong styles is worse than waiting.
- `<script>` without `defer` **blocks parsing**: the HTML parser stops, fetches, executes, then continues. A script that queries a later element finds nothing.
- `<script defer>` downloads in parallel and executes after parsing, in order. This is the default you want.
- `<script async>` executes as soon as it arrives, in no guaranteed order — fine for analytics, wrong for anything with dependencies.
- `<img>` without `width`/`height` causes a layout shift when it loads.

That list is the whole of "why is my page slow", before any optimisation: render-blocking CSS, parser-blocking scripts, missing dimensions, and fonts.

## The document skeleton that avoids most of it

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Invoices — Acme Support</title>
  <link rel="stylesheet" href="/styles.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <header>…</header>
  <main>…</main>
</body>
</html>
```

Each line earns its place. `<!doctype html>` selects standards mode; without it the browser uses quirks mode and the box model changes. `lang` drives pronunciation and hyphenation. `charset` must be in the first 1024 bytes or the parser may guess wrong and mangle non-ASCII. `viewport` is what makes the page width equal the device width on a phone; without it, mobile browsers render at 980 px and zoom out. The `title` is the link text in a search result and the tab label.

## What "renders correctly" means

A page renders correctly when, at a given viewport, the DOM has the intended structure, the computed styles match the intent, the boxes are where they should be, and the interactive parts work with a keyboard and a screen reader. Four claims, four different checks, and only the third is visible in a screenshot.

That is why this course builds tools. In the labs you will parse HTML into a tree, resolve the cascade, compute boxes, propagate events and audit a page — the same four checks, in Python, so that "it looks right" becomes "it is right, and here is the report".

:::practice "Look at the pipeline in your own browser"
1. Open any page, open DevTools, and in the Elements panel find one element whose DOM position differs from what you would have guessed from the source. Explain which parser rule did it.
2. In the Network panel, reload with cache disabled. List the render-blocking resources and the parser-blocking scripts, with their sizes.
3. Disable JavaScript and reload. What still works? That is your baseline for progressive enhancement.
4. Resize to 360 px wide. Which elements overflow, and is it a width or a `min-width` problem?
:::

The rest of this book is that pipeline, one stage at a time. Start with the document, because structure is the part every other stage depends on — and the part that is cheapest to get right.

:::resources
WATCH | What the browser actually does — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+browser | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
