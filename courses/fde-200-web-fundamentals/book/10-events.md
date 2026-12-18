# Events: capture, target, bubble

> A click on a button inside a card inside a list fires listeners on all three, in a specified order, and the order is the reason your modal closes when you click inside it.

The DOM event model has three phases and two stopping points. Every delegation pattern, every "why did this fire twice", and every `stopPropagation` bug comes from getting them wrong.

## The three phases

When an event is dispatched on a target:

1. **Capture** — from the window down to the target's parent, in document order. Listeners registered with `{ capture: true }` run here.
2. **Target** — listeners on the target itself, in registration order.
3. **Bubble** — from the target's parent up to the window. Ordinary listeners run here.

```js
outer.addEventListener("click", () => log("outer capture"), { capture: true });
outer.addEventListener("click", () => log("outer bubble"));
inner.addEventListener("click", () => log("inner"));

// clicking inner logs: outer capture, inner, outer bubble
```

So for a click on a nested element, the order is capture top-down, then target, then bubble bottom-up. `event.eventPhase` is 1, 2, 3.

## delegation: one listener instead of a hundred

Because events bubble, a listener on a container can handle clicks on any descendant:

```js
list.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button || !list.contains(button)) return;
  handle(button.dataset.action, button.closest("li"));
});
```

This is **event delegation**. It is how you handle a list of 10,000 rows without 10,000 listeners, and it keeps working when rows are added later. The `closest` call is the important part: `event.target` may be a `<span>` inside the button, so the handler must walk up to the element that carries the meaning.

## target, currentTarget, and the difference

| Property | Means |
|---|---|
| `event.target` | the element the event was dispatched on (deepest) |
| `event.currentTarget` | the element whose listener is running |
| `event.relatedTarget` | the other element, for focus/blur/mouseover |

Reading `event.target` in a delegated handler and treating it as "the element I care about" is the bug; `closest` fixes it.

## Stopping: preventDefault versus stopPropagation

- `event.preventDefault()` cancels the **default action**: navigation for a link, submission for a form, scrolling for a wheel event. It does **not** stop other listeners.
- `event.stopPropagation()` stops the event travelling further up (or down, if in capture). Other listeners on the same element still run.
- `event.stopImmediatePropagation()` stops the rest of the listeners on the current element too.

```js
link.addEventListener("click", (event) => {
  if (!confirm("Leave this page?")) event.preventDefault();
});
```

`preventDefault` on a submit is how client-side validation keeps the page from reloading. `stopPropagation` on a modal's content is how a click inside does not reach the backdrop's close handler — though the more robust pattern is to check `event.target === backdrop` instead of stopping propagation, because stopping it breaks analytics and other delegations.

## Common events, and the ones with quirks

| Event | Fires on | Note |
|---|---|---|
| `click` | activation | keyboard Enter/Space on a button produces it; on a div, nothing |
| `submit` | form | call `preventDefault` to handle in JS |
| `input` | every value change | the one to use for live validation |
| `change` | committed value | on `blur` for text, immediately for select |
| `focus`/`blur` | no bubbling | use `focusin`/`focusout` to delegate |
| `keydown` | key press | `event.key` is the character; check `Tab`, `Escape` |
| `pointerdown` | mouse/touch/pen | the unified modern pointer events |

`blur` does not bubble, which is why delegated focus handling uses `focusin`. `keypress` is deprecated.

## Keyboard activation

A click handler on a `<div>` never fires from the keyboard. If you must use a non-button, you own `role`, `tabindex`, Enter and Space, and the disabled state:

```js
div.setAttribute("role", "button");
div.tabIndex = 0;
div.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") { e.preventDefault(); activate(); }
});
```

That is a demonstration of why the rule is "use a button". The native element already implements it, correctly, in every browser.

## Event timing and the loop

Events are dispatched from the event loop, after the current task. A handler that computes for 200 ms blocks rendering and input: the page feels frozen. Work that can wait goes in `setTimeout`/`queueMicrotask` or, better, off the main thread entirely.

:::practice "Trace the order, then check"
1. Nested `div`s with capture and bubble listeners on each. Predict the log for a click on the innermost; verify in the console.
2. Build a list with delegation. Add a row after load and confirm the handler works on it.
3. Make a modal that closes on backdrop click without `stopPropagation`. Explain what `event.target === backdrop` buys you.
4. Add live validation on `input`, not `change`, and explain the difference for a paste.
:::

The event model is a small state machine with a clear order. Write down the order before debugging, and most event bugs disappear.

:::resources
WATCH | Events: capture, target, bubble — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+events+capture+target+bubble | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
