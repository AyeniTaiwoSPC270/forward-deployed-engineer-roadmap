# Email, SMS, and messaging channels

> Messaging is the integration everyone underestimates: it looks like a function call, behaves like a queue, and carries legal obligations.

## The shape of a send

Sending a message is not a synchronous operation with a boolean result:

1. You submit a message to a provider.
2. The provider accepts or rejects it (accepted is not delivered).
3. Delivery happens asynchronously, possibly seconds or hours later.
4. A delivery event (delivered, bounced, complained, failed) arrives by webhook.
5. The user may act on it, or report it as spam.

Design for the whole chain. "It returned 200" means accepted, nothing more.

## Email: the parts that decide deliverability

- **Authentication**: SPF, DKIM, and DMARC on the sending domain. Without them, mail lands in spam or is rejected.
- **Domain separation**: transactional mail on a subdomain (`mail.example.com`), marketing on another. A marketing complaint must not damage password resets.
- **Reputation**: start with low volume, warm up gradually, and keep bounce and complaint rates low.
- **Content**: a plain-text part, a sensible HTML part, a real reply-to, and no image-only emails.
- **Links**: use a tracked domain you control, and make the link work if tracking is blocked.

These are infrastructure tasks, done once, that determine whether any of your code matters.

## Transactional versus marketing

Keep them separate, in code, in domain, and in law:

- **Transactional**: a receipt, a password reset, a booking confirmation. Triggered by the user's action, expected, and allowed under most consent regimes.
- **Marketing**: a newsletter, an offer, a re-engagement. Requires consent, an unsubscribe that works immediately, and a record of the consent.

Mixing them is the most common compliance mistake. A receipt with a promotional banner can reclassify the whole message.

## SMS and its constraints

- **Length**: 160 GSM-7 characters per segment; Unicode messages are shorter. Long messages are billed per segment and can arrive out of order.
- **Sender id**: alphanumeric ids are not supported everywhere, and replies may not work.
- **Delivery**: best effort; a "delivered" receipt means the network accepted it, not that a human read it.
- **Cost**: per segment, per country; a naive message can cost ten times the estimate.
- **Regulation**: consent, opt-out keywords, and quiet hours vary by country.

For anything important, prefer a link to a page over a long SMS.

## Push and in-app channels

Push has its own chapter in the mobile book; here the integration concern is the pipeline:

- One service decides which channel to use: push if the app is installed and permitted, SMS if not, email as a fallback.
- Preferences per category, stored on the server, enforced at send time.
- Quiet hours and frequency caps applied centrally, not per feature.
- Idempotency per notification, so a retry does not double-send.

A single "notify" service prevents every feature from inventing its own rules.

## Templates and versioning

- Templates live in the repository or a managed store, versioned, with a review step.
- Variables are validated before render; a missing name produces "Hi ," in production.
- Every template has a plain-text version and a locale.
- Preview and test-send actions exist for the client's team.
- Changing copy is a change with an owner and a date, not a database edit by anyone.

## The event pipeline

- Store every message with an id, recipient, template, status, and provider id.
- Ingest delivery events into the same record: accepted, delivered, bounced, opened, clicked, complained.
- Suppress on hard bounce and complaint; never send again to that address.
- Keep a suppression list per channel, shared across features.

Without the pipeline, you cannot answer "did they get it?", which is the most common support question in any product.

## Consent and compliance

- Record consent with a timestamp, a source, and the exact wording shown.
- Honour unsubscribe immediately, across all systems, with a processing delay under a minute.
- Include a physical address in marketing email where required.
- Keep a preference centre; a one-click unsubscribe is required in many jurisdictions.
- Do not buy lists. It destroys deliverability and creates legal exposure.

Compliance here is not paperwork; it is the difference between mail that arrives and mail that does not.

## Rate, reputation, and abuse

- Cap per recipient and per domain; a bug that sends 10,000 emails to one address can get your domain blocked.
- Rate-limit password resets and verification codes per account and per IP; these are the most abused endpoints.
- Monitor complaint rate, bounce rate, and spam-trap hits; they are leading indicators of a block.
- Have a plan for a block: a second provider, a warm-up, and a message to the client.

## Testing messaging

- A test send to a real inbox, not only to a mock.
- A bounce simulation and confirmation of suppression.
- An unsubscribe that takes effect on the next send.
- A template with a missing variable, rejected before send.
- A duplicate submit that sends once.

:::practice "Build the pipeline"
1. Add SPF, DKIM, and DMARC to a test domain and verify with a checker.
2. Send a transactional email and record the delivery event.
3. Implement suppression on hard bounce and confirm the next send is blocked.
4. Add a preference centre with immediate effect.
5. Test a missing template variable and reject it before send.
:::

:::resources
WATCH | Email and SMS integration — deliverability, events, and consent (search: transactional email deliverability spf dkim dmarc webhooks) | https://www.youtube.com/results?search_query=transactional+email+deliverability+spf+dkim+dmarc+webhooks | list three authentication records
READ | your provider's event types | — | map them to your states
:::

:::checklist
- The send is modelled as accepted, then delivered, with events stored.
- SPF, DKIM, and DMARC are configured, and domains are separated by purpose.
- Every message has a stored record and a suppression list applies across features.
- Consent, unsubscribe, and quiet hours are enforced at send time.
- Rate limits exist per recipient and per account, and abuse cases are monitored.
