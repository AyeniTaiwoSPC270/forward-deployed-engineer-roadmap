# FDE-130 · Developer Tooling & Unix

| | |
|---|---|
| **Credits** | 1.5 (36 hours) |
| **Weeks** | 21–23 · 12–30 Apr 2027 |
| **Prerequisites** | FDE-110 |
| **Assessment** | 100 points — §5 |
| **Pass mark** | 70/100 |

---

## 1. Why this course exists

An FDE works on servers, in other people's repos, over SSH, with a terminal that has no mouse. Hesitation at the command line costs hours per week and looks like inexperience on a call. This is a short, drills-heavy course: three weeks to make the shell, Git and an editor feel like extensions of your hands rather than obstacles.

## 2. Learning outcomes

1. Navigate, search and pipe fluently: `find`, `grep`/`rg`, `xargs`, `awk`, `sed`, redirection, `||`/`&&`.
2. Write a shell script with arguments, exit codes and `set -euo pipefail`.
3. Use Git beyond `add`/`commit`: branches, rebase, `stash`, `bisect`, recovering lost work with `reflog`.
4. Work comfortably over SSH with keys, and move files with `scp`/`rsync`.
5. Configure an editor you can use without a mouse (Neovim or VS Code keybindings) and a terminal multiplexer (`tmux`).
6. Keep dotfiles in a repo and restore a new machine from it in under 15 minutes.

## 3. Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **21** | Shell: navigation, pipes, find/grep, scripting | MIT *Missing Semester* **L1–L3** (missing-semester.mit.edu) | `L1` |
| **22** | Git properly: branching, rebase, bisect, reflog | *Pro Git* ch. 1–3 (git-scm.com/book) | `A1`, `L2` |
| **23** | SSH, tmux, editor, dotfiles, data wrangling | *Missing Semester* **L4, L5, L6, L9** · `jq` docs | `Q1`, `E1` |

## 4. Method

- **Every command gets typed, never pasted.** Including long ones — speed comes from structure, not memorisation.
- **Break things on purpose.** Detach a HEAD, `git reset --hard`, then recover with `reflog`. Do this before a customer's repo can teach it to you.
- **Cheat sheet you write yourself.** One page per week, in your own words. If you copy someone's, you learn their mental model, not yours.

## 5. Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `L1` | Lab | 15 | W21 | W21 Wed | Timed 45-min: find 10 hidden facts in a directory tree using only the shell |
| `A1` | Assignment | 30 | W22 | W22 Sun | **dotfiles repo**: reproducible setup script + README, restored on a clean profile |
| `L2` | Lab | 15 | W22 | W22 Sat | Timed 45-min Git rescue: recover 3 sabotaged repos |
| `Q1` | Quiz | 10 | W23 | W23 Fri | 12 questions on shell, Git and SSH |
| `E1` | Exam | 30 | W23 | W23 Sun | Practical, 60 min, no notes: given a messy repo and a log file, produce a branch, a fix, and a summary |
| | | **100** | | | |

## 6. Passing criteria

- ≥70/100, **and**
- `E1` passed on a machine that is not yours in spirit: a fresh shell, no aliases, no history.

## 7. Portfolio artefact

**dotfiles repo** — small, public, and quietly persuasive. It signals "this person works in a terminal" before anyone reads a line of Python.

## 8. Next

`FDE-140 Technical Communication & Support Writing` — week 24.
