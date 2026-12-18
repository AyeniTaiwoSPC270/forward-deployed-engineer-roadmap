# Keyboard, focus, and the parts nobody tests

> Focus is the cursor of the keyboard user. Every interface has one whether you manage it or not; unmanaged, it is lost, trapped, or invisible.

## The keyboard contract

Six rules that cover the whole interaction model:

1. **Everything operable is reachable** with Tab, in an order that matches the visual order.
2. **Focus is always visible**, with a ring that meets 3:1 contrast against its surroundings.
3. **No focus traps**, except a modal, which traps deliberately and releases on close.
4. **Enter and Space activate** buttons; Enter follows links; arrows move within composite widgets.
5. **Escape dismisses** anything that overlays or expands.
6. **Focus is managed** when content is inserted, removed, or moved: into a modal, to the error summary, to new content after navigation within a single-page app.

Rule 1 is where most products fail, and rule 6 is where most single-page applications fail. The first is a markup problem; the second is a design problem, because nothing in the visual design forces you to think about where the user was.

## Tab order, and the three ways it breaks

**DOM order versus visual order.** CSS `order`, `flex-direction: row-reverse`, and absolute positioning can make the tab order jump around the screen. The fix is to keep the DOM in reading order and use CSS only for presentation, or to accept a different visual order.

**Positive `tabindex`.** `tabindex="1"` puts an element before everything with `tabindex="0"`, which produces an order nobody can predict and everybody breaks. Use `tabindex="0"` only to make a custom widget focusable, `-1` to make something programmatically focusable but not tabbable. Never use positive values.

**Hidden-but-focusable elements.** A visually hidden menu, a collapsed accordion panel, a `visibility: hidden` element with `display` still rendering — all can receive focus while invisible, producing a keyboard user tabbing into nothing. Ensure hidden means hidden: `display: none`, `hidden`, or `inert`.

## Focus visibility

`outline: none` on a globally focused element is the single most damaging line of CSS in common use. The replacement pattern:

```css
:focus-visible {
  outline: 2px solid #1a3fd0;
  outline-offset: 2px;
}
```

`:focus-visible` keeps the ring for keyboard users and suppresses it for mouse clicks, which is the reason people removed outlines in the first place. A two-pixel ring with a two-pixel offset is visible against both light and dark surfaces; verify the contrast against every background it lands on, including inside dark cards.

If the design system demands a custom style, it must still be unmistakable: a ring, a background change plus a ring, or an inset shadow that is clearly visible. A subtle border colour change is not a focus indicator.

## Focus management in components

**Buttons and links**: native, no work.

**Custom widgets**: `tabindex="0"`, handle Enter and Space, announce role and state.

**Composite widgets** (tabs, menus, grids, listboxes): one tab stop for the whole widget, arrow keys to move between items, Home/End to jump. This is the "roving tabindex" pattern. A tab bar where every tab is a tab stop is technically usable and practically awful.

**Modals**:

1. On open, move focus to the first meaningful element inside (or the dialog itself if it is a confirmation).
2. Trap Tab within the dialog.
3. On close, return focus to the element that opened it.
4. Background content is `aria-hidden` or `inert`, not merely covered.
5. Escape closes, unless the action is destructive and unconfirmed.

Use `<dialog>` where possible: it provides the trap, Escape, and the top layer. It still requires you to manage initial and returning focus.

**Single-page application route changes**: focus the `h1` of the new page (with `tabindex="-1"`) or the `main` landmark, so the screen reader announces the new context. Without this, a route change is silent and the user believes nothing happened.

**Insertions and deletions**: when removing an item from a list, move focus to the next item, not to the top of the page. When a row is deleted from a table, announce the deletion and keep focus nearby.

## Skip links and bypass blocks

A keyboard user should not have to Tab through forty navigation links to reach the content. Two mechanisms:

- **A skip link**: the first focusable element, visually hidden until focused, jumping to `#main`.
- **Landmarks**: `main` gives screen reader users a direct jump without any extra code.

The skip link must be visible when focused — a link that is clipped to one pixel is fine for screen readers and useless for sighted keyboard users, and sighted keyboard users are the majority of keyboard users.

## The two-minute keyboard test

Run it per feature, before code review:

1. Unplug the mouse. Reload.
2. Tab from the top: is the first stop the skip link? Does the ring appear on everything?
3. Reach the primary action: how many Tab presses? Is the count reasonable (under about ten for a form, under three for a page's main action)?
4. Activate it with Enter, then Space. Both must work for buttons.
5. Open any overlay; Tab around inside; press Escape; confirm focus returned to the trigger.
6. Complete the whole task with the keyboard. If you cannot, the feature is not done.

Two minutes, and it catches the defects that would otherwise reach an audit. The failure mode this prevents is the most embarrassing one: the primary action of the product being unreachable for anyone without a mouse.

## Drag, hover, and gesture alternatives

Three interaction types need explicit alternatives:

**Drag and drop** — must have a keyboard equivalent: select, then move with controls or keyboard shortcuts. Pointer-based reordering without an alternative fails 2.5.7.

**Hover-only content** — tooltips and menus that appear on hover must also appear on focus, and be dismissible with Escape without moving focus. Content available only on hover fails 1.4.13.

**Path-based gestures** — a swipe or a drawn pattern must have a simple alternative (a button), unless the gesture is essential.

These are the features that ship late and unmeasured, because they are the ones the designer demoed with a mouse.

## Testing with real input, honestly

Turn off your trackpad for a day, or for one task per day. Nothing else produces the same quality of feedback, because it is the only way to feel the cost of a Tab order or a missing focus ring.

Then test with someone who uses a keyboard because of a motor impairment, if the client can arrange it. Their patience with a 0.2-second animation is zero, and their tolerance for a focus ring that is technically present but faint is also zero. One session of that is worth a month of checklists.

:::practice "Fix focus in a real overlay"
1. Take a modal or drawer in your product.
2. Implement: initial focus, trap, Escape, focus return, background inert, and a visible ring on every control inside.
3. Unplug the mouse and complete the modal's task. Then tab past the last control: does focus stay inside?
4. Close it and confirm focus returns to the exact trigger element.
5. Repeat for a route change in a single-page app: confirm focus and announcement of the new page.
:::

:::resources
WATCH | Keyboard navigation and focus management for accessible components (search: keyboard accessibility focus management modal) | https://www.youtube.com/results?search_query=keyboard+accessibility+focus+management+modal+focus+trap | implement the modal focus pattern
READ | the chapter once more after the video | — | find the outline:none in your CSS
:::

:::checklist
- Every interactive element is reachable by Tab in visual order.
- Focus is always visible with a compliant ring; `outline: none` appears nowhere unaccompanied.
- Escape dismisses overlays; focus returns to the trigger.
- Composite widgets have one tab stop and arrow-key navigation.
- Route changes move focus and announce the new context.
