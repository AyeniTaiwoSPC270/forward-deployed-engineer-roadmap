# FDE-250 · Answer Key

## `Q1` (10 × 1)

1. `git revert` (safe, history preserved) or `git reset --hard` + force-push (rewrites history). On a shared branch: revert — others already have your commits.
2. Commits and `HEAD` movements that are no longer reachable from any branch — e.g. a branch deleted after a bad rebase.
3. Subject in the imperative and ≤72 characters; a body explaining *why*; a reference/issue link if relevant.
4. It rewrites commits others have based work on, forcing everyone to reconcile rewritten history.
5. Unit (fast, logic), integration (components together, wiring, DB), end-to-end (the real path, slow, brittle).
6. When the mock is testing your mock's assumptions rather than your code's behaviour — e.g. asserting a function was called instead of asserting the result.
7. Time, ordering, network, shared state, randomness, unawaited async. Worse than no test because it teaches everyone to ignore red.
8. Environment differences (versions, env vars), uncommitted files, test ordering/state, timezone/locale, missing service (DB), cache.
9. What and why → how to test it → risk/rollback → screenshots if UI.
10. Because the author is the least reliable judge of their own change, and the gate is the only thing that runs on every change without human memory.

---

## `E1` (20)

1. **(10)** 2 pts per comment: names the line, the defect, and the consequence. "This looks wrong" scores 1.
2. **(4)** The blocking one is whichever can cause data loss or a broken deploy — typically the unhandled `None` or the missing migration.
3. **(3)** Verdict must match the comments (request changes when a blocking issue exists).
4. **(3)** Names the failing step, quotes the error line, and gives the plausible cause.

**Total 20.** Below 14 → re-read the Google code review guide, then redo the review on your own last PR.
