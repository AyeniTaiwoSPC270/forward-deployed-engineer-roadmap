# State, storage, and the single source of truth

> The most common front-end bug is not a rendering bug. It is two copies of the same fact disagreeing, because one of them was updated.

State in the browser is everything the interface must remember: which tab is open, which filters are applied, what the server said, whether a request is in flight. The discipline is deciding where each fact lives and which copy is authoritative.

## Three kinds of state

| Kind | Example | Authoritative copy |
|---|---|---|
| server state | invoices, users | the server; the client holds a cache |
| UI state | open/closed, active tab, hover | the page's JavaScript |
| URL state | filters, sort, page number | the URL |

Putting each kind in the right place is most of the design. Server state in the DOM only, UI state in the URL, and URL state in a global object all produce the same class of bug: back button does not work, a refresh loses the view, or two components disagree.

## URL is state, and the best kind

Filters, sort order, pagination and the selected tab belong in the URL (`?status=open&page=2`). Then refresh, bookmark, share and Back all work for free.

```js
const params = new URLSearchParams(location.search);
const status = params.get("status") ?? "open";

function setStatus(value) {
  params.set("status", value);
  params.delete("page");                    // reset pagination
  history.pushState(null, "", `?${params}`);
  render();
}
```

`pushState` adds a history entry; `replaceState` does not. Use `replaceState` for a live filter being typed, `pushState` for a committed navigation.

## The DOM as state: good and bad

The DOM already holds state you can read: checkbox `checked`, input `value`, `details[open]`, `aria-expanded`. Using it is legitimate and often simplest — the form elements are the source of truth for the form.

It goes wrong when the DOM is the *only* record of something that must survive a re-render, or when JavaScript caches a value separately and forgets to update both.

```js
// two copies of the same fact; the second goes stale
let count = 0;
function add() {
  count += 1;
  document.querySelector("#count").textContent = count;
}
```

That is fine while one function updates both. It becomes a bug at the second writer. When that happens, hold the state in one object and render from it.

## Rendering from state

```js
const state = { invoices: [], filter: "", loading: false };

function render() {
  const visible = state.invoices.filter((i) =>
    i.customer.toLowerCase().includes(state.filter.toLowerCase())
  );
  list.replaceChildren(...visible.map(rowFor));
  empty.hidden = visible.length > 0;
  spinner.hidden = !state.loading;
}

function setFilter(value) {
  state.filter = value;
  render();
}
```

Every mutation ends in `render()`. The rule: **one writer, one renderer**. It is the same idea as a database transaction, applied to the page.

## Storage

| Mechanism | Lifetime | Size | Synchronous | Accessible to JS |
|---|---|---|---|---|
| cookie | expiry, sent on every request | ~4 KB | via header | yes unless `HttpOnly` |
| `localStorage` | until cleared | ~5–10 MB | yes | yes |
| `sessionStorage` | tab session | ~5 MB | yes | yes |
| IndexedDB | until cleared | large | no (async) | yes |
| Cache Storage | until cleared | large | no | service workers |

Guidance:

- **Never store tokens in `localStorage` if you can avoid it** — any XSS reads it. `HttpOnly` cookies are not readable by script; that is their whole point.
- `localStorage` is fine for non-sensitive preferences (theme, last filter) and for drafts.
- Cookies with `Secure`, `HttpOnly`, `SameSite=Lax` are the default for sessions.
- IndexedDB for large structured data, with a versioned schema.

```js
localStorage.setItem("theme", "dark");
const theme = localStorage.getItem("theme") ?? "system";
```

`localStorage` only stores strings; `JSON.stringify`/`parse` are your responsibility, and a parse failure must be caught — a corrupted value should not break the page.

## The back/forward and initial-load cases

Three cases cause most state bugs, and each has a known answer:

1. **First load** — render from the URL, not from defaults.
2. **Back/forward** — listen to `popstate` and re-render from the URL.
3. **Deep link** — the same code path as first load; if it works, deep links work.

```js
window.addEventListener("popstate", render);
```

If the page only renders after a click, deep links and the Back button are both broken, and they are usually broken silently.

:::box "The state checklist for a feature"
Where does this fact live? Who writes it? What re-renders when it changes? Does it survive refresh, Back, and a second tab? Four questions, and the third is the one people forget.
:::

:::practice "Move a feature's state to the URL"
1. Take a list with a search box, a sort selector and pagination. Move all three into the URL and make Back work.
2. Reload the page and deep-link to page 3 with a filter. Confirm the rendered state matches the URL exactly.
3. Add a theme toggle stored in `localStorage`, with a `system` default and no flash of the wrong theme on load.
4. Introduce a deliberate two-writer bug (state object and DOM updated separately), then fix it with the one-writer rule.
:::

State is a design decision made early and paid for late. Decide the authoritative copy for each fact, then make every mutation go through it.

:::resources
WATCH | State, storage, and the single source of truth — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+state+storage+single+source+truth | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
