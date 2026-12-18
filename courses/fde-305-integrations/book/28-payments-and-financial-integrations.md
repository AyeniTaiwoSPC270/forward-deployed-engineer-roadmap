# Payments and financial integrations

> Money integrations fail differently: a duplicate is a refund and a phone call, a rounding error is an audit finding, and a status you guessed is a fraud report.

## The lifecycle is more than one call

A payment is a sequence of states, not a function:

1. **Intent**: the amount, currency, customer, and description.
2. **Authorisation**: the issuer reserves the funds.
3. **Capture**: the funds are taken, fully or partially.
4. **Settlement**: money moves between banks, days later.
5. **Refund or chargeback**: money returns, partially or in full.

Each transition has its own API call, its own failure modes, and its own idempotency key. A design that treats "charge" as one call will produce uncaptured payments, double captures, and refunds that do not reconcile.

## Integer money, always

- Store amounts in minor units (pence, cents) as integers.
- Store the currency code beside the amount; an amount without a currency is meaningless.
- Never use floating point for money, in the client or the server.
- Know the exponent per currency: 2 for GBP, 0 for JPY, 3 for KWD.
- Round once, at a defined point, with a defined rule (banker's rounding is a common contract).

Then test the cases that break: a 50% discount on 1p, a tax rate applied to a negative line, a refund of part of a discounted order.

## Idempotency is mandatory

Every money-mutating call needs a key generated when the user acts, not when the request is sent (Chapter 8):

- Authorisation: key per checkout attempt.
- Capture: key per payment plus the capture number.
- Refund: key per refund request; a retry must not refund twice.

The provider's own idempotency support is the mechanism; your outbox is the durability. Both are needed.

## The webhook is the truth

Payment providers confirm asynchronously. Your redirect or client callback is a hint; the webhook is the record:

- Verify the signature over the raw body.
- Store the event, acknowledge fast, process in a worker.
- **Re-fetch the object from the provider** before changing state. The event tells you something changed; the API tells you what it now is.
- Ignore events older than the version you have applied.
- Handle events arriving before the object exists (retry later).

Never mark an order paid from a client callback alone. A user can close the browser after paying; they can also forge the callback.

## Amounts must be recomputed server-side

The client sends what it thinks the total is. The server recomputes from the cart, the prices, the tax rules, and the currency. If they differ, reject and log.

This single rule prevents most price manipulation and most "the total was wrong" tickets.

## Refunds, partials, and disputes

- Refunding a partial amount requires tracking the refunded total per payment.
- Multiple partial refunds must not exceed the captured amount; enforce with a conditional update, not a read-then-write.
- A chargeback is a separate flow with a deadline and evidence requirements; treat it as a case, not a refund.
- Reconcile refunds against settlement reports, not just against API responses.

## Settlement and reconciliation

The provider settles in batches, with fees deducted and a reference. Your books must match:

- Import the settlement report daily.
- Match each line to a payment by the provider's id.
- Compare gross, fees, and net; a mismatch is a finding.
- Track the settlement date separately from the payment date.

Without this, revenue reporting is a guess, and the finance team finds out at the quarter end.

## Fees, tax, and rounding

- Do not compute processor fees yourself unless you must; use the reported fee.
- Tax rules belong on the server, versioned, with an effective date.
- Rounding for tax and for totals may use different rules; document both.
- Multi-currency orders need an exchange rate with a source and a timestamp, stored with the order.

## PCI scope and card data

The cheapest way to pass PCI is to never touch card data:

- Use the provider's hosted fields or mobile SDK so the card number never reaches your servers.
- Store only the provider's token and the last four digits.
- Never log a request body from a payment endpoint.
- If you must handle card data, the scope and the audits grow by an order of magnitude; avoid it.

## Fraud and risk

- Use the provider's risk rules first, then add your own for the cases they miss.
- Velocity limits per card, per customer, and per IP.
- Block obvious patterns (many cards, one device) but keep a manual review path.
- Never silently decline without telling the customer something they can act on.

## Testing money paths

- Authorise, capture, refund, partial refund: the full sequence against the sandbox.
- A timeout after capture, then retry: one capture.
- A webhook delivered twice: one state change.
- A webhook arriving before the payment exists: retried, then applied.
- A currency with zero decimals: correct amount.
- A settlement report with a fee: reconciles.

Money tests are the cheapest insurance in the book.

:::practice "Trace one payment"
1. Draw the full lifecycle for one order, with the API call and the idempotency key at each step.
2. Recompute the total server-side and reject a mismatch.
3. Handle the webhook by re-fetching the object, twice.
4. Implement a partial refund with a conditional update.
5. Match one day of settlement lines to payments and compare fees.
:::

:::resources
WATCH | Payments — authorisation, capture, refunds, and webhooks (search: payment integration lifecycle authorization capture refund webhooks) | https://www.youtube.com/results?search_query=payment+integration+lifecycle+authorization+capture+refund+webhooks | draw the five states
READ | your provider's idempotency and webhook documentation | — | check the event ordering rules
:::

:::checklist
- The lifecycle is modelled as states, each with an idempotency key.
- Money is integer minor units with a currency and a known exponent.
- Webhooks are verified, stored, re-fetched, and applied idempotently.
- Totals are recomputed server-side and mismatches are rejected.
- Settlement is reconciled daily against the provider's report.
