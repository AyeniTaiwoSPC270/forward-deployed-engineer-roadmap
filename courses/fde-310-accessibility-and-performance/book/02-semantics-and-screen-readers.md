# Semantics, the accessibility tree, and screen readers

> A screen reader does not read your page. It reads a tree your markup produces. If the tree is wrong, the page is wrong, no matter how it looks.

## The three trees

Every page has three structures, and understanding the difference explains most accessibility bugs:

**The DOM tree** — what the parser built from your HTML.

**The accessibility tree** — what the browser exposes to assistive technology. Built from the DOM by rules: elements with roles, an accessible name, states, and relationships. Elements hidden with `display: none` are absent; `aria-hidden="true"` removes them; decorative images are absent.

**The visual tree** — what a sighted user sees, produced by CSS. It can differ from both: a visual heading that is a `div`, a visual button that is a `span`, a visual order that CSS `order` rearranges while the DOM order stays.

Accessibility work is mostly the discipline of keeping the accessibility tree aligned with the visual tree. When they diverge — a styled `div` that looks like a button — the sighted user is fine and everyone else is locked out.

## Semantic HTML as the cheapest accessibility

The browser gives you roles, names, states, and keyboard behaviour for free, and only for the right elements:

| Element | Role | Free behaviour |
|---|---|---|
| `<button>` | button | focusable, Enter and Space activate, announced as button |
| `<a href>` | link | focusable, Enter activates, announced as link, in the links list |
| `<input type="checkbox">` | checkbox | Space toggles, state announced |
| `<select>` | combobox/listbox | arrows change value, type-ahead |
| `<details>` | group with expand/collapse | Enter toggles, state announced |
| `<h1>`–`<h6>` | heading, level n | heading navigation in screen readers |
| `<label for>` | name for its control | clicking focuses, name announced |

Reimplementing any of these with a `div` means reimplementing all four columns, correctly, for every browser and screen reader combination. It is almost never worth it.

The exceptions are real: a combobox with filtering, a date picker, a rich text editor. Those need ARIA and a documented keyboard interaction pattern, and they should be built once, from an accessible base, and tested with real assistive technology.

## Naming things

Every interactive element needs an accessible name, computed in this order:

1. `aria-labelledby` pointing at visible text;
2. `aria-label` (invisible, use sparingly);
3. native label association (`<label for>`, wrapping label, `alt` on an image button);
4. content (the text inside a button or link);
5. `title` (last resort, unreliable).

Rules that prevent most name defects:

- **Visible text is the best name.** It keeps voice control working ("click Send") and avoids drift between what is seen and what is announced.
- **Never use a placeholder as the only label.** It disappears on typing and is inconsistently announced.
- **Icon-only buttons need a name.** `<button aria-label="Close dialog">` with the icon `aria-hidden="true"`. An SVG with no title inside a button with no label announces as "button".
- **Links must make sense out of context.** "Read more" repeated eight times is unusable in a links list; "Read more about the March invoice" is not.

## Landmarks and headings: the two navigation systems

Screen reader users navigate by structure, not by reading linearly. Two systems carry that:

**Landmarks**: `header`, `nav`, `main`, `aside`, `footer`, `form`, `section` with an accessible name. One `main` per page. Every `nav` named when there is more than one (`aria-label="Primary"`, `aria-label="Footer"`).

**Headings**: one `h1`, no skipped levels, headings that describe their section rather than labelling it generically ("Payment details", not "Section 2"). A heading list is the fastest way through a long page, and a page whose headings are styled `div`s is unnavigable.

A five-minute audit: open the headings list and the landmarks list in a screen reader or an accessibility inspector. If they are empty or nonsensical, the page has no structure to navigate.

## Live regions: announcing change

Dynamic updates — a saved toast, a validation summary, a cart count — are invisible to a screen reader unless you announce them. Three tools:

- `role="status"` (polite): announced when the user is idle. For "Saved", "3 results".
- `role="alert"` (assertive): interrupts. For errors that must be known now. Use sparingly; it is the accessibility equivalent of an alarm.
- `aria-live="polite"` with `aria-atomic="true"` on a container you update: for lists and counters.

The common defect: a live region that exists only after the update. The region must be in the DOM before the content changes, or the first announcement is lost. The pattern is a permanently present empty container that you fill.

Second defect: announcing too much. Five polite messages in three seconds queue up and the user hears them for thirty seconds. Batch them: one status message saying "Saved. 3 items updated."

## Hiding things correctly

Four different intentions, four different mechanisms:

| Intention | Mechanism |
|---|---|
| Hide from everyone | `hidden` attribute or `display: none` |
| Hide visually, keep for screen readers | visually-hidden CSS (clip, 1px, absolute) |
| Hide from screen readers, keep visual | `aria-hidden="true"` — only for decorative content |
| Show only when focused (skip link) | visually hidden until `:focus-visible` |

Two classic errors: `aria-hidden="true"` on a focusable element (a keyboard user tabs into something no screen reader can see — a severe defect, and the reason `aria-hidden` on modals requires care), and a skip link that is `display: none` rather than visually hidden, so it can never receive focus.

## Testing semantics without a screen reader first

The browser's accessibility inspector is faster than a screen reader for structural checks:

1. Open the accessibility tree for the element. Does it have the role you intended?
2. Does it have a name? Is the name the one you would say out loud?
3. Are the states right — `expanded`, `checked`, `disabled`, `invalid`?
4. Is it in the tree at all? Should it be?

Then confirm with a real screen reader, because the tree inspector cannot tell you whether the experience is comprehensible. Fifteen minutes with VoiceOver on one flow once a release will find defects no scanner reports: a modal that reads the page behind it, a form that announces "required" only after submission, a table whose headers are not associated with cells.

## Where ARIA helps and where it lies

The first rule of ARIA is that it does not add behaviour. `role="button"` announces a button and does nothing else — no focus, no Enter, no Space. `aria-expanded` announces state and manages nothing.

Use ARIA for what HTML cannot express: `aria-describedby` for help text, `aria-current="page"` for the current navigation item, `aria-sort` on sortable headers, `aria-busy` during loading, `aria-invalid` with an error message linked by `aria-describedby`.

Avoid ARIA that duplicates native semantics (`role="button"` on a `<button>`), and avoid inventing widget semantics. A custom widget without a documented keyboard pattern is a defect, however many ARIA attributes it carries.

:::practice "Read the tree, not the screen"
1. Pick a page with a form, a nav, and a modal.
2. In the browser inspector, list every interactive element's role and accessible name. Note any with no name.
3. Open the headings list and the landmarks list. Note missing or duplicate `main`, unlabeled `nav`, skipped levels.
4. Trigger the modal: is focus moved in, is the background hidden from the tree, is Escape handled, is focus returned on close?
5. Run one flow with a screen reader, blindfolded by not looking at the screen, and write down every moment you were lost.
:::

:::resources
WATCH | The accessibility tree, semantics, and accessible names (search: accessibility tree screen reader semantics accessible name) | https://www.youtube.com/results?search_query=accessibility+tree+screen+reader+semantics+accessible+name | list the name computation order
READ | the chapter once more after the video | — | find the div that should be a button
:::

:::checklist
- Interactive elements are native elements unless there is a documented reason.
- Every control has an accessible name derived from visible text where possible.
- One `main`, named landmarks, unskipped heading levels, headings that describe.
- Dynamic updates are announced through a live region that exists before the update.
- The accessibility tree was inspected, not just the rendering.
