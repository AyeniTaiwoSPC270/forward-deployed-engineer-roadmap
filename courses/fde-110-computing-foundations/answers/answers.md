# FDE-110 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Marks are for the reasoning as well as the number. Where a question has more than one defensible
> answer, the note says so and gives the range. Do not award a mark for a number with no working
> where the question asked for working.

## Section A — Short answers (20 marks)

**A1 (2).** The kernel mediates access to hardware and enforces isolation: it schedules processes,
maps virtual memory, services interrupts, and owns the device drivers. A user-space program cannot
touch a device register or another process's memory without a system call. *1 mark for hardware or
memory, 1 for naming the system-call / privilege boundary.*

**A2 (2).** Allocated memory is what the process asked for (virtual, possibly untouched pages);
resident set size is the pages currently in physical RAM. A process can allocate 2 GB and have an
RSS of 40 MB if it has not touched the pages, and pages can be swapped out or shared with other
processes. *1 mark for virtual vs physical, 1 for untouched/shared pages.*

**A3 (2).** Block devices are read and written in fixed-size blocks and are seekable — a disk or
SSD (`/dev/sda`). Character devices are byte streams with no block structure — a terminal
(`/dev/tty`) or `/dev/urandom`. *1 each.*

**A4 (2).** `SIGTERM` is a request the process can catch, so a database can flush and close
cleanly; `SIGKILL` cannot be caught and the process dies immediately, so a database may need
crash recovery on restart and unflushed transactions are lost. *1 for catchable, 1 for the
consequence.*

**A5 (2).** A socket is one endpoint of a two-way connection, identified by protocol, local
address and port, and remote address and port — the OS object a program reads and writes to talk
over a network. *1 for endpoint, 1 for the four-tuple or the read/write idea.*

**A6 (2).** A listening socket binds a local address and port; the kernel allows exactly one
listener per address/port pair, so the second bind fails with `EADDRINUSE`. They can coexist only
if bound to different specific addresses (e.g. `127.0.0.1:5432` and `10.0.0.5:5432`).

**A7 (2).** A `CNAME` points a name at another *name*, so the target's address records are used and
can change without editing the alias. An `A` record must give an address. A CNAME cannot coexist
with other records at the same name, and cannot be at the zone apex. *1 for alias-of-name, 1 for
the restriction.*

**A8 (2).** 301 is permanent, so browsers and caches may remember and reuse it, and search engines
transfer ranking; 302 is temporary and should not be cached. Getting it wrong makes a temporary
redirect sticky in a user's browser.

**A9 (2).** The body length is not known when the headers are written; the body is a sequence of
chunks terminated by a zero-length chunk, so length is determined by framing rather than a number.
*1 for unknown length, 1 for chunk framing.*

**A10 (2).** Stage 1 is "is it up and reachable" — rules out a dead process or a network path.
Stage 2 is "is it healthy" — rules out the application returning errors when the process is alive.
*(Accept the wording of the ladder in chapter 14: reachability, then health, then logs.)*

## Section B — Arithmetic and configuration (25 marks)

**B1 (5).** `/22` mask is `255.255.252.0`. Network `172.16.44.0`, broadcast `172.16.47.255`,
total 1024 addresses, usable 1022, first `172.16.44.1`, last `172.16.47.254`.
*1 mark for mask, 1 for network, 1 for broadcast, 1 for the two counts, 1 for first/last. A
network of `172.16.44.0` from a third octet of 44 is correct even though it looks "unaligned".*

**B2 (4).** `/24` — 254 usable addresses, the smallest prefix that meets 250 hosts. Networks:
`10.0.0.0/24`, `10.0.1.0/24`, `10.0.2.0/24`, `10.0.3.0/24`. A `/25` gives 126 hosts, too few;
a `/23` wastes 250 addresses. *1 for the prefix, 2 for four correct networks, 1 for the sentence.*

**B3 (4).** `192.168.7.130` = `(192<<24)|(168<<16)|(7<<8)|130` = `3232237442`. Mask `/26` =
`11111111.11111111.11111111.11000000` = `255.255.255.192` = `0xFFFFFFC0`. `130 & 192`:
`10000010 & 11000000 = 10000000` = 128. Network `192.168.7.128`. *1 for the integer, 1 for mask
binary or hex, 1 for the AND, 1 for the dotted-quad result.*

**B4 (3).** Four defects:
- line 3 — `cname_at_apex` (`@`/`shop.example.` is the apex);
- line 4 — `cname_loop`: `www` resolves to `www.shop.example.` and the CNAME target `www` is the
  same name, a self-reference;
- line 5 — `cname_conflict`: `www` has both a CNAME and an A record;
- line 6 — `missing_target`: `mail.shop.example.` has no A, AAAA or CNAME in the zone.
*Any three for 3 marks; all four with "cname_at_apex + conflict at apex" accepted for 3.*

**B5 (3).** Defects: (i) both framing headers present, which is a request-smuggling surface;
(ii) the declared length (120) disagrees with the decoded body (118), so different parsers
disagree about where the body ends. A cache is more likely to get the framing choice wrong — some
honour `Content-Length` and some `Transfer-Encoding` — which is exactly why the pair is dangerous.
*1 each defect, 1 for naming the cache/framing risk.*

**B6 (3).** CPU concurrency `40 × 0.025 = 1.0`. Database concurrency `40 × 0.010 = 0.4`. Cores at
65%: `1.0 / 0.65 = 1.54`, so 2 cores (you cannot buy 1.54). *1 per computation, 1 for rounding up
with the reason.*

