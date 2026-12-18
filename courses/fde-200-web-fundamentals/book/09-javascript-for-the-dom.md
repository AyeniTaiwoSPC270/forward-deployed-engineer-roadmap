# JavaScript for the DOM

> JavaScript in the browser has one job: read the document, change it, and respond to the user. Everything else is a library on top of that job.

This is not a JavaScript language course — FDE-120 covered programming, and FDE-205 covers the type system. This chapter is the browser API: selecting nodes, changing them, and understanding why a change that "should" be instant appears a frame late.

## Where the script runs

A `<script defer>` executes after the document is parsed, before `DOMContentLoaded` fires. That is the safe default:

```html
<script src="/app.js" defer></script>
```

Inside the file:

```js
document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("#invoice-form");
  form.addEventListener("submit", handleSubmit);
});
```

A `defer` script does not need the listener, because it runs after parsing; an `async` or inline script that touches the DOM does. If the script is in `<head>` without `defer`, `document.querySelector` returns `null` and the error is `Cannot read properties of null` — the single most common first-week bug.

## Selecting

```js
document.querySelector("#main")          // first match
document.querySelectorAll(".card")       // static NodeList
document.getElementById("main")          // faster, id only
element.closest(".card")                 // nearest ancestor-or-self matching
element.matches(":invalid")              // boolean test
```

`querySelectorAll` returns a static list: it does not update when the DOM changes. `getElementsByClassName` returns a live `HTMLCollection`. Confusing the two causes loops that skip items while removing them.

## Reading and changing

```js
const el = document.querySelector("h1");
el.textContent = "Invoices";            // text, escaped — the default choice
el.innerHTML = "<em>Invoices</em>";     // parsed — a XSS risk with untrusted data
el.classList.add("is-loading");
el.hidden = true;                       // display:none via the hidden attribute
el.setAttribute("aria-busy", "true");
el.style.setProperty("--progress", "40%");
```

**`textContent` for data, `innerHTML` only for markup you control.** Every "we had an XSS" story with a front-end origin is `innerHTML` with a value from a user or an API.

Creating nodes:

```js
const li = document.createElement("li");
li.textContent = "Order #1042";
list.append(li);          // append accepts nodes and strings
li.remove();
```

`append` vs `appendChild`: the former takes multiple nodes and strings; the latter takes one node.

## Templates and cloning

For a list of items, a `<template>` is cleaner than string concatenation:

```html
<template id="row">
  <li class="row"><span class="id"></span><span class="total"></span></li>
</template>
```

```js
const tpl = document.querySelector("#row");
for (const invoice of invoices) {
  const row = tpl.content.cloneNode(true);
  row.querySelector(".id").textContent = invoice.id;
  row.querySelector(".total").textContent = invoice.total;
  list.append(row);
}
```

The template's content is inert until cloned, so images do not load twice and scripts do not run.

## Rendering, layout and the frame

Changing the DOM does not paint immediately. The browser batches: your script runs, then style and layout are recalculated once before the frame is drawn. If you **read** a layout property (`offsetHeight`, `getBoundingClientRect`) after a write, the browser must lay out synchronously to answer, which is a **forced reflow**. Doing that in a loop is the classic layout thrash:

```js
// bad: read, write, read, write …
for (const el of items) {
  el.style.height = el.parentElement.offsetHeight + "px";
}

// better: read once, then write
const h = container.offsetHeight;
for (const el of items) {
  el.style.height = h + "px";
}
```

Batch reads, then writes. `requestAnimationFrame` schedules work before the next paint.

## Events and the script lifecycle

```js
button.addEventListener("click", (event) => {
  event.preventDefault();
  save();
});
```

`addEventListener` can be called many times; `element.onclick = fn` replaces. The third argument `{ once: true }` removes the listener after the first call, and `{ passive: true }` promises not to call `preventDefault`, which lets scroll handlers run smoothly.

## Errors and debugging

- `console.log` for values, `console.table` for arrays of objects, `debugger` to pause.
- A thrown error in a handler does not stop the page; it stops that handler. Check the console after every interaction that "did nothing".
- `try/catch` around `JSON.parse` and network calls; not around every line.

:::box "The three DOM habits"
1. `textContent` unless you are inserting markup you wrote.
2. Batch reads and writes to avoid forced layout.
3. Query once, keep the reference; a `querySelector` inside a loop is a tree walk every iteration.
:::

:::practice "Build a list without a framework"
1. Render 1,000 invoice rows from a JSON array with a `<template>`. Measure the time with `performance.now()`.
2. Add a filter input that hides non-matching rows. Keep the filter case-insensitive and debounce it by 150 ms.
3. Reproduce a forced reflow: read `offsetHeight` inside a loop that writes `style.height`, then fix it with one read before the loop.
4. Put a user-supplied string containing `<script>alert(1)</script>` into `textContent` and then into `innerHTML`. Explain the difference.
:::

The DOM API is small and stable. Most frameworks are a way to avoid writing it by hand — useful, but they all compile down to these calls, and the bugs are the same ones.

:::resources
WATCH | JavaScript for the DOM — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+javascript+dom | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
