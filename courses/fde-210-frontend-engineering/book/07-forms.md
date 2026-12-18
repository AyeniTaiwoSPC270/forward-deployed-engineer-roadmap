# Chapter 7 — Forms: controlled, uncontrolled, and validated

A form is a state machine with a submit button. The browser has opinions about that machine (it holds values, validates, resets on submit, restores on back), and React has a different opinion (state lives in JavaScript). Most form bugs are the two opinions disagreeing.

## Controlled inputs

```tsx
const [status, setStatus] = useState<Status>("open");

<select value={status} onChange={(e) => setStatus(e.target.value as Status)}>
  <option value="open">Open</option>
  <option value="paid">Paid</option>
</select>
```

The DOM's value is whatever React last rendered. Typing fires `onChange`, state updates, the component re-renders, and the input shows the new value. The input is a *projection* of state, so validation, formatting and cross-field rules all have one place to live.

Two consequences to internalise:

- **Every keystroke is a render.** For a large form, that is fine; if it is not, the problem is the component tree, not the input (chapter 12).
- **`value` without `onChange` is a read-only field**, and React warns. `undefined` flips the input to uncontrolled mid-life, which produces the "changing an uncontrolled input to be controlled" warning; initialise with `""`, never `undefined`.

## Uncontrolled inputs

```tsx
const formRef = useRef<HTMLFormElement>(null);

function onSubmit(e: React.FormEvent) {
  e.preventDefault();
  const data = new FormData(formRef.current!);
  console.log(data.get("reference"));
}
```

Uncontrolled inputs keep the value in the DOM and are read at submit time, via refs or `FormData`. They are the right choice for a simple form, for file inputs (which cannot be controlled), and for integrating non-React widgets. They are the wrong choice when values must drive other UI while typing.

The rule: **controlled when the value affects what is rendered elsewhere; uncontrolled when it is only read once.**

## Validation

Validate on submit for the first pass, then re-validate on change *after* the field has been touched. Validating on every keystroke from the start tells the user "invalid email" while they are typing the first letter.

```tsx
type Errors = Partial<Record<"reference" | "total", string>>;

function validate(draft: Draft): Errors {
  const errors: Errors = {};
  if (draft.reference.trim().length < 3) errors.reference = "At least 3 characters";
  if (!Number.isInteger(draft.total) || draft.total < 0) errors.total = "Whole number, 0 or more";
  return errors;
}
```

`Partial<Record<K, string>>` is the honest type: errors are sparse. Render each message next to its input, tie it with `aria-describedby`, and set `aria-invalid`. Validation without an accessible message is decoration.

## Submission

```tsx
async function onSubmit(e: React.FormEvent) {
  e.preventDefault();
  const errors = validate(draft);
  setErrors(errors);
  if (Object.keys(errors).length > 0) return;
  setSubmitting(true);
  try {
    await save(draft);
  } finally {
    setSubmitting(false);
  }
}
```

Three details that separate a working form from a demo: `preventDefault` before anything asynchronous; a `submitting` flag that disables the button (double submits are real money); and the `finally` so a failed request re-enables it. Never rely on the button's disabled attribute to prevent a double submit from a keyboard or an automated client; the server must be idempotent too.

:::box note "The reset trap"
After a successful submit, reset *draft* state and bump the form's `key` if the form contains uncontrolled inputs. Calling `form.reset()` alone leaves React state stale, and the next render puts the old values back.
:::

:::resources
WATCH | Chapter 7 — Forms: controlled, uncontrolled, and validated — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+7+forms+controlled+uncontrolled+validated | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
