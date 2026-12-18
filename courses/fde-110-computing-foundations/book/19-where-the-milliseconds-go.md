# Where the milliseconds go

> Users do not experience averages. They experience the slowest request of the session, on the worst network, at the busiest minute. Performance work that ignores this is arithmetic theatre.

## The numbers to memorise

Every engineer carries a table of orders of magnitude. These are approximate and deliberately round; the point is the ratio, not the digit.

| Operation | Time | Intuition |
|---|---|---|
| L1 cache hit | ~1 ns | one cycle |
| L2 cache | ~4 ns | |
| Main memory read | ~100 ns | 100× slower than L1 |
| SSD random read | ~100 µs | 1,000× memory |
| Same-datacentre round trip | ~0.5 ms | 5,000× memory |
| Disk seek (spinning) | ~10 ms | ancient but still in a rack somewhere |
| Cross-continent round trip | ~150 ms | physics, not bandwidth |
| Human perception of "instant" | ~100 ms | the budget that matters |

Two lessons fall out immediately. **Memory is fast, networks are slow, and disks are in between.** A hundred in-memory operations cost less than one database round trip, which is why "just add a cache" is often correct and "just add an index" is often better. And **a round trip is dominated by distance**, not size: sending a megabyte to a server in the same rack takes barely longer than sending a byte, while crossing an ocean costs 150 ms before any work happens.

## The waterfall

A page that loads in 4 seconds is rarely one slow thing. It is twelve fast things in a queue.

```
DNS            40 ms
TCP            60 ms
TLS           120 ms
request        20 ms
server think  300 ms
response       50 ms
--- 590 ms before a pixel
then: 14 assets × 3 round trips each, serialised by dependency
```

Each row is a round trip, and round trips do not overlap unless you make them. The most common performance bug in the world is not a slow query; it is a **request inside a loop**: for each of 50 orders, fetch its customer. Fifty sequential round trips at 30 ms is 1.5 seconds, and the fix is one query with a join, or one batched request. This is the N+1 problem, and you will meet it in every layer from SQL to REST to GraphQL.

The second most common is a **dependency chain in the browser**: fetch the manifest, then the bundle, then the chunk the route needs, then the data, then the images. Each waits for the last. Preloading, bundling and server rendering are all attacks on this chain.

## Percentiles, and why the average lies

Suppose 95 requests take 50 ms and 5 take 2 seconds. The mean is 147 ms. Nobody had a 147 ms experience. The users who did not abandon the site had 50 ms; the ones who left had 2 seconds.

Report **p50, p95 and p99**, and the maximum, with the count. p50 is the typical experience. p95 is what a twentieth of your users feel on every session. p99 is the tail that generates support tickets and, in a service that fans out, becomes the median: if one page needs 20 backend calls and each has a 1% chance of being slow, roughly one in five page loads contains a slow call.

That fan-out arithmetic is the reason tail latency is a systems problem rather than a server problem. Reducing the p99 of one dependency from 2 s to 500 ms can halve your page's p95 without touching your own code.

## Measuring before optimising

Three tools, in increasing order of truth.

**The wall clock.** `time curl -s -o /dev/null -w '%{time_total}\n' URL`, repeated twenty times. It is crude and it is the number the user feels.

**The profiler.** It tells you which function consumed the time, which the wall clock cannot. Python has `cProfile` and `py-spy` (attach to a running process without changing code); Node has `--cpu-prof`; browsers have the Performance panel. A profiler turns "the endpoint is slow" into "72% of the time is in JSON serialisation of a 40 MB payload".

**Traces.** A request ID propagated across services, with a span per hop. This is how you discover that your service took 20 ms and the payment provider took 900 ms. Without traces, every team blames the next one.

The rule that keeps you honest: **measure the change**. Write down the number before, make one change, measure again. Optimisation without a before-and-after number is a rumour, and it often makes the code worse in exchange for a difference inside the noise.

## The usual suspects, in order

Before inventing anything, check the boring list.

1. **N+1 queries.** Enable query logging and count queries per request.
2. **Missing index.** A sequential scan on a table that grew from 1,000 to 1,000,000 rows.
3. **Payload size.** Returning every column and every nested object; a 2 MB JSON response parsed on a mid-range phone.
4. **Serialisation.** `json.dumps` of a huge structure, or ORM object hydration for fields nobody reads.
5. **Synchronous I/O in a request path.** A request handler that calls a slow third party and blocks a worker.
6. **Cold starts.** A serverless function that imports 200 MB of dependencies on every cold invocation.
7. **Chatty protocols.** One HTTP request per item instead of a batch endpoint.
8. **Unbounded concurrency.** A thousand parallel requests that saturate the database and make everything slower.

