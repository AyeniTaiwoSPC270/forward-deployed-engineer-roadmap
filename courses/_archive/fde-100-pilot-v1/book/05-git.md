# Git: the habit that makes you hireable

> Git is not a backup system and not a file sync tool. It is a record of decisions. An FDE's git history is the first thing a customer's engineer reads before letting you near their codebase.

## Three places, four commands

Every git question is really "which of the three places is my file in?". Learn the three boxes and git stops being mysterious.

:::figure assets/git-states.svg "Working directory, staging area, repository. `git add` moves work into staging, `git commit` freezes staging into history, `git push` copies history to the remote. Nothing else happens without you saying so."

:::terminal
$ git status
On branch main
Changes not staged for commit:
  modified:   wrangle.py

$ git add wrangle.py
$ git commit -m "Handle rows with non-numeric amounts"
$ git push
:::

That is 95% of daily git. The remaining 5% — branches, merge conflicts, `revert` — only makes sense once the three boxes are automatic.

## Commit messages are a writing exercise

You will write thousands of these. They are read by strangers in a hurry, including future you at 23:00 during an incident.

| Bad | Why | Better |
|---|---|---|
| `fix` | fixes what? | `Fix off-by-one in date filter` |
| `updates` | updates are not information | `Add region totals to the report table` |
| `asdfasdf` | tells the reader you were annoyed | `Revert "Add region totals" — broke empty input` |
| `final` | there will be a final_v2 | `Handle empty result set without crashing` |

The rule: **the subject line completes the sentence "If applied, this commit will…"**. Under 60 characters, imperative mood, no full stop.

:::box plain "Why this matters more for an FDE"
You will push into customer repositories, often with review from engineers who do not know you. A clean history with readable messages is the cheapest evidence of professionalism you can produce, and it is the one thing they can check before the interview.
:::

## The three things that will go wrong

**1. "I committed a password."** Rotate the key first, then fix history. Deleting the file in a later commit does not remove it from earlier ones; the secret is still in the repo.

**2. "My push was rejected."** Someone else pushed first. `git pull --rebase` then push. If there is a conflict, git will mark the file and wait; open it, choose the correct lines, `git add` the file, `git rebase --continue`.

**3. "I want to undo my last commit."** `git revert HEAD` makes a new commit that reverses the old one — safe, honest, keeps history. `git reset --hard` erases work; use it only when you are certain and nothing is uncommitted that you need.

:::practice "Create the repo you will keep for two years"
1. Make `work/` a git repository: `git init`, then a `.gitignore` containing at least `.env`, `__pycache__/`, `*.pyc`, `.venv/`.
2. Commit your `SETUP.md` and `L1/ANSWERS.md` from the previous two weeks.
3. Create a GitHub repository called `fde-work` and push.
4. Write `GIT-NOTES.md`: the three boxes in your own words, plus one thing that confused you.
5. Make five commits this week, each with a proper message. Five, not one big "week 5".

By the practicum, this repository will hold the evidence for your entire programme. Treat it like a portfolio from commit one.
:::

:::resources
READ | Pro Git — chapters 2 and 3 only | https://git-scm.com/book/en/v2 | free, and the only git book you need
WATCH | MIT Missing Semester — Lecture 6: Version control (Git) | https://missing-semester.mit.edu/2020/lecture6/ | the three-box model, drawn live
READ | Conventional Commits | https://www.conventionalcommits.org/ | optional, but a good default for message shape
PRACTICE | Learn Git Branching | https://learngitbranching.js.org/ | interactive, 40 minutes, do the "main" track only
:::
