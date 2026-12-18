# FDE-310 · Quiz & Exam

**Rules:** `Q1` 20 min closed book; `E1` 75 min, may use `man` and `dig`/`curl` help. Key in `quiz-key.md`.

## `Q1` · Networking and systems · 10 pts · W56 Fri

12 questions, 0.83 each (round to 10).

1. `A` vs `CNAME` vs `AAAA` record — one line each.
2. What does a TTL of 300 mean for a DNS change you just made?
3. `301` vs `302` — which one will browsers cache, and why does that bite?
4. You get `502` from nginx. Where is the failure, and what do you check first?
5. `504` — what is happening, and which timeout is probably too short?
6. `ss -ltnp` — what do the flags `l`, `t`, `n`, `p` each do?
7. `chmod 640` on a config file — who can read it?
8. What does `umask 022` mean for a new file's permissions?
9. `systemctl status` shows `failed` with exit code 1. What are your next two commands?
10. Ports: what runs on 22, 80, 443, 5432, and why does exposing 5432 publicly matter?
11. A process exists but `curl localhost:8080` says connection refused. Name three causes.
12. Why is `ping` working *not* evidence that an HTTP service is healthy?

## `E1` · Exam · 20 pts · W57 Fri

75 minutes. Three incident packs (logs, `curl -v` output, topology diagram). For each: the failing layer, the evidence you used, the next command you'd run, and the fix.

1. **(7)** DNS resolves to the wrong IP after a migration.
2. **(7)** TLS handshake fails intermittently on one client.
3. **(6)** The app is up and healthy, but the site returns `502` — a config change moved traffic to a dead upstream.

**Marking:** correct layer (2) + evidence (2) + next command (2) + fix (1–2) per pack, from `quiz-key.md`.
