# Data mapping and canonical models

> A vendor's schema is not your domain. Map once, at the boundary, into a model you control — and write down every lossy decision, because the loss is where the bugs live.

## The mapping problem

Two systems record the same customer. Yours has `name`, theirs has `first_name` and `last_name`. Yours has `phone` as a string, theirs as an object with `country_code` and `number`. Yours stores money in pence, theirs in a decimal string with a currency and a tax mode. Yours records a time with a zone, theirs in local time with no zone.

Mapping is not copying fields. It is translation, and translation loses meaning unless you decide what to preserve.

## Define the canonical model

Your canonical model is the shape your application uses everywhere, no matter which vendor produced the data:

```ts
type Money = { amount: number; currency: string };   // amount in minor units
type Timestamp = string;                             // ISO 8601 UTC, with 'Z'
type CustomerId = string;                            // opaque, never parsed
type Customer = {
  id: CustomerId;
  displayName: string | null;
  email: string | null;
  phone: { countryCode: string; number: string } | null;
  createdAt: Timestamp;
  updatedAt: Timestamp;
  source: 'crm' | 'erp' | 'shop' | 'manual';
};
```

Rules that make this model safe:

- **Money is integer minor units plus a currency.** Floating point money produces rounding errors that finance finds.
- **Time is UTC with an explicit offset**, and any local time carries its zone.
- **Ids are opaque strings.** A numeric id may exceed JavaScript's integer range; an id may be a UUID or a composite.
- **Enums have an `unknown` case.** A vendor adds a status; your mapper returns `unknown` and logs it, rather than throwing.
- **Null and missing are distinct.** "Not set" and "cleared" are different operations.
- **Units are in the name**: `weightGrams`, `durationMs`, `amountMinor`.

## One mapper, tested

Put mapping in pure functions and test them:

```ts
export function toCustomer(raw: CrmRecord): Customer {
  return {
    id: raw.Id,
    displayName: [raw.FirstName, raw.LastName].filter(Boolean).join(' ') || null,
    email: raw.Email ? normaliseEmail(raw.Email) : null,
    phone: raw.Phone
      ? { countryCode: raw.PhoneCountry ?? 'GB', number: raw.Phone.replace(/\D/g, '') }
      : null,
    createdAt: parseVendorTime(raw.CreatedDate),
    updatedAt: parseVendorTime(raw.LastModifiedDate),
    source: 'crm',
  };
}
```

Test with a fixture per vendor version, including the awkward ones: a missing field, an empty string, a null, a time with no zone, a currency with two decimal places, a name with a comma. Lab 3 is built on this pattern.

## Lossy mappings, written down

Every mapping that discards information is a risk. Keep a table:

| Field | Vendor | Ours | Loss | Mitigation |
|---|---|---|---|---|
| phone | object | string + country | extension lost | keep raw JSON |
| status | 9 values | 5 values | two map to `other` | alert on `other` |
| address | free text | structured | unparseable lines | keep raw, best effort |
| time | local | UTC | zone assumed | store vendor zone |

"Keep the raw payload" is the standard mitigation: store the original JSON alongside the mapped row, so a mapping bug can be repaired without re-fetching. It costs storage and saves a backfill.

## Normalisation rules

Small decisions with large consequences:

- **Email**: lower-case the domain, trim, do not strip dots (that is Gmail-specific).
- **Phone**: store E.164 and a display value; do not attempt to validate beyond the country's length rules.
- **Names**: one field for display, optional components for sorting; never assume two words.
- **Addresses**: keep the vendor's lines plus a parsed best effort; never reject because parsing failed.
- **Currency**: ISO 4217 codes; reject unknown ones loudly rather than defaulting.
- **Countries**: ISO 3166-1 alpha-2; accept common aliases on input, store the code.
- **Time zones**: IANA names; store the offset used at the time.

Each of these is a two-line function and a test.

## Identifiers and references

- Keep a mapping table between your id and the vendor's id: `(entity, local_id, vendor, remote_id, created_at)`.
- Never use the vendor's id as your primary key; it can change, collide, or be reused in a sandbox.
- Support many remote ids per local entity: one customer may exist in three systems.
- On merge, re-point references rather than deleting.

A surprising number of integrations fail here: the client's data has duplicates, someone merges them in the CRM, and your system holds a dead id.

## Mapping changes over time

Vendors change schemas. Defend with:

- A mapper per vendor API version, selected by config.
- A contract test with recorded fixtures, run in CI, that fails when a field disappears.
- An `unmapped` counter per field, exported as a metric.
- A canary that compares a sample of mapped rows to the raw payload after a vendor announces a change.

When a field silently becomes null, the metric is the only thing that notices before the client does.

## Enrichment and defaults

Defaults are dangerous. If a vendor omits `currency`, do not assume GBP; fail, or mark the record as needing attention. If a vendor omits a status, do not default to "active".

The pattern: required fields fail loudly at the boundary, optional fields map to null, and the UI shows "not provided" rather than a plausible guess. A guess in financial data becomes an error in an invoice.

:::practice "Map one record both ways"
1. Take a real vendor payload and write the canonical type.
2. Write the mapper as a pure function with five tests, including nulls.
3. Write the reverse mapper and check the round trip preserves what matters.
4. Build the loss table for your mapping.
5. Store the raw payload and add an `unmapped` counter.
:::

:::resources
WATCH | Data mapping — canonical models, money, time, and loss (search: api data mapping canonical model integration best practices) | https://www.youtube.com/results?search_query=api+data+mapping+canonical+model+integration+best+practices | list five mapping rules
READ | the chapter's loss table once more after the video | — | add two rows for your system
:::

:::checklist
- A canonical model exists and vendor types stop at the boundary.
- Money is integer minor units with a currency; time is UTC with an offset.
- Ids are opaque, with a mapping table to vendor ids.
- Every lossy mapping is written down, with a mitigation.
- Mappers are pure, tested, and guarded by contract tests on fixtures.
