# Reading a request you did not write

> The devtools Network tab is the single most useful diagnostic tool in this programme. You will use it in every course after this one.

## The four panels, and what each answers

| Panel | The question it answers |
|---|---|
| **Network** | What did this page ask for, and which of those failed? |
| **Console** | What did the JavaScript complain about? |
| **Elements** | What is actually in the page, as opposed to what the source file says? |
| **Application** | What is this site storing on my machine (cookies, local storage)? |

Start with Network whenever a page misbehaves, because a page is a bundle of requests and
most "it doesn't work" is one request among forty returning a `4xx` or `5xx`.

## A worked diagnosis

A customer reports that a dashboard shows "no data" for their region only. You open
Network, filter to `Fetch/XHR`, and see:

:::terminal
Name              Status   Type      Size    Time
metrics?region=  200      json      2.1 kB  180 ms
metrics?region=  200      json      412 B   190 ms
regions           500      json      1.2 kB  2.4 s
:::

Two things stand out, and neither is visible on the screen. The second metrics call
returned a valid `200` with almost no data — an empty result, not an error — and the
`regions` call took 2.4 seconds and then failed. The page is fine; the customer's data
for that region is empty, and the region list is broken.

That is the shape of most debugging: the screen shows a symptom, the network shows a
cause, and they are rarely the same request.

## JSON in ten lines

JSON is how almost every modern system hands data to another. Six rules and you can read
all of it:

- a **value** is a string (`"text"`), a number (`42`, `4.2`), `true`, `false`, `null`,
  an **array** (`[...]`), or an **object** (`{...}`);
- strings use double quotes, never single;
- no trailing commas;
- keys are always quoted strings;
- nesting is unlimited, and that is where bugs hide;
- whitespace is ignored, so formatting is a human courtesy.

```json
{
  "region": "south",
  "updated": "2026-11-22T09:14:00Z",
  "metrics": [
    {"name": "orders", "value": 412, "delta": -0.03},
    {"name": "revenue", "value": null, "delta": null}
  ]
}
```

Two things in that sample are worth a second look. `"value": null` is not zero — it means
the number is missing, and treating missing as zero is the single most common data bug
you will ship in your first year. And `"updated"` carries a `Z`, meaning UTC; drop the
`Z` and you have invented a timezone.

:::box warning "Null is not zero, and zero is not empty"
A report that says revenue is 0 when revenue is unknown is worse than a report that
refuses to print. Customers make decisions on these numbers, and "we didn't have the
data" is a different fact from "there was no revenue".
:::

## Status codes as a diagnostic alphabet

Learn these eight. Each one sends you somewhere different.

| Code | Means | Where you look |
|---|---|---|
| `200` | fine | at the body |
| `301` / `302` | moved — permanently / temporarily | at the `Location` header |
| `400` | you sent something malformed | at your request |
| `401` | you are not authenticated | at your token or login |
| `403` | authenticated, but not allowed | at permissions, not passwords |
| `404` | not there | at the path, and the route |
| `429` | too many requests | at your rate limiting |
| `500` | their code threw | at their logs, not yours |

The pair people confuse is `401` and `403`. `401` is "I don't know who you are". `403` is
"I know exactly who you are, and no". Telling a customer which one they have saves an
hour of them resetting a password that was never the problem.

## The habit

Before you change anything, capture the failing request: method, URL, headers, status,
body. Paste it into your notes with the timestamp. Half the time the bug disappears when
you try to describe it, and the other half you now have evidence to send to whoever owns
the other end of the wire.

:::practice "Find three failures"
On any three sites you use daily, open devtools and find one request per site that is
not `200`. For each, write: what was requested, what came back, and whether the page
did anything sensible about it. Keep the notes; they become part of `P1`'s legend and a
reusable paragraph in every future incident report.
:::
