# Accessibility: the parts that are actually required

> Accessibility is not a compliance checkbox. It is the difference between a form that a keyboard user can submit and one they cannot, and most of the work is five habits, not a rewrite.

## Semantics first

A screen reader navigates by structure: headings, landmarks, lists, buttons, links. Using the right element gives you keyboard behaviour, focus, and announcements for free.

```tsx
// wrong: not focusable, no role, no keyboard
<div onClick={save} className="btn">Save</div>

// right
<button onClick={save}>Save</button>
```

The most common substitutions, all of which should be real elements:

| Looks like | Should be |
|---|---|
| clickable div | `<button>` |
| navigation link | `<a href>` |
| toggle | `<input type="checkbox">` or `role="switch"` |
| modal | `<dialog>` or a focus-trapped dialog |
| collapsible | `<details>` / `<summary>` or `aria-expanded` |

A `<div>` with an `onClick` is invisible to the keyboard and to assistive technology. If you must, add `role`, `tabIndex={0}`, and an `onKeyDown` for Enter and Space — which is strictly more code than using a button.

## Headings and landmarks

One `<h1>` per page, headings in order without skipping levels, and landmarks for the major regions.

```tsx
<header>...</header>
<nav aria-label="Main">...</nav>
<main>
  <h1>Orders</h1>
  <section aria-labelledby="recent">
    <h2 id="recent">Recent</h2>
  </section>
</main>
<footer>...</footer>
```

A screen reader user jumps between headings; a page with no headings is a wall of text. Headings are also the cheapest accessibility win in an existing app: add them, and navigation improves immediately.

## Forms, where most failures are

Four requirements.

**Every input has a label**, associated programmatically.

```tsx
<label htmlFor="email">Email</label>
<input id="email" type="email" aria-describedby="email-hint" />
<p id="email-hint">We only use this for receipts.</p>
```

A placeholder is not a label: it disappears on typing and is not reliably announced.

**Errors are announced and associated.**

```tsx
<input id="email" aria-invalid={!!error} aria-describedby="email-error" />
{error && <p id="email-error" role="alert">{error}</p>}
```

`role="alert"` makes the message announced when it appears. Colour alone is not enough: add text and an icon.

**Required fields are marked in the label**, not only with a red asterisk that has no alternative text.

**Group related controls**: `<fieldset><legend>` for radio groups and address blocks.

## Focus management

Focus is the keyboard user's cursor. Losing it is like losing the mouse pointer.

**Never remove focus outlines** without replacing them.

```css
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
```

`:focus-visible` shows the ring for keyboard navigation and not for a mouse click, which is why "outline: none" is no longer a necessary evil.

**Move focus on navigation.** After a route change, focus the `<h1>` or the `<main>` element, so the next Tab starts in the new content. A single-page app otherwise leaves focus on the old link, and the screen reader reads nothing new.

```tsx
useEffect(() => { mainRef.current?.focus(); }, [pathname]);
```

**Trap focus in modals** and restore it on close. The `<dialog>` element does this natively with `showModal()`.

**Skip links**: the first focusable element should be "Skip to content", so a keyboard user does not tab through 40 nav links on every page.

## Live regions

For content that changes without a navigation — a toast, a save confirmation, a search result count — announce it.

```tsx
<div aria-live="polite" className="sr-only">{message}</div>
```

`polite` waits for a pause; `assertive` interrupts. Use `assertive` for errors, `polite` for everything else. Announce text, not whole components.

## Colour and contrast

**Contrast ratios**: 4.5:1 for body text, 3:1 for large text (18.66 px bold or 24 px), 3:1 for UI component boundaries.

**Do not use colour alone** to convey meaning: an error is red *and* has text; a required field is marked *and* labelled.

**Test with a greyscale filter**, which is the fastest way to find colour-only encoding.

## Keyboard completeness

Every interactive element must be reachable and operable with Tab, Enter, Space, arrows and Escape.

- **Tab order** follows the DOM. Do not use positive `tabIndex`; it creates an unpredictable order.
- **Escape** closes a modal, a menu, a dropdown.
- **Arrows** move within a composite widget (tabs, menus, a listbox).
- **Enter/Space** activate.

Test by unplugging the mouse for one task: log in, open a record, edit, save. If any step fails, that is the bug list.

## Motion and zoom

- **`prefers-reduced-motion`**: disable large animations.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

- **Zoom to 200%** must not break the layout. Relative units make this work; fixed pixel heights do not.
- **Text spacing**: users can override line height and letter spacing; the layout must tolerate it.

## Images, icons, and media

```tsx
<img src={chart} alt="Revenue rose 12% in Q3, driven by renewals" />
<img src={decorative} alt="" />          {/* empty alt, skipped by readers */}
<button aria-label="Close dialog"><XIcon aria-hidden="true" /></button>
```

Alt text describes purpose, not appearance. Decorative images get `alt=""`, not a missing alt. Icon-only buttons need an accessible name.

## Auditing, cheaply

1. **Lighthouse accessibility audit** in Chrome devtools: catches missing labels, contrast, and roles.
2. **Keyboard-only pass** of one flow.
3. **A screen reader spot check**: VoiceOver (Cmd+F5 on macOS) or NVDA on Windows, for one form.
4. **`eslint-plugin-jsx-a11y`** in CI: catches the mechanical mistakes at review time.

That is an hour, and it finds most of what a paid audit would.

:::practice "Fix one flow"
1. Run Lighthouse on a form page; list every accessibility finding.
2. Replace two clickable divs with buttons and verify with Tab and Enter.
3. Add labels and error associations to every input; test with a screen reader.
4. Add a skip link and focus management on route change.
5. Fix contrast to 4.5:1 and check with a greyscale filter.
6. Complete a task using only the keyboard and time how long it takes.
:::

:::resources
WATCH | Accessibility: the parts that are actually required — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+accessibility+parts+required | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Interactive elements are real buttons and links, reachable and operable by keyboard.
- Every input has a programmatic label and an announced error.
- Focus is visible, moves on navigation, and is trapped in modals.
:::
