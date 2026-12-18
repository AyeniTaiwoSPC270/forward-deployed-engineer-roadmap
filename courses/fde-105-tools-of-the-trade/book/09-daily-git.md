# The daily loop: add, commit, push

> Ninety percent of professional Git use is five commands. The skill is not knowing more commands; it is making small, honest commits that a stranger can read.

A commit history is a message to the person who has to fix this in two years, and that person
is usually you with no memory of the week. A good history answers "what changed and why" one
commit at a time, without needing the diff.

This chapter is the working loop, then the habits that make the loop produce something worth
reading.

## Once per machine

```bash
$ git config --global user.name "Feyisayo Ogunbanjo"
$ git config --global user.email "you@example.com"
$ git config --global init.defaultBranch main
$ git config --global core.autocrlf input
$ git config --global pull.rebase false
$ git config --global core.editor "code --wait"    # or nano, or vim
```

`user.email` should be one that GitHub knows, or your commits will not be attributed to your
account. `core.autocrlf input` stops Windows line endings from turning every file into a
whole-file diff. `pull.rebase false` makes `git pull` merge instead of rebasing by default,
which is the least surprising behaviour for a beginner.

Check what is set, and where it comes from:

```bash
$ git config --list --show-origin
```

## Once per project

```bash
$ git init                      # start a repository here
$ git clone <url>               # or copy an existing one
```

For `git init`, the first thing to write is not code. It is `.gitignore`:

```gitignore
# Python
__pycache__/
*.pyc
.venv/
.env

# editors and OS
.vscode/
.idea/
.DS_Store
Thumbs.db

# build output and data
build/
dist/
*.log
data/raw/
```

A file committed once is in the history forever, even after you delete it — the blob stays
reachable from the old commit. Secrets are the dangerous case: an API key pushed to a public
repository is compromised within minutes, and removing it requires rewriting history and
rotating the key. `.gitignore` before the first commit is the only cheap defence.

:::box red "The .env that got committed"
You commit `.env` with a database password. You notice, delete the file, commit the deletion,
and push. **The password is still in the history** and anyone can `git show` it.

What to do: rotate the credential first — assume it is public. Then, if the repository is
private and you must clean it, rewrite history with `git filter-repo` and force-push, warning
every collaborator. On a public repository, assume the secret is burned; rotation is the fix,
cleanup is cosmetic.
:::

## The loop

```bash
$ git status                 # what changed?
$ git diff                   # what exactly changed, line by line?
$ git add src/report.py      # stage one file
$ git diff --staged          # what am I about to commit?
$ git commit -m "Reject rows with a blank price"
$ git push
```

Five commands. The two that people skip are `git diff --staged` and reading `git status`
properly. Both take two seconds and prevent the commit that includes a debug print, a
password, or three unrelated changes.

### `git add` variants

```bash
$ git add file.py            # one file
$ git add src/               # a folder
$ git add -A                 # everything, including deletions
$ git add -u                 # only files already tracked
$ git add -p                 # interactively, hunk by hunk — the important one
```

`git add -p` walks each change and asks `y` (stage), `n` (skip), `s` (split into smaller
hunks), `e` (edit). It is how you turn one messy afternoon of edits into four coherent commits
without touching the undo button. Learn it in week one; it changes what your history looks
like.

### Writing a commit message

The convention, used by Git itself, Linux, and most professional teams:

```
Short summary in the imperative, under 72 characters

Why this change was needed, what the previous behaviour was, and what
it is now. Wrap at 72. Mention the ticket if there is one. Say what you
did not do, if that matters.
```

```
Reject rows with a blank unit price

The daily report crashed on the customer's November file: one row had an
empty price and float("") raised. Blank prices now go to the rejection
list with the line number, and the report still exits 0.

Closes #14.
```

Note what the message does: it names the *behaviour*, not the file. "Update report.py" is
useless; the diff already says which file. "Fix bug" is worse than useless.

| Bad | Better |
|---|---|
| fix | Reject rows with a blank unit price |
| updates | Sort the summary by date before printing |
| wip | (do not push this) |
| asdf | (delete it) |
| fixed the thing we talked about | Handle a missing input file without a traceback |

If you cannot write a specific summary, the commit is probably doing too much. Split it.

## Looking at what you have

