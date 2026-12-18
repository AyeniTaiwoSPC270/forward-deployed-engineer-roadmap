# The DOM, for real

> The document is a tree of nodes. Everything the browser shows is that tree, plus the styles computed from it. Learn to walk it precisely and the "why does my script not see the element" question disappears.

## From bytes to tree

The browser reads HTML, builds the DOM, parses CSS into the CSSOM, and combines them into a render tree. Scripts block parsing unless deferred, and a `<script>` in the head can therefore run before the body exists — which is why `document.querySelector("#app")` returns `null` in exactly that case.

```html
<script src="app.js" defer></script>
```

- **`defer`**: download in parallel, execute after parsing, in order.
- **`async`**: download in parallel, execute as soon as it arrives (out of order).
- **No attribute in the head**: blocks parsing while downloading.

Use `defer` for app code, `async` for independent third parties, `type="module"` for modern code (modules defer by default).

## Selecting, precisely

```js
document.getElementById("app");                 // fastest, unique
document.querySelector(".card[data-id='7']");   // first match
document.querySelectorAll("li.item");           // static NodeList
```

`querySelectorAll` returns a static list: adding nodes later does not appear in it. `getElementsByClassName` returns a live collection that does. That difference causes "my loop skipped an element".

Use `:scope` for queries relative to an element:

```js
list.querySelectorAll(":scope > li");   // direct children only
```

## Creating and inserting

```js
const row = document.createElement("tr");
row.className = "row";
row.dataset.orderId = "8821";
row.innerHTML = "";                       // never with user text
const cell = row.insertCell();
cell.textContent = order.customer;        // text, escaped by the DOM
```

**`textContent` for data, `innerHTML` only for trusted markup.** `innerHTML` with interpolated user input is an XSS hole; there is no version of it that is safe to illustrate.

Insertion options, and their cost:

- **`appendChild` / `append`**: one node at a time; fine for a few.
- **`insertAdjacentHTML`**: parse HTML next to a node; fast, and only safe with trusted strings.
- **`DocumentFragment`**: build off-document, then insert once.

```js
const frag = document.createDocumentFragment();
for (const o of orders) frag.append(makeRow(o));
tbody.append(frag);              // one reflow, not N
```

That pattern is the difference between 10 ms and 800 ms on a 500-row table.

## Reading and writing

- **Attributes** (`getAttribute`) are the HTML as written; **properties** (`el.value`) are the live state. A checkbox's `checked` attribute is the initial state; the `checked` property is the current one.
- **`data-*` attributes** become `el.dataset`, camel-cased: `data-order-id` → `dataset.orderId`.
- **Classes** use `classList.add/remove/toggle/contains`, never string concatenation on `className`.
- **Text** is `textContent`, not `innerText` (which forces layout to compute the rendered text).

## Traversal

```js
el.parentElement;        // not parentNode: that may be a DocumentFragment
el.children;             // elements only
el.childNodes;           // includes text and comments
el.nextElementSibling;
el.closest(".card");     // walks up to a selector
```

`closest` is the one that makes event delegation and "find the containing card" trivial.

## Layout that you can accidentally force

Reading `offsetHeight`, `scrollWidth`, or `getBoundingClientRect()` forces the browser to compute layout. Writing styles invalidates it. Alternating reads and writes in a loop is **layout thrashing**.

```js
// thrashing: a forced layout per iteration
for (const el of els) {
  el.style.width = el.offsetWidth + 10 + "px";
}

// batched: read all, then write all
const widths = els.map(el => el.offsetWidth);
els.forEach((el, i) => { el.style.width = widths[i] + 10 + "px"; });
```

Also batch DOM insertion with a fragment, and avoid reading layout in a scroll or resize handler without throttling.

## Attributes versus the rendered page

Some things look like DOM state but live elsewhere:

- **`<input value>`** is the property; `setAttribute("value", ...)` sets the default.
- **`<canvas>`** content is not in the DOM; it is a bitmap.
- **`<template>`** content lives in a separate document fragment until cloned.
- **Shadow DOM** is a separate tree; `querySelector` on the host does not see inside.

## Templates and cloning

```html
<template id="row">
  <tr><td class="name"></td><td class="total"></td></tr>
</template>
```

```js
const tpl = document.getElementById("row");
const row = tpl.content.cloneNode(true);
row.querySelector(".name").textContent = order.customer;
```

This keeps markup in HTML where it is readable, and avoids string-built HTML entirely.

## Shadow DOM, briefly

Shadow DOM encapsulates styles and markup inside a custom element.

```js
class PriceTag extends HTMLElement {
  connectedCallback() {
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `<style>:host{display:inline-block;font:600 14px system-ui}</style>
                      <slot></slot>`;
  }
}
customElements.define("price-tag", PriceTag);
```

Useful for widgets embedded in a host page whose CSS you do not control. The costs: styling from outside requires custom properties, and accessibility and testing tooling need to pierce the boundary.

## When not to touch the DOM

If a framework renders the tree, manual DOM edits get overwritten on the next render. Reach for the framework's state instead. The legitimate exceptions: focus management, measuring elements, canvas rendering, and third-party widgets mounted into a container.

## Debugging a selection

When `querySelector` returns `null`:

1. Is the script running before the element exists? (Check `defer`.)
2. Is the selector valid? A bad selector throws; a wrong one returns `null`.
3. Is the element inside a shadow root or an iframe? Both are separate scopes.
4. Is the id duplicated, so you got the first, hidden one?

Four questions, and the answer is almost always the first.

:::practice "Build without a framework"
1. Render 500 table rows with a fragment and time it against one-at-a-time insertion.
2. Implement a filter that removes rows with `classList`, not `innerHTML`.
3. Show and hide a panel with `hidden` and `aria-expanded`.
4. Measure layout thrashing with the Performance panel, then batch the reads.
5. Build a `<price-tag>` custom element with a shadow root.
6. Debug a `null` query caused by script order, and fix it with `defer`.
:::

:::resources
WATCH | The DOM, for real — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+dom+real | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- DOM insertion is batched, and reads and writes are not interleaved in loops.
- User data reaches the page through `textContent`, never `innerHTML`.
- Scripts are deferred, and focus, measurement, and third-party mounts are the only manual DOM work in a rendered app.
:::