**B7 (3).** Batched: `500000 × 0.4 ms = 200000 ms = 200 s` (3 min 20 s). Per-row commit:
`500000 × 4 ms = 2 000 000 ms = 2000 s` (33 min). Report the batched number as the target and the
per-row number as what the current implementation does; reporting only the slower one without
saying why is not an answer. *1 each number, 1 for the reporting judgement.*

## Section C — Diagnosis (25 marks)

**C1 (5).** Two explanations: (i) deleted files still held open by a process — `lsof +L1` (or
`lsof | grep deleted`) shows them and their size; (ii) a filesystem mounted over the directory
hiding its contents, or `/` being a small partition while the data lives elsewhere — `findmnt`
(or `mount`) and `du -x` distinguish it. `df -i` also rules out inode exhaustion, which `df -h`
does not show. *2 marks per explanation with its command, 1 for inode exhaustion or the general
point that df and du answer different questions.*

**C2 (5).** 8 ms rules out a network timeout or a slow dependency: something failed locally and
fast. Next, because the database is unreachable from this host: read the application log for the
last error before 09:04 (`tail -n 200` on the app log or `journalctl -u app --since 09:00`), and
check whether the process can write at all — the disk is full, so any write, including a log
write, fails. *2 for what 8 ms rules out, 2 for logs, 1 for connecting it to the full disk.*

**C3 (5).** Model:
> Expected: the dashboard to load as it did yesterday. Happened: API returns 500 since 09:04;
> I can reach the server and the process is listening. Tried: `/health`, `ss -ltnp`, `df -h`;
> the root filesystem is 100% full. Hypothesis: the 02:00 import filled the disk and the app
> cannot write. While I clear space safely, please tell me whether last night's import completed
> and whether anyone changed retention or logging this week.

*2 for the four parts, 1 for a specific ask, 1 for being honest about uncertainty, 1 for naming
what the customer should do rather than "stand by".*

**C4 (5).** Most likely: the import wrote a large file or its logs and never rotated / cleaned up,
filling `/`. Evidence: the largest recent files (`find / -xdev -type f -mmin -600 -size +100M`),
the app and import logs around 02:00, and `lsof +L1` for deleted-but-open files. Safe immediate
action: stop or pause the import and truncate or rotate the log that is growing (or move the
offending file off the volume), never `rm -rf` a directory you have not inspected, and capture
`df`, `du` and the file list into the incident notes first. *2 for cause, 2 for evidence, 1 for
preserving evidence / non-destructive action.*

**C5 (5).** Three checks, any three: (i) does the disk check exist at all, and at what threshold —
warning at 80%, critical at 90%, on `/` and every mount, not just `/`; (ii) does it alert a human
— routed to the on-call with a runbook, not to a dashboard nobody watches; (iii) does it check the
thing users experience — a synthetic request to the real endpoint with an error-rate alert, not
just process-up. Also accept: alert noise/dedup, missing mount, no trend forecast, monitoring
inside the same failure domain. *2 marks for the first, 2 for the second, 1 for the third.*

## Section D — Reading a system (20 marks)

**D1 (6).** Failure domains: (1) the CDN, (2) the load balancer, (3) the two app servers together
or separately (they share a host image and a deploy), (4) the database, (5) the warehouse/sync.
The single question about the dashed arrow: "what happens to the dashboard if the sync fails
silently for a day, and who is told?" — or, equally good, "is the sync push or pull, and what is
its completion signal?" *1 mark per domain up to 4, 2 for a question that targets staleness or
silent failure rather than "what is this?".*

**D2 (6).** The check verifies liveness, not correctness: a process can answer 200 on a static
route while its dependency (the database) is unreachable, so the load balancer keeps sending
traffic to an instance that returns 500. Better check: exercise a path that touches the
dependency and assert on the dependency's result, e.g. a read query with a timeout, and fail the
check when it errors. *3 for the explanation, 3 for a check that touches the dependency and has a
timeout.*

**D3 (4).** Protects against the loss of one availability zone — the app tier survives an AZ
outage and the database is in a different zone. Does not protect against a regional outage, a
control-plane failure, a bad deploy to both app servers, or the network path between the zones
(which becomes a dependency, and adds latency). *2 each side.*

**D4 (4).** Concurrency `6 × 0.4 = 2.4`; provision 4 workers (headroom ~60%); memory
`4 × 150 MB = 600 MB`, so 2 GB with the OS and headroom is plenty. Tell them: the machine does not
need 8 GB, the page is slow because it makes twelve queries per load — cache them. *1 for
concurrency, 1 for 4 workers, 1 for 600 MB, 1 for the message.*

## Section E — Judgement (10 marks)

**E1 (10).** A strong answer ranks by what the demo is actually testing, and names the trade-off.

A defensible order:

1. **The dead link first** — it is a guaranteed visible failure in the exact flow the demo will
   follow, and it takes two minutes: either build a stub page or point the link somewhere real.
   Cheap, certain, on the demo path.
2. **The 404 returning 200 second** — it is a correctness defect that a technical buyer may test,
   and the fix is a server configuration line. It is evidence you know what a status code is.
3. **The 2.8 s homepage last** — real, but performance is a conversation, not a two-hour fix; a
   half-optimised page risks breaking the thing that works. Say the number out loud in the demo
   and name the cause and the fix; that is stronger than a rushed cache.

Marks: 3 for an order with reasons tied to the demo, 2 for naming what is cheap/risky, 3 for
naming the trade-off (a rushed performance fix can break the demo), 2 for saying the honest
sentence about the number. A different order is acceptable if it argues from the demo's purpose
and acknowledges the cost of each choice.
