# FDE-200 Examination — Web Fundamentals

**2 hours · closed book · 100 marks · pass 70**

Answer all questions. Where a question asks for a number, the number must be exact. DevTools shorthand (`div.card`, `#main`) is acceptable notation.

## Section A — Short answers (20 marks, 2 each)

**A1.** Give the specificity tuple for `#nav .item a:hover` and for `.item a`.

**A2.** A `div` has `width: 300px; padding: 24px; border: 2px solid;` and `box-sizing: content-box`. Give its occupied width, including 10 px of margin on each side.

**A3.** Two adjacent blocks have `margin-bottom: 16px` and `margin-top: 24px`. Give the distance between them, and state the rule you used.

**A4.** Why is `<a href="/invoices">` preferred over `<div onclick="go()">` for navigation? Give two reasons.

**A5.** What is the difference between `Cache-Control: no-cache` and `no-store`?

**A6.** In which order do these run for a click on a button inside a card: a capture listener on the card, a bubble listener on the card, a listener on the button?

**A7.** Give the accessible name of `<button aria-label="Close dialog"><svg …></svg></button>` and explain why the `aria-label` is necessary.

**A8.** A response has `Cache-Control: max-age=60`, `Age: 30`, `ETag: "v1"`. What happens on a request 90 seconds later?

**A9.** What does LCP measure, and what are its two main causes?

**A10.** Distinguish 401 from 403 in one sentence each.

## Section B — Read the code (25 marks)

**B1 (9 marks).** For this markup and stylesheet:

```html
<p class="note" id="intro">Hello</p>
```

```css
p            { color: black; }
.note        { color: blue; }
#intro       { color: red; }
p.note       { color: purple; }
p            { color: navy; }
```

1. Give the specificity of each rule. (3)
2. Give the computed colour. (3)
3. Which rule would win if `#intro` were removed, and why? (3)

**B2 (9 marks).** Find the three accessibility defects in this form, and give the corrected markup for each.

```html
<form>
  <input type="email" placeholder="Email">
  <input type="text" name="reference">
  <img src="/help.png">
  <button>Send</button>
</form>
```

**B3 (7 marks).**

```js
document.querySelector("#add").addEventListener("click", () => {
  const row = document.createElement("li");
  row.innerHTML = "<button>Remove</button>";
  list.append(row);
});
```

1. What is wrong with adding a `click` listener to each Remove button created this way, and what is the delegation fix? (4)
2. What DOM-order and accessibility problem does `innerHTML` with a user-supplied string introduce? (3)

## Section C — Diagnose (25 marks)

**C1 (8 marks).** A layout overflows its container by 48 px. The CSS is:

```css
.card { width: 100%; padding: 24px; }
```

Explain the cause and give two different fixes, one per box model.

**C2 (9 marks).** A flex row of two items refuses to shrink below its content, so the page scrolls horizontally. The CSS is:

```css
.row { display: flex; gap: 16px; }
.row .body { flex: 1; }
```

Explain the cause (`min-width`), and give the one-line fix, with a reason.

**C3 (8 marks).** A modal's close button fires twice after the second open. The code calls `document.querySelector(".close").addEventListener("click", close)` inside an `open()` function that runs on every open, and also on a delegated handler on `#modal`.

Identify both causes and give the corrected approach.

## Section D — Write code (20 marks)

**D1 (12 marks).** Write `contrast(fg, bg)` in JavaScript or Python:

- accepts `#rrggbb` strings, case-insensitive;
- linearises each sRGB channel (`c/12.92` if `c ≤ 0.03928`, else `((c+0.055)/1.055)^2.4` where `c` is 0–1);
- computes relative luminance with coefficients 0.2126, 0.7152, 0.0722;
- returns `{ ratio, passesNormal, passesLarge }` with the ratio rounded to two decimals.

State the two WCAG thresholds you used.

**D2 (8 marks).** Write a delegated click handler for a list of rows:

- each row has `<button data-action="delete" data-id="…">`;
- the handler must ignore clicks outside such a button;
- it must work for rows added later;
- it must not call `stopPropagation`.

## Section E — Judgement (10 marks)

**E1 (5 marks).** A product page has a 900 KB hero JPEG, a render-blocking CSS file of 180 KB and a synchronous analytics script in `<head>`. LCP is 4.8 s on mobile. Give the three changes you would make, in order of expected impact, and say what you would measure after each.

**E2 (5 marks).** A designer proposes removing all focus outlines because "they look ugly". State the accessibility consequence, the two changes you would accept instead, and the check that proves the result is usable.

---

**End of paper.** Total 100 marks. Pass 70.
