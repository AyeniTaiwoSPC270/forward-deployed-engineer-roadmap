# FDE-100 · Quiz 1 and Exam — answer key

Mark your own work in a different colour, the same day. A question you got right
by luck is a question you do not know; mark it as wrong and write the correct
answer out in full.

---

## Q1 · Quiz 1 — key (1 point each)

**1.** An FDE changes the product or the customer's system to close the gap; a
support engineer diagnoses and routes the problem to someone else. *Marking: both
halves required — "fixes things" alone is not enough.*

**2.** (a) Commit access to the product's codebase; (b) engineering skill sufficient
to use it. *Marking: presenting/demoing is not one of the two.*

**3.** Discover → Prototype → Deploy → Operate → Measure → Tell the story.
*Marking: order matters; 1 point only if all six are in sequence.*

**4.** Discovery: **FDE-440**. Operating: **FDE-330** (observability) or **FDE-350**
(deployment lab). Accept either for the second half. *Marking: FDE-320 alone is
containers/CI, not operation.*

**5.** **False.** That is the configuration/demo variant; this programme trains the
version with commit access.

**6.** 70/100.

**7.** Retaken (once, after two weeks, capped at C). It is not averaged and not waived.

**8.** 24 focused hours.

**9.** The Saturday deep build — 150 minutes.

**10.** Because every later course assumes both, and because they are habits: taught
late, they get learned badly under pressure. *Any answer naming "prerequisite for
everything else" or "habit" scores.*

**11.** Terminal (shell), browser with devtools, notes. *Two of three.*

**12.** Because in six months you will be on a different machine and will not
remember what you did; also because version drift is the cause of "works on my
machine". *Any specific, plausible reason scores; "so I remember" alone does not.*

**Total: 10.** Record in the dashboard on the same day.

---

## E1 · Exam — key (10 points)

### Part A (1 point each)

**A1.** An absolute path starts at the filesystem root (`/…`) and is valid from
anywhere; a relative path is resolved from the current working directory.

**A2.** It allows the kernel to execute the file directly (`./script.sh`). `bash
script.sh` only needs read permission because `bash` is the executable and the file
is merely input.

**A3.** Working directory → staging area (`git add`) → repository (`git commit`).
*Marking: the third box must be the repository, not "GitHub"; the remote is a copy.*

### Part B (1 point each)

1. `cd ../../..` from `/home/you/work/courses/fde-100` → **`/home`**.
2. `mkdir -p a/b && cd a` → **`/home/a`**; `mkdir -p` creates `a/b`, then `cd a`
   moves into `a`, not `b`.
3. `rm -rf ../a` → deletes `/home/a` and everything in it, **permanently**; there is
   no trash and no undo.

*Marking: full point only if the path is exact. Half credit for the right idea with
a wrong path — and note it, because paths are the skill here.*

### Part C (4 points)

1. Most likely, in order: **(a)** the branch is `master` but Pages is set to `main`
   (or vice versa); **(b)** Pages was enabled before any commit existed, so nothing
   was built; **(c)** the file is `Index.html` / `index.htm`, and Linux is
   case-sensitive. *2 points for all three in a defensible order; 1 point for two.*

2. Confirmation for (a): `git branch --show-current` and compare with Settings →
   Pages → branch; or `git ls-remote --heads origin` to see what the remote has.

3. Case sensitivity: `index.html` ≠ `Index.html` on the Linux machine serving your
   site, but they are the same file on Windows, so it works locally and 404s in
   production. *1 point for naming case, 1 for explaining the local/production
   difference.*

**Total: 10.** **Pass gate: 6/10.** Below 6, the course is failed regardless of the
other 90 points — retake in the same semester if the calendar allows, otherwise in
the retake window.

---

## Marking discipline

- Mark from the key, not from memory, and not from what you meant to write.
- A correct answer with no reasoning is worth half on Parts A and C, where the
  point is the explanation.
- If an answer is better than this key, award the point and add a line to
  `work/log.md` — the key is not the ceiling.