Notice that seven of the eight are design decisions, not micro-optimisations. Micro-optimisation — shaving a string concatenation — matters in a tight loop over millions of items and almost nowhere else. Choosing the right query matters everywhere.

## Budgets, not targets

"We should be fast" is not a requirement. A budget is: **search results must render in 300 ms at p95 on a mid-range Android over 4G.** That sentence decides architecture, because it rules out four round trips and a 500 KB bundle.

Budgets force the useful conversation early, when it is cheap. A useful starter set for an internal tool: page interactive under 2 s at p95; API p95 under 300 ms; any single query under 100 ms; error rate under 0.1%. For a customer-facing product, tighten the first two by half.

Then instrument the budget. If you cannot see p95 per endpoint, you do not have a budget, you have a wish.

## A worked example: the page that took four seconds

A customer reports that the order history page is slow. The dashboard says the server's average response time is 80 ms, and the developer concludes the server is fine. Here is the honest arithmetic.

The page makes these requests, in this order, because each depends on the last:

| Step | Where | Time |
|---|---|---|
| TLS handshake to the API | network | 90 ms |
| `GET /me` (session, permissions) | server | 40 ms |
| `GET /orders?page=1` | server | 120 ms |
| for each of 20 orders: `GET /orders/{id}/items` | server | 20 × 35 ms |
| render, then fetch 20 product images | browser | 400 ms |
| total | | 1,350 ms |

That is 1.35 seconds on a fast connection, and the server's average is still 80 ms — because the server measures each request, not the page. The client pays the sum plus the round trips between them.

Now make it a phone on 4G with 150 ms of latency per round trip. The 20 item requests are no longer 700 ms of server time; they are 20 × (35 + 150) ms, which is 3.7 seconds, and the page crosses four seconds. Nothing on the server got slower.

The fixes, in order of value:

1. **Batch the children.** `GET /orders?include=items` returns the items with the orders. One round trip instead of twenty-one. This is the single change that matters, and it is an API design decision, not an optimisation.
2. **Parallelise what is independent.** The images can load concurrently; the item requests could not, because they were discovered one at a time.
3. **Paginate by default.** Ten orders, not all of them, with a cursor. The page becomes bounded regardless of how long the customer has been shopping.
4. **Cache what does not change.** Product images, category names, the customer's own name.
5. **Render something useful before the slow part.** The order numbers and dates can appear while the item details load, which changes the perceived wait even when the total is unchanged.

Notice that four of the five are architecture, and none is a micro-optimisation. Notice also that the measurement that started the investigation — the server's average — was the one number that could not show the problem. The page-level measurement, or a trace with a span per step, would have pointed at the loop in a minute.

This is why the discipline is: measure what the user experiences, then decompose it by round trip. An average per request is an average of the wrong thing.

## What an 8 GB laptop teaches

Your development machine is a slow device by production standards, and that is an advantage. If the app is pleasant on 8 GB with a mid-range CPU, it will be pleasant on a customer's laptop. If it needs 32 GB and a discrete GPU to run the test suite, you have built something that only you can maintain.

Practical habits: profile on the slowest machine you have; throttle the browser to "Fast 4G" when testing; run the query plan on a table with a realistic number of rows rather than eleven seed records. A page that is fast with eleven rows and unusable with a million is not fast. It is untested.

:::practice "Measure one thing, then halve it"
1. Write a small program that fetches 100 items from an API one at a time, and time it.
2. Change it to fetch in one batch, or with a bounded pool of 10. Time it again. Record both numbers.
3. Profile it with `cProfile`; find the top function by cumulative time. Explain in one sentence why it dominates.
4. Add an artificial 50 ms delay inside a loop of 20, predict the total, then measure. Explain the gap.
5. Take a web page you use daily. In the browser's network panel, count the requests and note the slowest. Decide which of the eight suspects is responsible.
6. Write a latency budget for a feature you have built: p50, p95, and the device and network you assume.
:::

:::resources
WATCH | Where the milliseconds go — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+where+milliseconds+go | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can recite the latency ladder from L1 to cross-continent.
- I report p50/p95/p99, never a bare average.
- Every optimisation I claim comes with a before and after measurement.
:::
