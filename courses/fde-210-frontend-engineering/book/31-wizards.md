# Long forms: wizards, validation, and not losing work

> The hardest forms are not the complex ones; they are the long ones, where the user can leave, come back, and expect everything to still be there. A wizard is a state machine with a progress bar.

## Model the steps, not the screens

A wizard has steps, and the step order is data.

```ts
type Step = "customer" | "items" | "shipping" | "payment" | "review";

const steps: Step[] = ["customer", "items", "shipping", "payment", "review"];

const validators: Record<Step, (d: Draft) => string[]> = {
  customer: (d) => [d.name ? "" : "Name is required", d.email.includes("@") ? "" : "Email is invalid"].filter(Boolean),
  items: (d) => (d.items.length ? [] : ["Add at least one item"]),
  shipping: () => [],
  payment: (d) => (d.cardToken ? [] : ["Payment details required"]),
  review: () => [],
};
```

Then navigation is derived: `next` is the next step whose predecessors are valid; `back` always works.

A step list in a `<ol>` with `aria-current="step"` gives the progress indicator for free, and a screen reader announces where the user is.

## One draft object

Do not keep five separate component states. Keep one draft, and one update function.

```tsx
const [draft, setDraft] = useState<Draft>(() => loadDraft() ?? emptyDraft);
const update = <K extends keyof Draft>(k: K, v: Draft[K]) =>
  setDraft(d => ({ ...d, [k]: v }));
```

Pitfalls: **nested objects** need a nested update helper, or an immutable library; and a draft that grows to a hundred fields should be a reducer with typed actions (`draftReducer`), so every transition is in one place and testable.

## Persist the draft

A long form loses work on a refresh, a crash, or a phone call.

```tsx
useEffect(() => {
  const id = setTimeout(() => saveDraft(draft), 500);
  return () => clearTimeout(id);
}, [draft]);
```

- **Debounce** (500–1,000 ms) so you are not writing on every keystroke.
- **Key by user and flow** (`draft:checkout:user_123`), so two tabs do not collide.
- **Version the draft shape**; an old draft that no longer parses must be discarded, not crash the form.
- **Clear on submit**, and tell the user you restored a draft — silently restoring is confusing.

`sessionStorage` for a single-tab flow; IndexedDB when the draft includes files.

## Validate at the right moment

Four timing choices, and each is right somewhere.

- **On blur**: validate the field the user just left. Good default.
- **On submit**: always, and focus the first invalid field.
- **On change after a failed submit**: yes, so the error clears as it is fixed.
- **On change before any submit**: no. Showing "invalid email" while someone types the first character is hostile.

```tsx
const [touched, setTouched] = useState<Record<string, boolean>>({});
const showError = (field: string) => (touched[field] || submitted) && errors[field];
```

## Schema validation, reused

Share one schema between client and server where you can. `zod` is the common choice.

```ts
const PaymentSchema = z.object({
  cardToken: z.string().min(1),
  billingZip: z.string().regex(/^\d{5}(-\d{4})?$/),
}).refine(d => d.cardToken !== "", { message: "Card details are required" });
```

The same schema validates the request server-side, so the client message and the server rejection cannot disagree.

## Submitting

Three rules that prevent most duplicate-order incidents.

```tsx
const submit = async () => {
  const problems = validateAll(draft);
  if (problems.length) { focusFirst(problems); return; }
  setStatus("submitting");
  try {
    await api.createOrder(draft, { idempotencyKey });
    setStatus("done");
    clearDraft();
  } catch (e) {
    setStatus("error");
    setError(friendly(e));
  }
};
```

**Disable while submitting**, and show a spinner in the button.

**One idempotency key** generated when the wizard opens and reused for every retry of that submission.

**A success that is unambiguous**: navigate to the created record, not back to an empty form.

## Partial saves

Some wizards should save server-side as they go (an insurance quote, an onboarding). That changes the model: the draft has an id, and each step is a PATCH.

```ts
await api.patch(`/applications/${id}`, { step: "shipping", data: shippingData });
```

Benefits: users can resume on another device, and the server sees progress for abandoned-flow analytics. Costs: more requests, and a half-valid record the backend must tolerate.

## Errors and focus

On an invalid submit:

1. **Scroll to** and **focus** the first invalid field.
2. **Announce** the number of problems in a live region: "3 fields need attention."
3. **Link** each summary item to its field.
4. **Keep the user's input** — never clear a form on error.

```tsx
<h2 tabIndex={-1} ref={headingRef}>Please fix 3 fields</h2>
```

## A review step that is useful

The review screen is where the user catches your bugs. Show the values, with an edit link beside each group that jumps back to that step.

```tsx
<Summary label="Customer" onEdit={() => go("customer")}>
  <dt>Name</dt><dd>{draft.name}</dd>
  <dt>Email</dt><dd>{draft.email}</dd>
</Summary>
```

Do not make the review step read-only-and-final without a way back.

## Accessibility in a wizard

- **Announce step changes** with a live region ("Step 2 of 5, Shipping").
- **Move focus** to the step heading on change, so the keyboard user starts in the new content.
- **Group fields** with `<fieldset>`/`<legend>`.
- **Do not disable the Next button** without explaining why; a disabled button with no message is a dead end. Allow the click, then show the errors.

## Testing a wizard

- Fill step one, go back, and confirm values persist.
- Refresh in the middle and confirm the draft restores.
- Submit with an empty required field and confirm focus lands there.
- Double-click Submit on a slow network and confirm one record.
- Break the API on submit and confirm the draft is not lost.
- Complete with the keyboard only.

:::practice "Build a four-step form"
1. Model the steps and validators as data.
2. Keep one draft and persist it, debounced, with a version.
3. Show errors on blur and after submit, and focus the first invalid field.
4. Generate one idempotency key and prove a double submit creates one order.
5. Add a review step with edit links.
6. Run the six tests, including keyboard only.
:::

:::resources
WATCH | Long forms: wizards, validation, and not losing work — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+long+forms+wizards+validation+losing+work | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Steps and validation are data, and the draft is one object that survives refresh.
- Submit is disabled while pending and idempotent across retries.
- Invalid submits move focus to the first problem and keep the input.
:::
