# Lab 3 — A history someone can read

**Time:** 4 hours · **Weight:** 40% of the lab mark · **Due:** Saturday of week 6

## Goal

Build a small repository with a deliberate history: staged commits, an ignored file that never
enters history, a deleted file recovered, a feature branch merged with its structure intact, a
tag, and an amended commit. Then prove the history says what you meant, using `git log` and
plumbing commands.

This is graded on the repository, not on a printout. The tests run `git` against
`submission/repo` and check the graph, the blobs, the modes and the messages.

## Setup

```bash
mkdir -p submission/repo
cd submission/repo
git init -b main
git config user.name "your name"
git config user.email "you@example.com"
```

If `git init -b` is rejected, your Git is older than 2.28: run `git init` then
`git branch -M main`.

Nothing else is provided. The lab is the work.

## The steps, and what each one is testing

Do these in order. The commit messages must match **exactly** — they are part of the contract,
and a reviewer reads them first.

### 1. The first commit

Create `README.md`:

```markdown
# Customer report

Reads the customer's orders and prints a daily summary.
```

Commit with the message: `Add README`

### 2. Stage one file, not everything

Create `report.sh`, make it executable, and create `app.log` with any content:

```bash
#!/usr/bin/env bash
set -euo pipefail
echo "report"
```

On Windows, `chmod +x` does not change what Git records, so mark the mode explicitly before
committing:

```bash
git add report.sh
git update-index --chmod=+x report.sh
git ls-files -s report.sh          # must start with 100755
```

Commit with the message: `Add pipeline script`

`app.log` must stay untracked. This is the point of the step: `git add -A` would have
committed it, and generated files in history are a mess you cannot undo cheaply.

### 3. Ignore generated files

Create `.gitignore` containing at least:

```
*.log
.venv/
__pycache__/
```

Commit with the message: `Ignore generated files`

### 4. Delete, then recover

Create `notes.txt` containing exactly the line `keep me`.

- Commit with the message: `Add notes`
- Delete the file, commit with the message: `Remove notes by mistake`
- Restore it from the previous commit — using Git, not by retyping — and commit with the
  message: `Restore notes`

The final tree must contain `notes.txt` with the line `keep me`.

### 5. A branch, merged so that it is visible

```bash
git switch -c feature/docs
```

Create `docs/usage.md` containing a `# Usage` heading and one sentence. Commit with the
message: `Document usage`

Switch back to `main` and merge with a **merge commit**, not a fast-forward:

```bash
git switch main
git merge --no-ff feature/docs -m "Merge branch 'feature/docs'"
```

### 6. Tag the merge

Tag the merge commit as `v1.0`. Annotated or lightweight both pass, but an annotated tag
(`git tag -a v1.0 -m "First usable version"`) is the professional choice.

### 7. Amend before anyone sees it

Create `summary.md` with one heading, and commit with a deliberately bad message: `wip`.

Then rewrite that message before it goes anywhere:

```bash
git commit --amend -m "Add summary heading"
```

`wip` must not exist anywhere in the repository afterwards.

### 8. Finish clean

- `git status` must be clean: `app.log` is ignored, and nothing else is uncommitted.
- The final commit on `main` must be `Add summary heading`.

## Acceptance criteria

1. `submission/repo` is a Git repository; `HEAD` is on `main`.
2. All eight required messages appear, in order, on `main`'s history.
3. `app.log` exists in the working tree, is ignored, and appears in **no** commit.
4. `.gitignore` is committed and contains `*.log`, `.venv/`, `__pycache__/`.
5. `notes.txt` is present with the line `keep me`, and its deletion is in the history.
6. A merge commit exists with `feature/docs` as a parent.
7. `v1.0` points at that merge commit.
8. No commit message `wip` exists in any commit on any ref.
9. `report.sh` is committed with the executable bit (mode `100755`).
10. Working tree clean.

## How it is marked

| Criterion | Points |
|---|---|
| Required commits and order | 20 |
| Clean staging (no `app.log` in history) | 15 |
| `.gitignore` committed with the three patterns | 10 |
| Delete and restore visible in history | 15 |
| Merge commit and tag on it | 20 |
| Amend: no `wip` anywhere | 10 |
| Executable bit on `report.sh` | 5 |
| Clean working tree | 5 |

Pass mark 70. Inspect your own work with:

```bash
git log --oneline --graph --decorate --all
git log --all --name-only --format="%h %s"
git ls-files -s
git rev-list --merges --count HEAD
```

## Hint ladder

1. **`git init -b main` fails.** Older Git. `git init`, then `git branch -M main` before the
   first commit.
2. **`app.log` got committed.** `git rm --cached app.log`, add it to `.gitignore`, commit the
   change. History still contains it from before — which is exactly why the tests check every
   commit, not just the tip.
3. **The merge fast-forwarded.** You merged from `main` while `main` had not moved, or you used
   `git merge` without `--no-ff`. `git reset --hard HEAD~1` and merge again with `--no-ff`.
4. **The tag points at the wrong commit.** `git tag -d v1.0`, then tag the merge commit by
   hash: `git tag -a v1.0 -m "First usable version" <sha>`.
5. **`wip` is still there.** `--amend` replaces the tip commit; if you have committed on top,
   use `git rebase -i` and `reword` the offending commit.
6. **`report.sh` is committed as `100644`.** You are on Windows, where `chmod` does not reach
   Git's index. `git update-index --chmod=+x report.sh`, then check `git ls-files -s`.
7. **`notes.txt` is restored but the deletion is not in history.** You must commit the
   deletion separately before restoring. A delete-and-recreate in one working session shows
   nothing.

## What good looks like

`git log --graph --oneline --decorate --all` tells the whole story in eight lines: setup,
script, ignore, the mistake, the recovery, a labelled feature branch, a tagged release, and one
small cleanup. Someone who has never met you can read it and know what happened. That is the
standard for the rest of the programme.
