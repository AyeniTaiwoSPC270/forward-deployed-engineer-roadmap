# FDE-110 Examination

**Computing Foundations · Term 1 · 2 hours · 100 marks · pass 70**

> Closed book. No notes, no browser, no `ipaddress` module, no calculator beyond arithmetic you
> can show. Answer every question; a blank is zero and a wrong attempt can still earn method marks.

**Name:** ______________________  **Date:** ____________  **Score:** ______ / 100

## Instructions

1. Answer in the spaces provided. Where a question says "show the arithmetic", marks are for the
   working, not only the number.
2. Units matter. `64` addresses and `62` usable hosts are different answers.
3. Section C refers to the incident in the box below. Read it once, then read it again.
4. Time guide: A 25 min, B 35 min, C 30 min, D 20 min, E 10 min. If you overrun Section B you
   will lose Section E marks, which are the cheapest marks on the paper.

:::box amber "Section C incident"
At 09:12 a customer reports that their dashboard "is down". You have SSH access to one application
server, no access to the database host, and the customer's monitoring shows the API returning 502
since 09:04. `curl -i http://localhost:8000/health` returns `HTTP/1.1 500 Internal Server Error`
in 8 ms. `ss -ltnp` shows the process listening on 8000. `df -h` shows `/` at 100%. The last deploy
was three days ago, and the nightly import job runs at 02:00.
:::

## Section A — Short answers (20 marks, 2 each)

Answer in one or two sentences. No marks for restating the question.

**A1.** What does the kernel do that a user-space program cannot?

**A2.** Why does a process's resident set size differ from the memory it has allocated?

**A3.** State the difference between a block device and a character device, with one example of each.

**A4.** What is the practical difference between `SIGTERM` and `SIGKILL`, and why does it matter
for a database?

**A5.** In one sentence: what is a socket?

**A6.** Why can two services on the same machine not both listen on `0.0.0.0:5432`?

**A7.** What does a `CNAME` record do that an `A` record cannot?

**A8.** What is the difference between a 301 and a 302, from a browser's point of view?

**A9.** Why is `Content-Length` absent on a chunked response?

**A10.** Name the first two stages of the diagnostic ladder and say what each one rules out.

## Section B — Arithmetic and configuration (25 marks)

Show your working. An answer with no working earns at most half.

**B1. (5 marks)** For `172.16.44.201/22`, give: network address, broadcast address, netmask,
total addresses, usable hosts, first host, last host.

**B2. (4 marks)** A VPC has `10.0.0.0/16`. It needs four subnets of equal size, each supporting at
least 250 hosts. Give the prefix length you would use and the four network addresses. Explain in
one line why a `/24` is the smallest sensible choice here.

**B3. (4 marks)** Convert `192.168.7.130` and `/26` to integers, then compute the network address
using only bitwise operations. Show the mask in binary.

**B4. (3 marks)** The zone below is served by a customer. State every defect and the line number.

```
1  $ORIGIN shop.example.
2  @      3600 IN A     203.0.113.10
3  www    300  IN CNAME shop.example.
4  api    300  IN CNAME www
5  www    300  IN A     203.0.113.11
6  @      300  IN MX    10 mail
```

**B5. (3 marks)** A response contains both `Content-Length: 120` and
`Transfer-Encoding: chunked`. Its chunked body decodes to 118 bytes. Name the two defects, and say
which one a cache is more likely to get wrong.

**B6. (3 marks)** A service handles 40 requests/second at peak, each taking 25 ms of CPU and
10 ms of database time. Compute the CPU concurrency and the database concurrency. How many cores
do you need at 65% utilisation?

**B7. (3 marks)** A nightly job inserts 500,000 rows. Measured at 0.4 ms per insert in one
transaction, how long does the write take? If the implementation commits per row at 4 ms each,
how long then? State which number you would report to the customer and why.

## Section C — Diagnosis (25 marks)

Use the incident box. For each question, name the stage of the ladder you are on and the command
you would run.

**C1. (5 marks)** `df -h` says `/` is full, but `du -sh /*` accounts for only 4 GB of a 20 GB
disk. Give two explanations and the command that distinguishes them.

**C2. (5 marks)** The API returns 500 in 8 ms. Explain what that latency rules out, and what you
would check next given that the database is not reachable from this host.

**C3. (5 marks)** Write the four-part question you would send the customer now — expected,
happened, tried, hypothesis — in at most five sentences, and say what you want them to do while
you work.

**C4. (5 marks)** The nightly import ran at 02:00 and the deploy was three days ago. Give the
most likely cause of the disk filling, the evidence that would confirm it, and the safe immediate
action that does not destroy evidence.

**C5. (5 marks)** You fix the disk and the API recovers, but the customer asks "why did monitoring
not catch this?" List three things you would check in their monitoring configuration, and for each
say what a good configuration looks like.

## Section D — Reading a system (20 marks)

**D1. (6 marks)** A customer's diagram shows: browser → CDN → load balancer → two app servers →
one database, plus a dashed arrow labelled "nightly sync" from the database to a reporting
warehouse. Identify the failure domains, and name the single question you would ask about the
dashed arrow.

**D2. (6 marks)** For the diagram in D1, the load balancer health check hits `/health`, which
returns 200 as long as the process is running. Explain why this check can pass while users see
errors, and propose a better check in one sentence.

**D3. (4 marks)** The app servers are in one availability zone and the database in another. What
does that arrangement protect against, and what does it not?

**D4. (4 marks)** The customer says the dashboard "needs 8 GB". You measure 6 requests/second,
400 ms per request, 150 MB per worker. Compute the concurrency, the worker count you would
provision, and the memory that implies (ignore the database). State what you would tell them.

## Section E — Judgement (10 marks)

**E1. (10 marks)** You have two hours before a customer demo. The site works, but the 404 page
returns 200, the homepage takes 2.8 s on a phone, and one link points at a page you have not
built. Rank the three by what you would fix first, and justify the ranking in terms of what the
demo is for and what the customer will remember. There is no single right order; marks are for
the reasoning and for naming the trade-off you accepted.

---

**End of paper.** Total 100 marks. Pass 70. Oral defence on this course's material follows within
seven days; the examiner may ask you to reproduce any calculation from Section B on a whiteboard.
