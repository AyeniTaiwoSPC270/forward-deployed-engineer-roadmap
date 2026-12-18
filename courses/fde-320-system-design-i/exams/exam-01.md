# FDE-320 — System Design I

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. Show arithmetic with units. A number without units earns no mark.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the five decisions that structure most designs, and give one consequence of each.

**A2.** Why is `200 OK` with `{"success": false}` a contract defect? What should replace it, and what must every error carry?

**A3.** Explain Little's law and why a service at 90% utilisation is not "10% away from full".

**A4.** Give three symptoms of replication lag and one fix for each.

**A5.** Distinguish a liveness check from a readiness check. What breaks when they are the same endpoint?

**A6.** Why is sharding usually the last scaling move? Name the three costs it adds.

---

## Section B — Trace and compute (25 marks)

**B1.** (5 marks) 80,000 daily users, 6 actions each, peak factor 5. Compute peak QPS. At 120 ms average latency, compute concurrency. If one instance handles 40 rps at 60% target utilisation, how many instances?

**B2.** (5 marks) 20,000 rows per day, 1.5 KB per row, 365-day retention, index overhead 40%, replication factor 3. Compute storage per year in GB (1 GB = 10⁹ bytes, one decimal).

**B3.** (5 marks) An SLO of 99.95% over 30 days. Compute the error budget in minutes. Then compute the burn rate for a 0.5% error rate over one hour, and state the short-window alert level (page ≥ 14.4, ticket ≥ 6).

**B4.** (5 marks) Assign a consistency tier to each and state the stale window you would accept: account balance, order status for the buyer, product search, "12 people viewing" counter, user profile after edit.

**B5.** (5 marks) 45 items, page size 20. Give the contents of each page and the `next_cursor` value on each. A new item is inserted at the front between page 1 and page 2 — what does cursor pagination show that offset pagination does not?

---

## Section C — Diagnosis (25 marks)

State cause, user impact, and fix. 5 marks each.

**C1.** A list endpoint returns 50 orders and the app makes 51 queries. p95 is 1.8 s and the database CPU is 30%.

**C2.** During a dependency outage, every client retries every 100 ms. The dependency recovers but immediately falls over again, repeatedly.

**C3.** A user scrolling a feed sees item 20 twice and never sees item 41. The endpoint uses `OFFSET`/`LIMIT` while new posts arrive.

**C4.** The API has 40 app instances, each with a 10-connection pool. The database allows 100 connections. Under load, requests queue for a connection and time out.

**C5.** A user saves their profile, reloads, and sees the old values for about two seconds. Reads go to a random replica.

---

## Section D — Design (25 marks)

A client needs a document review workflow. Reviewers open a document, leave comments, and approve or reject. Documents are uploaded by clients (up to 50 MB), reviewed by 200 internal staff during business hours, and retained for seven years. Approvals are legally significant and must be auditable. The client's team of three will operate it.

**D1.** (8 marks) Requirements and estimates: functional scope, peak QPS, storage at year one and year seven, and the working set. State your assumptions.

**D2.** (7 marks) API and data model: the endpoints, the tables, the keys and indexes, and where document bytes live. Include the approval endpoint and its idempotency.

**D3.** (6 marks) Consistency and failure: the tier for each data type, what the approver sees if the audit write fails, and the behaviour when object storage is slow or unavailable.

**D4.** (4 marks) Operations: the three alerts that matter, the runbook for the top failure, and what you would deliberately not build in version one.

---

*End of paper. Total 100 marks. Pass 70.*
