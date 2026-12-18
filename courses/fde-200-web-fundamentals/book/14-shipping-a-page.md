# Shipping a page, and the audit that precedes it

> A page is finished when a keyboard user can complete the task, a screen reader announces it correctly, the slowest phone loads it in under three seconds, and a colleague can change one thing without breaking another.

This chapter is the delivery checklist: the parts that are not markup, CSS or JavaScript, but decide whether the page survives contact with a customer.

## The document contract

- **Title** unique and descriptive: "Invoices — Acme Support", not "Home".
- **Meta description** used by search and link previews.
- **`lang`** on `<html>`; `lang` on any foreign-language span.
- **`<meta name="viewport" content="width=device-width, initial-scale=1">`**.
- **Favicon and a social preview image** — the link will be pasted into Slack.
- **`<base>`**: usually do not use it; it surprises everyone including you.

## The accessibility contract

Run the five-minute pass (chapter 4) and the automated checks (lab 8):

- every image has `alt`, with `alt=""` for decorative ones;
- every input has a label, and errors are associated with `aria-describedby`;
- one `<main>` and one `<h1>`, and heading levels do not skip;
- focus is visible everywhere, and the tab order matches reading order;
- contrast ≥ 4.5 : 1 for body text, ≥ 3 : 1 for large text and UI edges;
- the page works at 200% zoom and at 320 px wide;
- `prefers-reduced-motion` is respected.

That list is automatable except "the tab order matches reading order", which needs a keyboard and thirty seconds.

## The performance contract

- LCP ≤ 2.5 s at p75 on mobile, or a documented budget.
- No render-blocking third-party scripts; `defer` your own.
- Images have dimensions and modern formats; above-fold images are preloaded, below-fold lazy.
- Fonts are subset and `font-display: swap` with a matched fallback.
- The initial JS payload is under the agreed budget, and the bundle report is in the PR.

## The resilience contract

- The page works without JavaScript for reading and for the primary form.
- Network failures show a message and a retry, not a blank region.
- Empty states are designed: "no invoices match this filter" with a way to clear it.
- Loading states are visible within 100 ms of an interaction; a spinner that appears after two seconds reads as a bug.
- Errors are actionable: what happened, what to do, and a reference (a request id) for support.

## Structure that survives the next engineer

- One stylesheet entry point, imported modules, no `!important` except for a documented reason.
- BEM or a naming convention applied consistently: `.card`, `.card__title`, `.card--wide`.
- Components own their CSS; global styles are tokens and resets only.
- No magic pixel values without a comment; spacing comes from a scale (`--space-1 … --space-6`).
- One source of truth per piece of state (chapter 12).

## The deployment checklist

| Check | Why |
|---|---|
| HTML validates (no unclosed tags) | parser recovery hides structure bugs |
| no console errors on load | they are the first thing a customer reports |
| 404 page exists and is useful | a broken link is a support ticket |
| security headers set (`CSP`, `X-Content-Type-Options`) | XSS mitigation, MIME sniffing |
| `Cache-Control` on static assets, hashed filenames | repeat visits are fast |
| forms have server-side validation | client validation is UX, not security |
| analytics and consent wired | retrofitting consent is expensive |
| rollback is one command | deploy without a way back is not a deploy |

## The review that catches the rest

A front-end review is five questions:

1. Can I complete the task with a keyboard only?
2. What happens on a slow connection, with the network throttled to 3G?
3. What happens when the API returns 500, or an empty list, or slow data?
4. Is there exactly one place that owns each piece of state?
5. What did this change add to the bundle, and was it worth it?

If the answer to all five is good, ship.

:::practice "Audit and ship one page"
1. Take the page you built through this course and run the deployment checklist. Write the failures as tickets.
2. Throttle to 3G and slow the API down with DevTools. Video the experience; note every moment with no feedback.
3. Break the API (return 500) and check the error state. Then return an empty array and check the empty state.
4. Add the security headers and a hashed asset filename. Confirm the second visit loads from cache.
:::

Shipping is a set of contracts, each with a check. The page is done when the checks pass and the next engineer can read it — not when it looks right on your screen.

:::resources
WATCH | Shipping a page, and the audit that precedes it — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+shipping+page+audit+precedes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
