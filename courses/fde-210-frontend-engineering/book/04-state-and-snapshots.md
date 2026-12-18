# Chapter 4 — State is a snapshot, not a variable

`useState` returns a value and a setter. The value is **constant for the duration of one render**. It is not a live variable that changes when you call the setter; it is the value React handed this particular invocation of your function, like a parameter.

```tsx
function Counter() {
  const [count, setCount] = useState(0);

  function handleClick() {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
    console.log(count);        // 0 — this render's value
  }

  return <button onClick={handleClick}>{count}</button>;
}
```

One click increments by **one**. All three calls close over the same `count` (`0`) and each schedules the state to be `1`. The `console.log` prints `0`, forever, for that render. This is the "stale closure" that people blame on React and that is really just JavaScript's lexical scoping.

The functional form fixes the arithmetic:

```tsx
setCount((c) => c + 1);
setCount((c) => c + 1);
```

React queues the updaters and applies them in order at the next render, so the result is `2`. Use the functional form whenever the next state depends on the previous state — which is most of the time in event handlers that fire rapidly, in effects, and in anything asynchronous.

## Setting state schedules a render

`setCount(1)` does not mutate anything you can observe this tick. It tells React: "the next render should see `1`". React may batch several setters into one render, may render later, and may bail out entirely if the value is `Object.is`-equal to the current one. Three consequences:

1. **You cannot read the new state on the next line.** Pass the value you computed, or compute it in the child, or use an effect if you genuinely need to react.
2. **Bailing out needs a stable value.** `setItems([...items])` always creates a new array, so React always re-renders, even when the contents are identical.
3. **Renders are per component, not per event.** A click that sets state in three components may produce three renders or one, depending on where the state lives.

## Objects and arrays are replaced, not merged

```tsx
const [form, setForm] = useState({ id: "", note: "" });
setForm({ note: "hello" });          // id is gone
setForm((f) => ({ ...f, note: "hello" }));   // correct
```

`useState` does not deep-merge like `setState` in class components did. Every update produces a new object, which is exactly what makes `Object.is` comparison cheap and what makes immutability load-bearing: React decides whether to re-render by comparing references, so mutating in place both loses the update and breaks memoisation later.

## State is per position

Two `<Counter />` elements have two independent states. The state belongs to the component instance at a position in the tree, and the position is decided by reconciliation (chapter 6). Conditional rendering therefore does something subtle:

```tsx
{isEditing ? <Editor /> : <Viewer />}
```

Switching to `Editor` mounts a new instance with fresh state; switching back destroys it. If the draft must survive, the state has to live in the parent or be lifted out of the branch.

:::practice "Prove it"
Write a component with a button that logs `count` and a setter called twice. Add a `setTimeout` that logs `count` after one second and predict both numbers before running. Then fix it with the functional form and explain, in one sentence, why the second log was stale.
:::

:::resources
WATCH | Chapter 4 — State is a snapshot, not a variable — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+4+state+snapshot+variable | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
