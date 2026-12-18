# Branches, conflicts, and the reflog

> A conflict is not an error. Git is telling you that two people changed the same lines and it will not guess which is right. That is the correct behaviour.

One branch is enough until it is not. The moment you start a change you cannot finish in an
hour, you need somewhere to put it that is not `main` — because `main` must always be in a
state you could show someone.

This chapter is branches, the three ways to combine them, how to resolve a conflict by reading
it, and how to recover when you think you have destroyed something.

## Making and moving between branches

```bash
$ git switch -c feature/reject-blank-price     # create and switch
$ git switch main                              # go back
$ git branch                                   # list local branches
$ git branch -a                                # include remote-tracking branches
$ git branch -d feature/done                   # delete, refuses if unmerged
$ git branch -D feature/abandoned              # delete anyway
```

Name branches so the list is readable: `feature/`, `fix/`, `docs/`, then a short slug. Teams
that use ticket numbers use `FDE-105/blank-price`. The prefix costs nothing and tells a
reviewer what kind of change to expect before opening it.

Keep `main` working. The rule that makes branches useful is that `main` always passes its tests
and always runs. If a half-finished experiment lands on `main`, the branch has no value.

## Merging: three kinds

### Fast-forward

If `main` has not moved since you branched, the merge is just moving the label forward:

```bash
$ git switch main
$ git merge feature/small-fix
Updating 9f2c1a4..b31d7e2
Fast-forward
```

No merge commit; history stays a straight line. Fine for a one-commit fix.

### Three-way merge

If both branches have new commits, Git finds the common ancestor, compares both sides against
it, and creates a merge commit with two parents:

```bash
$ git merge --no-ff feature/reject-blank-price
Merge made by the 'ort' strategy.
```

`--no-ff` forces a merge commit even when a fast-forward is possible, which keeps the feature
visible as a group in the graph. Many teams require it; it is a preference, not a law.

### Squash merge

Take all the commits from a branch, combine them into one change, and apply it to `main`:

```bash
$ git switch main
$ git merge --squash feature/messy-work
$ git commit -m "Add blank-price rejection (#14)"
```

The branch's individual commits disappear; one commit lands. This is what GitHub's "Squash and
merge" button does, and it is the dominant convention on hosted repositories because it keeps
`main` linear and each feature atomic. The cost: the detailed history of how you got there is
gone (it remains on the branch until deleted).

| Method | History shape | Use when |
|---|---|---|
| fast-forward | straight line | tiny fix, one commit |
| merge commit | branch preserved in the graph | the feature's internal steps matter |
| squash | one commit per feature | hosted PRs, most professional teams |

## Conflicts: read, do not panic

A conflict happens when the same lines changed on both sides. Git stops and marks the file:

```python
def summarise(records):
<<<<<<< HEAD
    return sorted(group_by_date(records))
=======
    return group_by_date(records, sort=True)
>>>>>>> feature/reject-blank-price
```

The markers mean:

- `<<<<<<< HEAD` — start of **your** side (the branch you are merging into)
- `=======` — the divider
- `>>>>>>> feature/...` — end of **their** side

Resolving means editing the file until it contains what you want, deleting the three marker
lines, and then telling Git it is resolved:

```bash
$ git add src/report.py
$ git commit                    # merge commit; message is pre-filled
```

Or abort entirely and return to the state before the merge:

```bash
$ git merge --abort
```

The important habit: **never delete a conflict by choosing one side blindly.** The resolution is
usually a combination, and sometimes neither side is right. Read the surrounding function,
decide what the code should do now, and write that.

:::box amber "Conflicts are not corruption"
Git has not broken your files, and nothing is lost. Both versions are in the object store and
in the branch labels. If you make a mess of the resolution, `git merge --abort` puts everything
back. The only irrecoverable move is deleting the file and committing that.

For a conflict you do not understand, look at each side separately:

```bash
$ git log --oneline --left-right HEAD...feature/x -- src/report.py
$ git diff HEAD:src/report.py feature/x:src/report.py
```
:::

### When conflicts repeat

If the same file conflicts every time you merge, the branches have diverged too far. The fix is
not better conflict resolution; it is merging `main` into your branch **daily** so the
divergence stays small. Small conflicts are boring. Boring is the target.

## Rebase: replaying your work on top of theirs

