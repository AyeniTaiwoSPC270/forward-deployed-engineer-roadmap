# Computing Foundations
!!! title

---

# Five weeks, one machine
!!! section
> note: Set the frame. This is not a computer-science survey. It is the minimum model of a machine that makes every later course debuggable: hardware, kernel, processes, disk, network, DNS, HTTP.

---

# What is actually in the box
- CPU: cores are workers; clock speed is how fast one worker thinks
- RAM: everything running is here, or pretending to be
- Disk: the only thing that survives a power cut
- Network: the slow part, always
> note: Ask what their laptop has. Most cannot say the RAM or the core count, which is the first thing to fix.

---

# The number that explains performance
- CPU nanoseconds, memory ~100 ns, SSD ~100 µs, network ~1–100 ms
- Each step is roughly a thousand times slower than the one above
- So an algorithm that "is fast" but touches the network 50 times is slow
- Count the hops before you optimise the code
> note: This table is the most useful thing in the course. Write it on the board and leave it there.

---

# The kernel is the referee
- User space asks; the kernel does
- System calls are the only door: open, read, write, socket
- Scheduling, memory mapping, interrupts, drivers
- A crash in the kernel is not a program bug; it is a machine bug
> note: The point is the boundary, not the syscall list. Every "permission denied" lives on this line.

---

# Processes and signals
- A program is a file; a process is that file with state and a PID
- `ps`, `top`, `kill` — and `ss -ltnp` to see what is listening
- TERM asks, KILL cannot be refused, HUP is a hang-up
- Zombies: exited, not reaped — a bug in the parent
> note: Demo TERM vs KILL on a sleep loop. Explain why a database must get TERM.

---

# Memory: virtual is a promise
- Every process thinks it has the whole address space
- Pages are mapped to physical RAM on demand
- RSS is what is really there; VSZ is what was promised
- The OOM killer arrives when the promise is called in
> note: Connect to chapter 3: "my process uses 800 MB" and "the machine has 4 GB" are different claims.

---

# Disks, files and inodes
- A file is an inode plus a name in a directory
- Blocks hold data; inodes hold metadata
- Deleting a name does not free the blocks while a process holds the file open
- `df` and `du` answer different questions — that is why they disagree
> note: This explains the lab 3 / exam C1 answer before they see it. Say "df vs du" out loud.

---

# The network in four layers
- Link: MAC, ARP, one segment
- IP: addresses, routing, best effort
- TCP: ports, order, retransmission; UDP: neither
- Application: DNS, HTTP, TLS
> note: Keep it to what they will debug: address, port, route, resolve.

---

# Addresses are arithmetic
- An IPv4 address is a 32-bit integer
- A prefix is a mask: 1s are network, 0s are host
- `/24` = 254 usable; `/31` = 2, point to point; `/32` = 1
- Network is `addr & mask`; broadcast is `addr | ~mask`
> note: Do one /22 on the board by hand. This is exam B1 and lab 2, and it is the most common interview question in the course.

---

# Ports, sockets, listeners
- The four-tuple: protocol, local addr:port, remote addr:port
- One listener per address and port: that is `EADDRINUSE`
- `127.0.0.1` is this machine; `0.0.0.0` is every interface
- A firewall drops packets silently; a closed port refuses
> note: The 0.0.0.0 vs 127.0.0.1 distinction explains half of "the service is up but I cannot reach it".

---

# DNS is a distributed database
- Resolver → root → TLD → authoritative, with caching at each step
- A, AAAA, CNAME, MX, TXT, NS; TTL decides how long a mistake lasts
- CNAME must be alone at its name, and never at the apex
- Propagation is caching, not magic: check the TTL before you promise a time
> note: The "it will propagate in 24–48 hours" line is a caching excuse. Show `dig +trace` if available.

---

# HTTP is text, then bytes
- Request line, headers, blank line, body
- Status codes are categories: 2xx worked, 3xx elsewhere, 4xx you, 5xx them
- Content-Length or chunked; both at once is a smuggling risk
- Headers are the contract with caches and proxies
> note: Open a raw response with `curl -i`. Bytes are less scary than the framework.

---

# Serving a page
- Static: a file, a MIME type, a cache header
- Dynamic: a process, a port, a reverse proxy
- TLS terminates somewhere — know where
- Measure: status, time to first byte, bytes
> note: Lab 5 is this slide. "It deployed" is not evidence; three numbers are.

---

# The diagnostic ladder
- Reachable? `ping`, `ss`, `curl -v`
- Healthy? status code, health endpoint, logs
- Correct? the data is right, not just present
- Fast enough? timing per hop
> note: Never skip a rung. Most outages are diagnosed at rung one while the engineer reads rung four.

---

# When the disk is full
- The app fails on the first write, which may be a log line
- `df -h`, then `df -i`, then `lsof +L1`
- Truncate or rotate; do not delete what you have not inspected
- Find the grower: `du -x --max-depth=1`, then again
> note: Walk exam C4 out loud. This exact scenario is the exam's Section C.

---

# Reading someone else's diagram
- Name every box; label every arrow with a protocol
- Find the failure domains, trust boundaries, data boundaries
- Count round trips on the busiest path
- Ask: what breaks first when traffic doubles?
> note: The five questions from chapter 15 are the deliverable of week one on any engagement.

---

# Capacity is arithmetic
- Little's law: concurrency = arrival rate × service time
- Utilisation above ~70% bends the response curve
- The memory budget is a table, written before coding
- Egress is the line item that surprises
> note: One worked example, slowly. Then ask them to size their own project in the practice box.

---

# The five labs
- Measure a machine from text files
- IPv4 arithmetic without a library
- Lint a DNS zone: loops, conflicts, dangling targets
- Parse a raw HTTP response, chunked and binary-safe
- Ship three pages, then measure nine loads
> note: Emphasise that labs 2–4 are one skill in three costumes: parse, compute, report deterministically.

---

# What is graded, and what comes next
- 40% labs, 25% exam (70 to pass), 15% oral defence, 10% review, 10% public artefact
- The oral defence asks you to reproduce a calculation on a whiteboard
- FDE-115 takes this model into the shell; FDE-120 into Python
- Post the machine you measured, not the certificate
> note: Close on the habit: a measured number and a sentence beats a badge, every time.
