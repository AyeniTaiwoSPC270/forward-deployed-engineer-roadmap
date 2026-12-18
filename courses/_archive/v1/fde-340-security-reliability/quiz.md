# FDE-340 · Quiz & Exam

**Rules:** `Q1` 25 min closed book; `E1` 60 min, docs allowed. Key in `quiz-key.md`.

## `Q1` · Security and reliability · 15 pts · W70

12 questions.

1. **(2)** Distinguish injection, XSS and SSRF in one line each.
2. **(2)** What is IDOR, and what single server-side check prevents it?
3. **(1)** Why is `' OR 1=1 --` still effective in 2029?
4. **(1)** Why must secrets be rotated when leaked, not just removed from the repo?
5. **(1)** What does least privilege mean for a database user?
6. **(2)** Name two ways to prevent an XSS in a React app and one that only appears to.
7. **(1)** Why is a verbose error message a security issue?
8. **(2)** Explain retry with exponential backoff and jitter, and why jitter matters.
9. **(1)** When must a request NOT be retried?
10. **(1)** What makes an operation idempotent, and why does closing a ticket twice need it?
11. **(1)** What is a rate limit for, beyond blocking abuse?
12. **(1)** Rank by severity: a stack trace on a 500 page vs an open S3 bucket vs `httpOnly` missing on a session cookie. Justify in one sentence.

## `E1` · Exam · 20 pts · W71 Fri

60 minutes. A 200-line vulnerable service is provided.

1. **(10)** Find 5 issues and rank them.
2. **(6)** Write the fix (code or precise instruction) for the top 2.
3. **(4)** For each of the 5, one line on exploitability × impact.

**Seeded issues:** SQL string interpolation, a missing ownership check, a secret in a config default, `pickle.loads` on user input, and a verbose error returning details.
