# Testing a page without a framework

> A web page with no tests is a page you cannot change. The cheapest tests for the fundamentals are not unit tests of functions; they are assertions that a real page, loaded in a real browser, behaves.

## The three layers

**Unit**: a pure function, no DOM. Fast, precise, and by itself proves little about the page.

**Integration/DOM**: render markup, interact, assert what is visible. `@testing-library/dom` with `jsdom`, or real components.

**End-to-end**: a real browser, the real build, the real server. Slow, flaky if written badly, and the only layer that proves the user's path works.

A sane split: many unit tests, a handful of DOM tests per screen, three to five E2E flows that matter (sign in, primary action, checkout).

## Asserting on what the user sees

```js
import { screen, within } from "@testing-library/dom";

document.body.innerHTML = `<button id="save">Save</button>`;
screen.getByRole("button", { name: /save/i }).click();
expect(screen.getByRole("status")).toHaveTextContent("Saved");
```

Queries by role and accessible name are the good ones: they fail when the markup stops being accessible, which is a real regression. `getByTestId` is the last resort, and `container.querySelector` is a test that will break on any refactor and prove nothing.

## Testing with a browser: Playwright

```js
import { test, expect } from "@playwright/test";

test("creates an order", async ({ page }) => {
  await page.goto("/orders/new");
  await page.getByLabel("Customer").fill("Ada Lovelace");
  await page.getByRole("button", { name: "Create" }).click();
  await expect(page.getByRole("heading", { name: /order/i })).toBeVisible();
  await expect(page).toHaveURL(/\/orders\/[0-9a-z-]+$/);
});
```

Rules that keep E2E suites alive:

- **Locate by role and label**, not CSS classes.
- **Wait for a condition**, never `sleep(2)`. Playwright's `expect` auto-waits.
- **Seed state via the API**, not by clicking through twenty screens.
- **One assertion of the outcome**, not of every intermediate DOM node.
- **Run in parallel**, and retry only for genuinely flaky infrastructure.

## Visual regression

Screenshots catch the changes that no assertion describes: a shifted button, a broken grid, a colour regression.

```js
await expect(page).toHaveScreenshot("orders-list.png", { maxDiffPixels: 100 });
```

Costs: baselines to maintain, and flakiness from fonts and animations. Disable animations, fix the viewport and font, and review diffs in a pull request rather than auto-accepting.

## Accessibility assertions

```js
const results = await axe.run(page);
expect(results.violations).toEqual([]);
```

An axe scan catches missing labels, contrast, and landmark issues in one line. It does not catch keyboard traps or confusing order; those need the manual pass.

## Testing the layers individually

| What | How | Tool |
|---|---|---|
| Pure logic | input → output | Vitest/Jest |
| DOM interaction | render + click + assert | Testing Library |
| Fetch behaviour | mocked responses | MSW |
| Full flow | real browser | Playwright |
| Accessibility | automated rules | axe |
| Appearance | screenshot diff | Playwright |
| Performance | budget assertions | Lighthouse CI |

## Mocking the network

```js
import { setupServer } from "msw/node";
import { http, HttpResponse } from "msw";

const server = setupServer(
  http.get("/api/orders", () => HttpResponse.json([{ id: "1", total: 1200 }])),
);
beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
```

Mocking at the network boundary keeps the tests honest: the component still uses the real fetch code, the real serialisation, and the real error handling. Mocking the module instead tests that a function was called, which is not a behaviour.

## Test the failure paths

The tests that find real bugs are the unhappy ones:

- A 500 response renders an error with a retry.
- A malformed payload shows an error rather than crashing.
- An empty list shows an empty state with an action.
- A double submit creates one record.
- A reload preserves the draft.

Most production incidents live in one of those five.

## Determinism

- **Pin the clock** (`vi.setSystemTime`) for anything date-related.
- **Seed random data** so failures are reproducible.
- **Stub `Intl` locale** if the assertions depend on formatting.
- **Control the network**: no real requests in unit tests.
- **Isolate storage**: clear `localStorage` between tests, or a draft leaks.

A flaky test is worse than no test: it teaches the team to re-run rather than read.

## What not to test

- Library behaviour (that React renders).
- Implementation details (that a hook called a function).
- Every permutation of layout.
- Generated markup structure, character by character.

Tests should change when behaviour changes, not when code moves.

## A minimal suite for a fundamentals project

1. **Three DOM tests** per interactive element: default state, success, failure.
2. **Two E2E flows**: the primary user journey and a validation failure.
3. **One axe scan** per page type.
4. **One visual snapshot** per page at mobile and desktop widths.

That is a few hours of work, and it is the difference between shipping and hoping.

:::practice "Test a page"
1. Write a DOM test for a form's success and validation failure.
2. Run an axe scan and fix the first violation.
3. Write one Playwright flow from sign-in to the primary action.
4. Mock a 500 and assert the error state and retry.
5. Add a screenshot baseline at 375 px and 1280 px.
6. Introduce flakiness with a sleep, then remove it with auto-waiting.
:::

:::resources
WATCH | Testing a page without a framework — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+testing+page+without+framework | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Tests query by role and accessible name, and assert on visible outcomes.
- Network is mocked at the boundary, and failure paths are covered.
- E2E covers the critical flows with auto-waiting, not sleeps.
:::