Rebase takes your commits, sets them aside, moves to the new base, and re-applies them one by
one:

```bash
$ git switch feature/login
$ git rebase main
```

The result is a straight line: your commits appear to have been written after `main`'s latest.
That is a lie about time, and a useful one — the history reads as "feature built on current
main", with no crossing lines.

**The rule:** rebase only commits you have not pushed. Rebasing rewrites hashes; anyone who
pulled your old commits now has a diverged history. On a shared branch, a rebase means
force-pushing and asking everyone to reset.

Interactive rebase is the history editor:

```bash
$ git rebase -i HEAD~4
```

```
pick 1a2b3c4 Add validation
squash 2b3c4d5 fix typo
reword 3c4d5e6 Add tests for blank price
drop 4d5e6f7 debug print
```

`pick` keeps, `squash` folds into the previous commit, `reword` edits the message, `drop`
removes. This is how a messy afternoon becomes three clean commits before anyone sees them.

:::box red "Rebase after pushing"
You rebase a branch you already pushed. `git push` is rejected. You force-push. A colleague who
had pulled the branch now has commits that no longer exist upstream and gets conflicts on
everything.

If you must rewrite a pushed branch, use `git push --force-with-lease`, which refuses if
someone else pushed in the meantime. Better: do not rewrite shared branches at all. Rewrite
your own feature branch before the pull request, never after review has started.
:::

## Recovering: the reflog

Git records every movement of `HEAD` in `.git/logs/HEAD`, for 90 days by default. That record
is the reflog, and it is the answer to "I think I lost my work".

```bash
$ git reflog
9f2c1a4 HEAD@{0}: commit: Add validation
1a2b3c4 HEAD@{1}: rebase (finish): returning to refs/heads/feature
7d8e9f0 HEAD@{2}: checkout: moving from main to feature
```

Every line is a state your repository was in. To go back:

```bash
$ git switch -c rescue HEAD@{2}
```

Scenarios this fixes, all of which look fatal and are not:

| Situation | Recovery |
|---|---|
| `git reset --hard` deleted commits | `git reflog`, then branch at the old hash |
| a branch was deleted with `-D` | `git reflog`, find its last commit, branch there |
| a bad rebase | `git rebase --abort`, or reflog back |
| a commit was amended away | reflog shows the pre-amend hash |
| detached HEAD commits "lost" | reflog, branch at the hash |

The only things the reflog cannot save are changes that were never committed and got
overwritten by `git restore` or `git checkout -- .`. Commit more often; that is the real
insurance.

## A conflict you will actually meet

Two branches both edited the same chapter of a book:

```bash
$ git switch main
$ git merge feature/lab-4
Auto-merging courses/fde-105/book/06-scripts.md
CONFLICT (content): Merge conflict in courses/fde-105/book/06-scripts.md
Automatic merge failed; fix conflicts and then commit the result.
$ git status
both modified:   courses/fde-105/book/06-scripts.md
```

Open the file, find the markers, read both versions, keep both paragraphs if they are both
true (this is common in prose), delete the markers, `git add`, `git commit`. Then check that the
merged book still builds — a conflict resolved correctly at the text level can still be wrong
at the level of meaning.

:::practice "Cause and resolve a conflict on purpose"
1. Create a repository with one file containing five lines. Commit.
2. Create branch `a`, change line 1, commit.
3. Switch to `main`, change line 1 differently, commit in `main`.
4. `git merge a` — read the conflict markers before touching anything.
5. Resolve by keeping a combination of both lines, `git add`, `git commit`.
6. Run `git log --graph --oneline --all` and identify the merge commit's two parents.
7. Then do it again on a throwaway branch, but this time run `git merge --abort` and confirm
   nothing changed.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 6 (branching and merging) | https://www.youtube.com/results?search_query=missing+semester+git+branching+merging | Merge vs rebase, drawn

READ | Pro Git, chapter 3: Git Branching | https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell | The reference, with diagrams

PRACTISE | Learn Git Branching: "Advanced Topics" | https://learngitbranching.js.org | Rebase, cherry-pick and reflog in a sandbox where mistakes cost nothing

READ | git reflog: what it is and how to use it | https://git-scm.com/docs/git-reflog | Skim; remember the recovery table above
:::

You now have the two things Git requires: a model of what it stores, and the discipline to keep
history readable. The next part is about the surface you type all of this into.