```bash
$ git status --short
 M src/report.py
?? notes.txt
A  tests/test_report.py
```

Two columns: staged on the left, working tree on the right. `M` modified, `A` added, `D`
deleted, `??` untracked, `R` renamed.

```bash
$ git diff                     # working tree vs index
$ git diff --staged            # index vs HEAD (what the commit will contain)
$ git diff HEAD                # working tree vs HEAD (everything since the last commit)
$ git diff main..feature       # between branches
$ git diff --stat              # summary: which files, how many lines
```

## Undoing, before you commit

```bash
$ git restore file.py              # discard working-tree changes to a file
$ git restore --staged file.py     # unstage, keep the changes
$ git restore .                    # discard everything unstaged — dangerous, no undo
$ git clean -n                     # list untracked files that would be removed
$ git clean -f                     # remove them; -n first, always
```

`git restore` replaced the old `git checkout -- file`, and the split is deliberate: `restore`
changes files, `switch` changes branches, and neither does both by accident.

:::box amber "`git restore .` has no undo"
It overwrites the working tree with the index. Anything you had not staged is gone — not in a
stash, not in the reflog, because it was never committed. The only recovery is your editor's
undo history.

Before any bulk restore, run `git stash push -u` instead: it saves the changes, including
untracked files, and you can drop the stash later if you did not need it.
:::

## Stash: the pocket

```bash
$ git stash push -m "half-done validation"
$ git stash list
$ git stash pop             # apply and drop
$ git stash apply           # apply and keep
$ git stash drop
```

Use it when you must switch branches with uncommitted work. Do not use it as a filing system;
a stash you cannot remember is a change you have lost.

## Amending, and when not to

```bash
$ git commit --amend -m "Better message"
$ git add forgotten.py
$ git commit --amend --no-edit
```

`--amend` replaces the last commit with a new one. It is fine **before pushing**. After
pushing, it rewrites a commit other people may have based work on; on a shared branch that
means a force-push and a confused teammate. The rule: amend freely on unpushed work, never on
`main`.

## Talking to the server

```bash
$ git remote -v                        # where does origin point?
$ git fetch                            # download new commits, change nothing local
$ git pull                             # fetch + merge into your branch
$ git push                             # upload your commits
$ git push -u origin feature/login     # first push of a new branch, sets upstream
```

`fetch` then `pull` is the professional habit: `fetch` is safe and lets you look at what
arrived (`git log HEAD..origin/main`) before merging it into your work.

If `push` is rejected, it is because the remote has commits you do not. Do not force-push to
fix it. `git pull`, resolve anything, then push.

## Habits that separate a readable history from a landfill

1. **Commit one idea at a time.** If the message needs "and", split the commit.
2. **Commit early, push often.** Unpushed work exists on one disk. That disk has no backup.
3. **Never commit generated files.** Add them to `.gitignore` first, not after.
4. **Never commit secrets.** If you did, rotate them.
5. **Read `git status` before every commit.** It is the last checkpoint before history.
6. **Write the message for the reviewer, not for yourself.** "Fix typo" is fine; "fix" is not.

:::practice "Turn one afternoon into four commits"
Take any folder of work with uncommitted changes, or make some:

1. Run `git diff --stat` and list the distinct ideas in the changes.
2. Use `git add -p` to stage only the first idea. Commit it with a message that names the
   behaviour.
3. Repeat for the remaining ideas. Four commits, four messages.
4. Run `git log --oneline` and ask: could a stranger tell what happened this afternoon?
5. If any message is vague, rebase to reword it — the next chapter shows how.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 6 (the daily commands section) | https://www.youtube.com/results?search_query=missing+semester+lecture+6+git | `add -p`, `diff`, `log`, and what the staging area is for

READ | Pro Git, chapters 2–3 | https://git-scm.com/book/en/v2 | The reference for everything in this chapter

READ | How to Write a Git Commit Message | https://cbea.ms/git-commit/ | Seven rules, with the reasoning; read it once and keep the rules

PRACTISE | Learn Git Branching: "Main" sequence | https://learngitbranching.js.org | Commits, branches, merging, in a visual sandbox
:::

You can now work safely on one branch. The next chapter is what happens when two lines of work
touch the same file — and how to get out of it without panic.
