# Forms, validation, and the request they build

> The form is the oldest API on the web and still the one most teams reimplement badly. The browser already validates, labels, focuses and submits. Let it.

A form is a contract: named fields in, an HTTP request out. The browser builds the request for you if you use the elements; if you build it by hand you own the encoding, the labels, the keyboard behaviour and the error messages — usually with less care than the platform.

## The skeleton

```html
<form action="/invoices" method="post">
  <label for="amount">Amount (USD)</label>
  <input id="amount" name="amount" type="number" min="0" step="0.01" required>

  <label for="due">Due date</label>
  <input id="due" name="due" type="date" required>

  <label for="note">Note</label>
  <textarea id="note" name="note" rows="3"></textarea>

  <button type="submit">Create invoice</button>
</form>
```

The `name` is the key in the submitted data. The `id` + `for` pair is the label association, which is what makes the label clickable and announced. The `action` and `method` decide the request: `GET` puts the fields in the query string (for search and filters), `POST` puts them in the body (for changes).

## Elements, chosen by the data

| Data | Element | Why |
|---|---|---|
| short free text | `input type="text"` | |
| email, url, tel | matching `type` | mobile keyboard, built-in validation |
| number | `input type="number"` | step and range validation; spinner |
| date, time | `type="date"`, `type="time"` | native picker, ISO value |
| one of a few | `input type="radio"` (same `name`) | all options visible |
| one of many | `select` | compact; no keyboard increment problems |
| many of a few | `input type="checkbox"` | |
| long text | `textarea` | |
| file | `input type="file"` | multipart encoding |

Every one of these comes with a keyboard path and a screen-reader announcement. A `div`-based "select" has neither unless rebuilt, and rebuilding it is a week of work that is usually worse than the native control.

## Validation that works before JavaScript

HTML5 constraints are enforced by the browser and exposed to CSS and the constraint validation API:

- `required`, `minlength`, `maxlength`, `pattern`, `min`, `max`, `step`, `type="email"`.
- `:invalid` and `:user-invalid` style states: `input:user-invalid { border-color: #b3261e; }`.

Crucially, **client validation is a UX feature, not a security control**. Anyone can send `POST /invoices` with `curl`. The server must validate the same rules again, and the error messages should be the same shape so the interface can display them.

```python
# server-side mirror of the same rule, in Python this time
def validate(payload: dict) -> dict:
    errors = {}
    amount = payload.get("amount")
    if amount is None or amount == "":
        errors["amount"] = "Amount is required"
    elif float(amount) < 0:
        errors["amount"] = "Amount must be at least 0"
    return errors
```

## Labels, errors and focus

Three details separate a usable form from a frustrating one:

1. **Every control has a label.** Placeholder text is not a label: it disappears when typing and is not a reliable accessible name.
2. **Errors are associated.** `aria-describedby="amount-error"` on the input, and the message in an element with that id, announced when it appears (`role="alert"` or `aria-live="polite"`).
3. **Focus goes to the first error** after a failed submit, and the error text says what to do — "Amount must be at least 0", not "Invalid input".

```html
<label for="amount">Amount (USD)</label>
<input id="amount" name="amount" type="number" aria-describedby="amount-error" aria-invalid="true">
<p id="amount-error" role="alert">Amount must be at least 0</p>
```

## The request the form builds

With `method="post"` and no `enctype`, the body is `application/x-www-form-urlencoded`:

```
amount=120.00&due=2027-03-01&note=Q1+retainer
```

With `enctype="multipart/form-data"` (required for files), each field becomes a part with headers. With `method="get"`, the same pairs go in the query string, which is why search forms are `GET`: they are bookmarkable and idempotent.

Checkboxes and radios only send a value when checked, and only if they have a `value`. A missing `value` sends `"on"`, which is a classic bug. Unchecked checkboxes send nothing at all, which means the server must treat absence as false.

## Progressive enhancement

The professional pattern: the form works with HTML alone (action, method, server validation, a confirmation page), and JavaScript improves it (inline validation, no full reload). That ordering means a broken script does not break the ability to pay an invoice.

:::practice "Build one form properly"
1. Create a form with a required email, an amount with `min` and `step`, a date, and a textarea. Submit it with JavaScript disabled and inspect the request in the Network panel.
2. Add `:user-invalid` styling and check that it appears only after interaction, not on page load.
3. Submit invalid data with `curl` directly to the endpoint. Confirm the server rejects it despite the browser validation.
4. Tab through the form. Fix any control whose focus ring is invisible and any label that does not focus its input.
:::

The form is the smallest complete vertical slice of a web application: markup, style, validation, request, server, response, error states. If you can build one well, you can build the rest.

:::resources
WATCH | Forms, validation, and the request they build — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+forms+validation+request+they+build | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
