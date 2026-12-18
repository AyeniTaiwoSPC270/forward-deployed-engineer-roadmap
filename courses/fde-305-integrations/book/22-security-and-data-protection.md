# Security and data protection

> An integration is a door between two systems. Most of the security work is deciding who holds the key, what they can reach through it, and what happens when the door is left open.

## The threat model in one page

- **Who could attack**: an external attacker with a leaked key, a malicious insider at the vendor or the client, a compromised dependency, a curious user with API access.
- **What they want**: customer data, the ability to move money, the ability to change records, or simply disruption.
- **What protects you**: least privilege, signature verification, tenant isolation, encryption, audit, and rate limits.

Write this page. It is the basis for every control and the answer to a client's security questionnaire.

## Data in transit and at rest

- **In transit**: TLS 1.2 or better, certificate validation on, no disabling for convenience. Pin only with a rotation plan.
- **At rest**: encrypted disks, encrypted columns for sensitive fields (tokens, national ids), encrypted backups.
- **In the queue**: encrypt messages containing personal data, or reference the record by id and fetch it.
- **In logs**: never. Redact at the logger.

A queue is a database you forgot about; treat its contents with the same care.

## Personal data minimisation

Collect what the integration needs and nothing else:

- Do not copy a full customer record when you need a name and an id.
- Do not store card data; use the vendor's token.
- Do not keep raw payloads longer than the debugging window.
- Do not log request bodies, ever, even at debug level in production.

Minimisation reduces the impact of every other failure, and it is the cheapest control available.

## Data processing agreements and residency

Client work usually involves a DPA and a region requirement:

- Know where each vendor stores data and where it processes it.
- Know the sub-processors, because the client's DPA will ask.
- Know the retention period and the deletion mechanism.
- Know the notification window for a breach, which is often 24 or 72 hours.

Put this in a table in the integration documentation. It is asked for in every procurement, and finding the answer in a week is a deal risk.

## Access control at the boundary

- Each integration has its own credentials, scoped to its needs (Chapter 3).
- Humans do not use the integration's credentials; they use their own identity.
- Admin actions on the integration (pause, replay, rotate) are audited.
- Break-glass access exists, is time-boxed, and is reviewed.

The pattern to avoid: a shared "integration" user with broad rights and no audit, used by everyone when something breaks.

## Input validation at the boundary

Every webhook, file, and API response is untrusted:

- Validate types, lengths, ranges, and enums.
- Sanitise anything that reaches HTML, SQL, a shell, or a template.
- Reject oversized payloads early.
- Do not deserialise untrusted data into objects with behaviour (no `eval`, no unsafe YAML).
- Check the tenant on every event, even a signed one.

A signed webhook proves the sender, not the content's safety.

## Replay and tampering

- Timestamp tolerance on signed requests, so an old capture is useless.
- Store processed event ids, so a replay is a no-op.
- Verify the signature over the raw body, including everything that matters.
- Use HTTPS only; an HTTP endpoint with a signature is still readable.

## Supply chain

Integrations lean on libraries and vendors:

- Pin dependencies and review new ones.
- Run a vulnerability scan in CI.
- Know which vendor SDKs are in the artifact, and their permissions.
- Prefer a direct HTTP call to a heavy SDK when the SDK is unnecessary.

A compromised SDK in an integration runs with your credentials.

## Incident response for data

If data may have leaked:

1. Contain: revoke keys, disable the endpoint, block the source.
2. Assess: which records, whose data, how many.
3. Notify per the contract and the law, within the window.
4. Fix the cause, not just the symptom.
5. Write the post-incident note for the client.

Rehearse step 1 once: the first revocation should not be the first time anyone looks for the button.

## The security review checklist

Before handover:

- [ ] Credentials scoped, rotated, inventoried.
- [ ] TLS enforced, certificate validation on.
- [ ] Tenant isolation tested adversarially.
- [ ] Webhook signatures verified with a timestamp window.
- [ ] No personal data in logs, queues, or exports beyond need.
- [ ] DPA, region, retention, and breach notification documented.
- [ ] Audit log for credential and admin changes.
- [ ] Dependency scan clean, with a plan for findings.

Eight items, each with evidence, and the review becomes a conversation rather than a gamble.

:::practice "Attack your own boundary"
1. Write the one-page threat model.
2. Replay a webhook from an hour ago and confirm it is rejected.
3. Check every log line for personal data and tokens.
4. Test tenant isolation with two tenants, by id.
5. Fill in the eight-item checklist with evidence.
:::

:::resources
WATCH | Security at the boundary — least privilege, replay, and data protection (search: api security webhook signature replay attack data protection) | https://www.youtube.com/results?search_query=api+security+webhook+signature+replay+attack+data+protection | list the four controls
READ | OWASP API Security Top 10 | — | map one item to your integration
:::

:::checklist
- A one-page threat model exists and names the controls.
- TLS everywhere, with secrets encrypted at rest and in queues.
- Data is minimised, and payloads are not kept longer than needed.
- Every inbound request is validated and tenant-checked.
- The eight-item security review is completed with evidence before handover.
