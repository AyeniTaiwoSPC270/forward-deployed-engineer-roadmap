# Semantic HTML, and the tree underneath

> A `div` with a click handler is not a button. It is a picture of a button that keyboard users cannot press. Semantics are the difference between a document and a SCREENSHOT of a document.

Semantic HTML is often taught as a list of tags to memorise. It is better understood as a contract: each element promises a role, a keyboard behaviour and a default style, and the browser, the screen reader and the search engine all rely on that promise.

## The tree

Every element is a node with a parent, children and attributes. Text is a node too. The browser builds this tree from your tokens, and everything else — CSS matching, event propagation, accessibility — walks it.

```html
<main id="inbox">
  <h1>Inbox</h1>
  <ul class="messages">
    <li><a href="/m/1">Order #1042</a></li>
  </ul>
</main>
```

The tree is `main > (h1, ul > li > a)`. The selector `.messages a` matches by walking down; `main > ul` matches only a direct child. Understanding the tree is what makes selectors predictable, and it is what the accessibility tree is built from.

## Landmarks: the page's table of contents

A screen reader user navigates by landmark, not by scrolling. Six elements provide them:

| Element | Role | Use |
|---|---|---|
| `<header>` | banner | site header, once per page (or per section) |
| `<nav>` | navigation | primary navigation; label it if there are several |
| `<main>` | main | the unique content; exactly one per page |
| `<aside>` | complementary | related content, callouts |
| `<footer>` | contentinfo | site footer |
| `<section>` | region | a thematic group; give it a heading or it is not announced |

`<div>` and `<span>` have no role. They are for grouping when no element fits, and that is rarer than the average codebase suggests.

## Headings are an outline, not a font size

`<h1>` through `<h6>` define the document outline. Screen readers and browser "reader modes" use it, and skipping a level (`h1` then `h3`) makes the structure harder to follow. The visual size is a CSS decision; the level is a structural one. A page with one `h1` and nested `h2`s is not "more semantic" because of the numbers — it is more semantic because the numbers describe the actual nesting.

:::box "The one-question test for any element"
"What would this be in a printed document?" If the answer is "a heading", use a heading. "A list", use a list. "A table of data", use a table. If the answer is "a box that holds other boxes", a `div` is correct — and so is no ARIA at all.
:::

## Lists, tables and figures

- `<ul>` for unordered collections, `<ol>` for sequences where order matters. The `li` is mandatory.
- `<table>` for **tabular data**, with `<caption>`, `<thead>`, `<th scope="col">`. Not for layout; that battle was lost in 2004 and the correct tool is CSS grid.
- `<figure>` with `<figcaption>` for a diagram or code sample with a caption. The caption belongs to the figure, not to the paragraph after it.
- `<blockquote cite="…">` for quotations; `cite` is metadata, not a visible citation — put the visible source in a `<cite>` element or a link.

## Links and buttons are not interchangeable

| Want | Element | Because |
|---|---|---|
| go somewhere | `<a href="…">` | focusable, Enter activates, context menu has "open in new tab", crawlers follow it |
| do something | `<button type="button">` | focusable, Enter **and** Space activate, can be disabled, no navigation |
| submit a form | `<button type="submit">` | the default inside a form; Enter in a text field submits it |

A `<div onclick>` has none of the keyboard behaviour, and adding `tabindex="0"` and a keydown handler reimplements a button badly. The rule: if it changes the URL, it is a link; otherwise it is a button.

## Images and alternatives

`<img src="…" alt="…">` always needs an `alt` attribute, and the value depends on purpose:

- **informative** — describe the content: `alt="Revenue rose from 2 to 5 million between 2024 and 2026"`;
- **decorative** — `alt=""`, so screen readers skip it;
- **functional** (inside a link or button) — describe the action: `alt="Close dialog"`;
- **complex** (charts) — short `alt` plus a longer description nearby or in `aria-describedby`.

A missing `alt` is different from an empty one: missing means "the author forgot", empty means "deliberately nothing". Tests and audits check for the attribute, not the intent.

## Microdata worth adding

- `lang` on `<html>`, and on any foreign-language span.
- `<title>` unique per page.
- `<meta name="description">` for search results.
- `rel="noopener"` on `target="_blank"` links (modern browsers imply it, older ones did not).
- `aria-label` on repeated landmarks: `<nav aria-label="Primary">` and `<nav aria-label="Breadcrumb">`.

:::practice "Audit a page you built"
1. Turn off CSS. Is the reading order still sensible? If not, the DOM order is wrong and CSS is hiding it.
2. Navigate the page with Tab only. Can you reach and activate everything interactive? Where does focus go when a dialog opens?
3. In DevTools, open the Accessibility pane for your main heading, your nav and an image. Check the role and the name.
4. Find every `<div>` with a click handler in a project you have. Decide, for each, whether it should be a link or a button, and what breaks today.
:::

Semantics are the cheapest accessibility work there is: the browser gives you the role, the keyboard behaviour and the announcement for free, and no library can add them back without cost. Write the element you mean.

:::resources
WATCH | Semantic HTML, and the tree underneath — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+semantic+html+tree+underneath | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
