# FDE-130 · Quiz & Exam

**Rules:** no notes except `man`. 20 min for `Q1`, 75 min practical for `E1`. Key in `quiz-key.md`.

---

## `Q1` · Shell and Git · 10 pts · W23

10 questions · 1 pt each.

1. What is the difference between `>` and `>>`?
2. What does `2>&1` do, and why does order matter in `cmd > file 2>&1` vs `cmd 2>&1 > file`?
3. What does `find . -name "*.log" -mtime -1` return?
4. Why is `xargs` used instead of a `for` loop over `find` output?
5. What does `set -euo pipefail` change? Name all three effects.
6. What does `chmod 644 file` grant, to whom?
7. What is the difference between `git reset --hard` and `git revert`?
8. You committed a secret and pushed it. Name the two things you must do, in order.
9. What does `git reflog` record that `git log` does not?
10. What is the difference between `git fetch` and `git pull`?

---

## `E1` · Exam · 30 pts · W23 Sun

**Practical, 75 minutes, in a clean container.** You are handed `/work/broken/` containing `build.sh`, a `data/` folder and a partially broken repo.

1. **(12)** `build.sh` fails. Diagnose: it has three faults — unquoted variables breaking on paths with spaces, a missing `set -e` that lets a failed step continue, and a relative path that breaks when run from another directory. State the fault, the line, and the fix.
2. **(6)** Make the script idempotent: running it twice must produce the same result and change nothing on the second run.
3. **(5)** Write a `Makefile` with `install`, `test`, `clean` targets. `make test` must fail loudly if a test fails.
4. **(4)** Commit your work as three logical commits with conventional-commit messages.
5. **(3)** Write `NOTES.md`: the diagnostic path you took, and the first command you ran and why.

**Submission:** `E1/result.tar.gz` of the fixed workspace plus `E1/notes.md`.

**Marking:** see `quiz-key.md` §Exam.
