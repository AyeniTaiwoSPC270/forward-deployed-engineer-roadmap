# FDE-130 · Answer Key

---

## `Q1` (10 × 1)

1. `>` truncates and writes; `>>` appends.
2. It redirects stderr to wherever stdout currently points. In `cmd > file 2>&1` stdout already points at the file, so both go there. In `cmd 2>&1 > file` stderr is pointed at the *old* stdout (the terminal) before stdout is redirected — so errors still hit the screen.
3. Files ending `.log` modified within the last 24 hours.
4. `find` output can contain spaces and newlines; a shell `for` loop splits on whitespace and breaks. `xargs -0` with `-print0` is safe.
5. `-e` exit on error; `-u` error on unset variable; `pipefail` a pipeline fails if any stage fails, not just the last.
6. Read+write for the owner, read for group and others.
7. `reset --hard` moves the branch pointer and discards commits and working changes (history rewritten); `revert` adds a new commit that undoes the change (history preserved).
8. Rotate/revoke the secret, then purge it from history (and force-push if you own the branch). Order matters: rotating first limits the exposure window.
9. Every movement of `HEAD` and branch tips, including commits no longer reachable from any branch — the recovery tool.
10. `fetch` downloads and updates remote-tracking refs; `pull` fetches then integrates (merge or rebase) into your branch.

---

## `E1` (30)

1. **(12, 4 each)** Fault + line + fix:
   - Unquoted `$VAR` in `cp $SRC $DST` breaks on paths with spaces → quote: `"$SRC"`.
   - No `set -e` (or `|| exit 1`) → a failed step continues and later steps operate on nothing → add `set -euo pipefail`.
   - Relative path (`./data`) fails when invoked from elsewhere → resolve with `cd "$(dirname "$0")"` or use an absolute/`$PWD`-independent path.
2. **(6)** Idempotency: check-then-create (`mkdir -p`, `cp -n` or compare hashes), no appending without clearing, no duplicate output. Verified by running twice and diffing.
3. **(5)** `make test` runs the suite and propagates a non-zero exit; `.PHONY` declared.
4. **(4)** Three commits, each one concern, conventional messages (`fix(build): quote paths`, `feat(build): make idempotent`, `chore: add makefile`).
5. **(3)** Notes name the first command (usually `bash -x build.sh` or reading the error) and why.

**Total 30.** Below 21 → redo L1 and one full pass of Missing Semester L2 before Semester 2.
