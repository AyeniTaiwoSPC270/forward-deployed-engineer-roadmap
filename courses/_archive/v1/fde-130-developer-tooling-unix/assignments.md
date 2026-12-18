# FDE-130 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-130/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. For this course it must name the **exact command** that did the work for each task — if you used an editor for something a shell command could do, say so and say why.

---

## `L1` · Lab — Shell fluency, timed · 15 pts · set W21 · due W21

**Format:** 40 minutes, no notes, terminal only. You are given a directory of 200 messy files and 12 tasks to perform on it.

**Tasks include:** find the 5 largest files, find files modified in the last 24 h, replace a string across all `.txt` files, count lines matching a pattern per file, list unique file extensions with counts, find and delete empty directories, and archive everything matching a glob.

**Submit:** `L1/history.txt` — your shell history for the session (`history | tail -60`), plus `L1/answers.md` with the command that solved each task.

**Rubric (15):** 10 tasks correct · 3 commands are idiomatic (pipes, `find -exec`, `xargs`) rather than loops-of-loops · 2 no destructive mistakes.

**Rule:** if you delete something you shouldn't, you lose that task's points but not the whole lab. This is a practice environment; break it.

---

## `A1` · Assignment — Dotfiles repo · 30 pts · set W21 · due W22 Sun

**Goal:** a machine that is yours in ten minutes, on any machine.

**Do this:** build a real dotfiles repository:
1. `install.sh` — idempotent, safe to run twice, symlinks (not copies) configs into place, backs up anything it would overwrite.
2. Config for at least: shell (aliases, prompt, history settings), editor, and git (aliases, `user`, sensible defaults like `pull.rebase`).
3. A `Brewfile`/`packages.txt`/`apt list` for dependencies.
4. A `README.md` with a screenshot of the terminal and a 5-line install section.

**Requirements checklist:**
- [ ] `install.sh` is idempotent (proven: run it twice, second run changes nothing)
- [ ] No secrets in the repo (no tokens, no keys, no `.env`)
- [ ] `shellcheck` clean
- [ ] Works on a clean container (`docker run -it ubuntu bash` and follow your own README)

**Submit:** the repo in `A1/`, plus `A1/PROOF.md` with the output of the second `install.sh` run and a `shellcheck` run.

**Rubric (30):** 10 idempotency and safety (backups, no clobbering) · 8 quality and usefulness of the configs · 6 README accuracy, verified in a clean container · 3 `shellcheck` clean · 3 `NOTES.md`.

**Why 30 points:** this is the artefact that makes every later lab faster. A broken dotfiles repo costs you hours across the next 100 weeks.

---

## `L2` · Lab — Git surgery, timed · 15 pts · set W22 · due W22

**Format:** 45 minutes. You are given a repo in a bad state with 6 scenarios; fix each.

Scenarios: undo a commit that was already pushed (safely), recover a deleted branch, split a commit into two, squash three messy commits, resolve a merge conflict correctly, and find the commit that introduced a bug with `git bisect` (a script does the testing).

**Submit:** `L2/fixes.md` — for each scenario: the commands you used, the commit hashes before/after, and one sentence on what would have gone wrong with the alternative approach.

**Rubric (15):** 10 six scenarios resolved · 3 explanations show you know why, not just which command · 2 history is clean afterwards.

---

## `Q1` · Quiz — 10 pts · due W23

10 questions: `find` vs `grep` vs `xargs`, pipes and redirection, `git` recovery commands, shell quoting, `chmod`/`chown`, exit codes. In `quiz.md`.

---

## `E1` · Exam — 30 pts · due W23 Sun

**Format:** 75 minutes, practical, in a fresh container, closed book (except `man`).

You are dropped into a broken environment and must:
1. Diagnose why a provided script fails (3 bugs: quoting, missing `set -euo pipefail` effect, wrong path handling).
2. Fix it without rewriting it.
3. Make it idempotent.
4. Write a 10-line `Makefile` with `install`, `test`, `clean` targets.
5. Commit the work in 3 logical commits with good messages.

**Submit:** the container's resulting repo, exported as `E1/result.tar.gz`, plus `E1/notes.md`.

**Rubric (30):** 12 three bugs found and correctly fixed · 6 idempotency added · 5 Makefile works · 4 commit hygiene · 3 `notes.md` explains the diagnosis path.

**Note:** this exam is deliberately the closest thing in Semester 1 to a real on-the-job task — "someone's script is broken, fix it, don't break anything else".
