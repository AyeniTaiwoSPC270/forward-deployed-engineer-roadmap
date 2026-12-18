# Forms and errors

> A form is the highest-risk surface in any product: it is where the user does the work, where the system asks questions, and where failures are most costly. It is also where accessibility defects cluster.

## The anatomy of an accessible field

Every input needs five things, and the absence of any one of them is a defect:

```html
<div class="field">
  <label for="email">Work email</label>
  <input id="email" name="email" type="email"
         autocomplete="email" required
         aria-describedby="email-help email-error"
         aria-invalid="true">
  <p id="email-help">We use this for invoices.</p>
  <p id="email-error" role="alert">Enter an email with an @ and a domain.</p>
</div>
```

1. **A label**, associated with `for`/`id`, visible, and not a placeholder.
2. **Help text**, linked by `aria-describedby`, present before submission.
3. **An error message**, linked by `aria-describedby`, styled and worded for a human.
4. **State**: `aria-invalid`, `required` or `aria-required`, `disabled` or `readonly` — announced, not only styled.
5. **The right input type and `autocomplete`**, so mobile keyboards and password managers work.

The last item is accessibility and usability at once: `inputmode="numeric"` for a card number, `autocomplete="one-time-code"` for a code, `autocomplete="email"` for an email. It reduces typing for everyone and is essential for motor impairment.

## Labels, not placeholders

A placeholder disappears the moment the user types, is frequently not announced by screen readers, and fails contrast because designers choose pale grey. The common pattern of placeholder-as-label produces forms where users forget what a field was for mid-entry.

When space is tight, use a visually hidden label plus a floating label, not a bare placeholder. And never use `title` as the label — it is not reliably announced and is invisible on touch devices.

## Grouping and structure

- Related inputs in a `<fieldset>` with a `<legend>`: address fields, radio groups, checkbox lists. The legend is announced when focus enters the group, which is the only way a screen reader user knows the group's purpose.
- One `h1` per page, sections described by headings, so the form can be navigated rather than walked.
- Multi-step forms: announce the step ("Step 2 of 4, payment details") in a heading and, on change, move focus to it.
- Never split a single question into multiple inputs without announcing the group purpose.

## Validation: the timing rules

Three timings, three rules:

**On submit** — the default, and the safest. Validate, then move focus to an error summary at the top of the form.

**On blur** — acceptable for format checks if the message is gentle and the field remains editable. Aggressive blur validation ("this is not a valid email" while the user is still typing) is the most common source of frustration.

**On input** — only for positive feedback ("Password strength: good"), never for errors, because every keystroke of a partially typed email is "invalid".

The error summary is the important mechanism:

```html
<div role="alert" tabindex="-1" id="error-summary">
  <h2>There are 3 problems with this form</h2>
  <ul>
    <li><a href="#email">Enter an email with an @ and a domain</a></li>
    <li><a href="#date">Choose a date in the future</a></li>
    <li><a href="#terms">Accept the terms to continue</a></li>
  </ul>
</div>
```

On submit failure: focus the summary, so the screen reader reads the count and the list; each item is a link that jumps to and focuses the field. Without this, a screen reader user submits, hears nothing, and does not know the form failed.

## Writing error messages

An error message answers three questions: what went wrong, where, and what to do. "Invalid input" answers none.

| Bad | Good |
|---|---|
| Invalid email | Enter an email with an @ and a domain, for example name@company.com |
| Error: field required | Enter your date of birth; we need it to verify your age |
| Password too weak | Use at least 12 characters, including one number — or a passphrase of four words |
| Something went wrong | We could not save your changes because the connection dropped. Try again; your text is saved on this device |

Rules: **say what to do**, **do not blame** ("you entered" is fine, "invalid user" is not), **include an example** when the format is not obvious, and **never expose a stack trace or an error code alone**.

## Preserving user input

The most damaging form defect is losing what the user typed. Two rules:

- **Never clear a form on validation failure.** Return it with values and errors in place.
- **Preserve input on navigation and timeout**, with a warning before an expiry, and a way to extend.

For long forms, save drafts locally. For a client's internal tool where a user types an 800-word case note, losing it once produces a support conversation that costs more than the feature.

## Time limits and session expiry

WCAG 2.2.1: users must be able to turn off, adjust, or extend a time limit, unless it is essential. In practice:

- Warn at least 20 seconds before expiry, with a single-keypress extension.
- Announce the warning through a live region.
- Do not refresh the page on extend; preserve state.
- If a session must expire for security, save the draft and restore it after re-authentication.

The pattern that fails: a 15-minute timeout with a modal asking "still there?" that keyboard users cannot reach because focus is behind it.

## Autofill, password managers, and paste

Three features that accessibility and security teams both care about, and that teams accidentally break:

- **`autocomplete` attributes** on every field. Without them, password managers fail and users with motor impairment retype.
- **Do not block paste** in password or card fields. Blocking paste prevents password manager use and is a usability defect for anyone who cannot type quickly.
- **Do not require re-entering an email** "for confirmation" when a paste-block or autofill would have handled it.

## Testing a form properly

1. Complete it with the keyboard only, including a deliberate error. Confirm focus lands on the summary and the field links work.
2. Complete it with a screen reader. Every field must announce its label, help text, required state, and error.
3. Zoom to 400% and confirm nothing overlaps or is clipped.
4. Submit empty, then with three errors: does it announce the count?
5. Abandon mid-way, navigate away, come back: is the input preserved?
6. Turn on high contrast mode: are error borders still visible?

Six checks, twenty minutes, and they find the defects that audits charge for.

## The pattern library approach

Forms are where a component library earns its keep. Build once:

- `<Field>` with label, help, error, and the `aria-describedby` wiring.
- `<ErrorSummary>` with focus management.
- `<Fieldset>` with legend and group description.
- `<DateInput>`, `<Combobox>`, `<FileUpload>` with documented keyboard patterns.

Then the cost of a new form is composition, not accessibility work. The failure mode is a library with a `<Field>` that omits the error association — one defect, copied a hundred times. Test the components, not just the pages.

:::practice "Build and break a form"
1. Build a five-field form with the accessible field structure, help text, and validation on submit.
2. Add an error summary with focus management and per-field links.
3. Write all error messages as instructions rather than statements.
4. Test with keyboard, screen reader, 400% zoom, and forced colours.
5. Deliberately fail validation after typing, and confirm nothing is lost.
:::

:::resources
WATCH | Accessible forms, labels, validation, and error summaries (search: accessible forms validation error messages screen reader) | https://www.youtube.com/results?search_query=accessible+forms+validation+error+messages+screen+reader | wire one field's describedby by hand
READ | the chapter once more after the video | — | find the form in your product that clears on error
:::

:::checklist
- Every input has a visible label, help text, and linked error message.
- Input types and `autocomplete` are set; paste is never blocked.
- Errors are instructions, announced through a summary that receives focus.
- Input survives validation failure, navigation, and session extension.
- The form's components are tested once, not the pages repeatedly.
