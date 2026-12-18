# FDE-101 · Answer Key

> Self-mark honestly. Award 1 point only if you would defend the answer to a sceptical interviewer; half marks are for genuine partial answers. Log the score in `LEARNER-DASHBOARD.md`.

---

## `Q1` — What a computer is (10 × 1)

1. Fetches instructions, decodes them, executes them, repeats — millions of times per second.
2. bit < byte (8 bits) < kilobyte < megabyte < gigabyte.
3. RAM is fast, volatile working memory; a disk is slow, persistent storage.
4. A named, ordered sequence of bytes on a storage device, addressed via the filesystem.
5. A running instance of a program, with its own memory and an ID, scheduled by the OS.
6. 11.
7. Two reliable physical states (on/off) are cheap and error-resistant; more states need more precision.
8. It is lost — RAM needs power to hold its state; only what was written to disk persists.
9. Any two of: memory management, scheduling, file access, device drivers, isolation/permissions.
10. A program is a file on disk; a process is that program loaded into memory and running.

## `Q2` — How software is built (10 × 1)

1. A client requests; a server listens and responds. (Any equivalent phrasing.)
2. Translates a hostname into an IP address (an A/AAAA record).
3. Encryption in transit plus authentication of the server via a certificate.
4. 200 = OK; 301 = permanently moved; 404 = not found; 500 = server-side error.
5. A contract for one program to ask another for data or actions, usually over HTTP.
6. Responsive design: different CSS and layout at different viewport widths; sometimes different assets.
7. Structured, queryable, concurrent-safe persistent storage with integrity constraints.
8. (a) the process crashed / is not running; (b) it is running but unreachable (firewall, DNS, port, proxy). Two distinct causes required.
9. Front end runs in the user's browser; back end runs on a server and holds data and rules.
10. DNS → TCP → TLS → HTTP (accept equivalent naming if the responsibility is right).

---

## `E1` — Exam (15)

### Part A — Trace (6)
Award 1 per correct layer with its protocol: DNS resolution → TCP handshake → TLS handshake → HTTP GET → response parsed → subresources fetched → layout and paint. Must be in order; missing the subresource step loses 1.

### Part B — Diagnose (5, 1 each)
1. DNS — `dig support.example.com` / `nslookup`.
2. TLS — check certificate expiry and hostname; `openssl s_client -connect`.
3. Reverse proxy or upstream app — check proxy logs and the upstream health endpoint.
4. Front-end CSS / viewport — check the responsive media queries at 360 px.
5. Front-end JS or the form's action — open the console, check the network tab for a request.

### Part C — Explain (4)
2 = names a plausible cause in plain language · 1 = states a concrete first check · 1 = no unexplained jargon and reads naturally aloud.

**Total: 15.** Log in the dashboard. Below 10 → re-read the week's material and retake once (policy §7).
