# FDE-210 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-210/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item, and must include a **browser-support line**: which browser you tested in and which one behaviour you could not verify.

🧪 Run the suite before submitting:

```bash
cd tests && npm install && npm test
```

---

## `A1` · Assignment — Semantic HTML + CSS from a screenshot · 20 pts · set W27 · due W28 Sun

**Goal:** build a page that is correct before it is pretty.

**Do this:** you are given a screenshot of a support-ticket list (no design file, as in real customer work). Reproduce it. Constraints:
- Semantic elements only: `header`, `nav`, `main`, `table` (or `ul`), `form`. No `div` soup.
- One stylesheet, no frameworks, no inline styles.
- Works at 360 px and 1280 px.
- Keyboard navigable: every interactive element reachable by Tab, visible focus ring.

**Submit:** `A1/index.html`, `A1/styles.css`, `A1/screenshot-360.png`, `A1/screenshot-1280.png`, `A1/NOTES.md`.

**Rubric (20):** 8 visual fidelity (± a few px on layout, not on detail) · 5 semantic correctness · 4 responsive behaviour · 3 `NOTES.md`.

---

## `L1` · Lab — DOM manipulation, timed · 10 pts · set W28 · due W29

**Format:** 45 minutes, vanilla JS only, no libraries, no build step.

Given a static HTML file with an empty list and a JSON file of tickets, write a single `app.js` that:
1. fetches the data (`fetch`, async/await),
2. renders rows into the table,
3. filters by a text input as you type,
4. sorts by a column header on click,
5. shows an empty state and an error state.

**Submit:** `L1/app.js`, `L1/notes.md` with the three things that surprised you.

**Rubric (10):** 6 behaviour · 2 renders safely (no `innerHTML` with untrusted data) · 2 `notes.md` is specific.

---

## `A2` · Assignment — A real form · 20 pts · set W29 · due W30 Sun

**Goal:** the hardest thing in front-end work that nobody teaches: forms.

**Do this:** build a "new ticket" form with client-side validation:
- required fields, max lengths, email format, a date field that can't be in the past;
- inline errors that appear on blur, not on every keystroke;
- a disabled submit button until valid, with a reason shown;
- a success state that does not reload the page;
- a simulated server error that preserves the user's input.

Then write 6 tests (jsdom or plain assertions) covering: empty submit blocked, invalid email rejected, success path, server error preserves data.

**Submit:** `A2/` (html, css, js, tests), `A2/NOTES.md`.

**Rubric (20):** 8 validation behaviour and UX (no error before first interaction) · 5 error handling and data preservation · 4 tests · 3 `NOTES.md`.

---

## `Q1` · Quiz — 10 pts · due W31

10 questions: HTTP methods and status codes, box model, flex vs grid, semantic elements, form validation attributes, `fetch` vs `<form>`. In `quiz.md`.

---

## `E1` · Exam — 15 pts · due W31 Fri

45 min, closed book, in `quiz.md` §Exam: read a 60-line HTML/CSS/JS file, list 6 bugs (accessibility, layout, event handling, security), and write the fix for 3.

---

## `P1` · Project — `opsboard-lite` · 25 pts · set W29 · due W32 Sun

**Goal:** portfolio artefact **#4** — the seed of the product you will still be improving 90 weeks later.

**Do this:** a fully client-side ticket board:
- Ticket list with filter (status, assignee), search, and sort;
- Ticket detail panel;
- Create + edit with validation (from `A2`);
- Data persisted in `localStorage`, with an explicit "reset data" action;
- Seed data loaded on first run;
- Empty, loading and error states for everything;
- Keyboard-operable: create, open, close, filter — all without a mouse.

**Requirements:** no framework, no build step, still true in `FDE-220` where you will rebuild it in React and then be able to say what a framework actually buys you.

**Submit:** `P1/` (html, css, js, README.md), `P1/NOTES.md`.

**Rubric (25):** 10 features work and survive a reload · 6 state handling (empty/loading/error) · 5 accessibility (keyboard + labels) · 2 README · 2 `NOTES.md`.

---

## Passing note

`P1` must work by opening `index.html` from disk — no dev server. If it needs `npx serve`, it fails the "customer can open it" test, which is exactly the test that matters for this artefact.
