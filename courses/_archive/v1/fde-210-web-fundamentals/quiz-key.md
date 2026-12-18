# FDE-210 · Answer Key

## `Q1` (10 × 1)

1. `PUT` — repeating it produces the same state, so a retry is safe. `POST` may create a duplicate.
2. `401` = not authenticated (who are you?); `403` = authenticated but not allowed (I know you, no).
3. Not modified — the client's cached copy is still valid; the body is not sent.
4. No — `box-sizing: content-box` is the default, so padding and border are added. `box-sizing: border-box` includes them in the width.
5. Grid for two-dimensional layout (rows and columns together); Flexbox for one dimension (a row or a column that distributes space).
6. Any three: `required`, `pattern`, `type="email"`, `minlength`/`maxlength`, `min`/`max`, `type="number"`.
7. It associates the text with the input: the screen reader announces it, and clicking the label focuses the input.
8. `localStorage`: persists until cleared. `sessionStorage`: per tab, cleared when the tab closes. Cookie: sent to the server on every request, with a size limit and expiry.
9. It parses the string as HTML, so injected markup or script executes — XSS. Use `textContent` for text, or create elements and set attributes.
10. The browser issues a GET to the current URL with the fields in the query string — the page reloads and the JS state is lost.

---

## `E1` (15)

### Part 1 (6, 1 each)
Any six of: missing/inaccurate `alt`; `div` with `onclick` instead of `<button>` (no keyboard, no role); hard-coded pixel widths breaking the 360 px layout; listener added inside a loop to the same element repeatedly; `innerHTML` assigned user data; form submitting and reloading; missing `label`; colour contrast.

### Part 2 (6, 2 each)
Must show before/after that actually fixes the issue: `alt` text, `<button>` or `role="button"` + `tabindex` + keydown, media query, listener attached once outside the loop or with `{ once: true }`, `textContent`, `preventDefault()`.

### Part 3 (3, 0.5 each)
Names the affected user and the effect — e.g. "a screen-reader user hears 'button' with no name, so they cannot tell what it does".

**Total 15.** Below 10 → redo `L1` before `A2`.
