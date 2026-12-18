# Back-of-envelope arithmetic

> Most architecture arguments are settled by three multiplications and one division. The skill is doing them out loud, on a whiteboard, with numbers that are close enough.

## The numbers to memorise

- **One day** has 86,400 seconds; peak hour is about 3,600; use 100,000 s/day for safety.
- **A disk read** from an SSD is about 100 µs; a network round trip in a data centre is about 0.5 ms; across a continent 40–80 ms.
- **Memory** access is about 100 ns. A memory lookup is roughly 1,000 times faster than a disk read.
- **One node** of a modest database handles a few thousand simple queries per second; a large one, tens of thousands.
- **One modern server** handles tens of thousands of small requests per second if the work is trivial.
- **Storage**: 1 million records at 1 KB is 1 GB. That is small. 1 billion is 1 TB, which is still one machine.

The exact numbers do not matter. The orders of magnitude do, because they tell you whether a problem needs one machine or a hundred.

## The four calculations

**QPS.** Daily active users × actions per session ÷ 100,000, times a peak factor of 2–5.

```text
200,000 users × 20 actions = 4,000,000 actions/day
4,000,000 ÷ 100,000 = 40 average QPS
× 4 peak factor = 160 QPS peak
```

**Storage.** Records per day × bytes per record × retention days.

```text
160 writes/s × 1 KB × 86,400 s × 365 days ≈ 5 TB/year
```

**Working set.** The slice of data that must be fast, usually recent or active records:

```text
30 days × 14 GB/day ≈ 420 GB → fits on one large machine with RAM cache
```

**Bandwidth.** QPS × bytes per response.

```text
160 × 20 KB ≈ 3.2 MB/s ≈ 26 Mbit/s
```

A single gigabit link handles that. The arithmetic changed the conversation from "we need a CDN" to "we need one link and maybe a cache".

## Sanity checks

- If the answer is a million QPS for a client with 5,000 users, the units are wrong.
- If storage is petabytes for text records, the bytes per record are wrong.
- If the latency budget says 5 ms for a cross-continent call, the geography is wrong.

Do the calculation twice, by different routes, when the result decides a purchase.

## The 10× rule

Design for the next order of magnitude, not the next three:

- If you are at 40 QPS, design for 400.
- If you have 50 GB, plan for 500 GB.
- If you have one tenant, plan for the isolation that 20 would need.

Designing for 100× produces complexity you cannot operate. Designing for 1× produces a rewrite. One order of magnitude is usually the right horizon, and it is what a review should ask for.

## Where the arithmetic changes a design

Three examples from real reviews:

**A nightly report.** 400,000 rows × 2 KB = 800 MB, generated daily. Loading it into memory per request is fine once, fatal at 20 concurrent requests. Fix: generate once, store, serve. The arithmetic showed it in one line.

**An audit log.** 500 writes/s × 4 KB × 7 years = 44 TB. Fix: partition by month, archive to object storage, keep 90 days hot. Retention was the design decision, not the database.

**A photo feature.** 10,000 photos/day × 3 MB = 30 GB/day, plus thumbnails. Fix: object storage, 30-day retention of originals, CDN for variants. The database stores ids, not bytes.

## The estimate that stops a bad idea

- "We will just query across all tenants for the dashboard." At 500 tenants and 1 million rows each, that is a full scan of 500 million rows per refresh. No.
- "We will keep every event forever for replay." At 5,000 events/s, that is 430 million events per day, before indexes. No, not in that store.
- "We will call the vendor synchronously for each page load." At 40 rps, with a 300 ms vendor latency, you need 12 concurrent calls minimum, and your p95 inherits theirs.

Each is a one-line calculation that saves a month.

## Units and precision

- Write units in every number: `rps`, `MB`, `ms`, `GB/day`.
- Convert to a common unit before comparing.
- Round aggressively in the estimate, precisely in the contract.
- State the assumption: "assuming 20 actions per session, which we will check in analytics".

An estimate with a stated assumption can be corrected. One without is a guess wearing a suit.

## When you have real data

Replace life estimates with production numbers as soon as they exist:

- Actual QPS and peak factor from logs.
- Actual payload sizes, p50 and p95.
- Actual growth per month.
- Actual cache hit rate.

Then update the estimate and check the design assumption still holds. A design that was right at the estimate is often wrong at the real number.

## The whiteboard habit

In a review, write the calculation where everyone can see it:

```text
users 200k, 20 actions → 40 qps avg
peak ×4 → 160 qps
reads ×20 → 3,200 read qps
one replica ≈ 2,000 qps → need 2–3 replicas
```

Three lines and the group agrees on the shape. That is the whole technique.

:::practice "Three envelopes"
1. Estimate QPS, storage, and working set for your main flow.
2. Estimate bandwidth and decide whether a CDN changes anything.
3. Estimate the audit log at 5× the current volume.
4. Find one assumption you can check in real data this week.
5. Write the three-line whiteboard version for a review.
:::

:::resources
WATCH | Back-of-envelope estimation — QPS, storage, and bandwidth (search: system design back of envelope estimation qps storage) | https://www.youtube.com/results?search_query=system+design+back+of+envelope+estimation+qps+storage | memorise three constants
READ | the chapter's four calculations after the video | — | redo your estimate
:::

:::checklist
- QPS, storage, working set, and bandwidth are estimated for the main flow.
- Every number has a unit and a stated assumption.
- The design targets 10× current, not 100×.
- One estimate is already checked against production data.
- The three-line calculation is written where a review can see it.
