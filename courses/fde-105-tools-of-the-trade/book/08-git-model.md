# Git is a filing cabinet, not a dropbox

> Git is not a backup tool with commits. It is a content-addressed store of snapshots plus a set of movable labels. Once you can see the objects, every command stops being magic.

Most people learn Git as a list of commands that must be typed in the right order. That works
until something goes wrong, and then it fails completely, because there is no model to reason
from. This chapter builds the model. It is smaller than you expect: four kinds of object and
three kinds of pointer.

## The problem Git solves

You need to answer, for any file at any point in its history: what did it contain, who changed
it, when, and why. You need this to be cheap — cheap enough that saving a version costs
nothing, so people do it often. And you need it to work offline, between people who do not
trust a central server.

The design that answers all three: store every version of every file, address it by a hash of
its contents, and let the "current version" be a pointer you can move.

## Four objects

Everything in `.git/objects` is one of four things.

| Object | Contains | Created by |
|---|---|---|
| **blob** | file contents, nothing else | `git add` (writes the blob) |
| **tree** | names, modes, and hashes of blobs and subtrees | `git commit` / `git write-tree` |
| **commit** | one tree, a parent commit, author, date, message | `git commit` |
| **tag** | a name pointing at a commit, with a message | `git tag -a` |

A **blob** has no name and no history. It is the bytes of one version of one file. Two files
with identical contents share one blob, which is why copying a 10 MB file around inside a
repository costs nothing.

A **tree** is a directory listing: it maps names to blob hashes (files) and tree hashes
(subdirectories). It is a snapshot of one folder at one moment.

A **commit** points at exactly one tree — the root of the project at that moment — plus zero or
more parent commits. That is the whole trick: **a commit is a snapshot plus a link to its
parent**. History is the chain of those links.

```bash
$ git cat-file -p HEAD
tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904
parent 1a2b3c4d5e6f...
author Feyisayo <feyisayo@example.com> 1763856000 +0100
committer Feyisayo <feyisayo@example.com> 1763856000 +0100

    Add the validation step

$ git cat-file -p HEAD^{tree}
100644 blob 8a3f...    README.md
040000 tree 2c1d...    src
```

Every hash is the SHA-1 (in newer repositories, SHA-256) of the object's contents. Change one
byte of a file and its blob hash changes, which changes the tree hash, which changes the
commit hash, which changes every commit after it. That is why history cannot be edited without
rewriting hashes — and why `git rebase` produces new commits rather than moving old ones.

:::box blue "Content addressing in one sentence"
A hash is a name derived from the contents, so the same contents always get the same name and
different contents cannot silently keep the old name. Git uses this for deduplication, for
integrity, and for speed: comparing two commits is comparing two 40-character strings, not
walking 10,000 files.
:::

## Three pointers, and the index

Commits live in the object store, which is append-only. Nothing in Git ever "moves" a commit.
What moves are **references** — small files containing a hash.

| Pointer | Where | Points at |
|---|---|---|
| `HEAD` | `.git/HEAD` | the branch you are on, or a commit (detached) |
| branch (`main`) | `.git/refs/heads/main` | the newest commit on that line of work |
| remote branch (`origin/main`) | `.git/refs/remotes/origin/main` | your last known position of the server |

And one structure that is not an object:

**The index** (also called the staging area) is a single file, `.git/index`, listing what the
next commit will contain. It is a proposed tree. `git add` writes a blob and updates the index;
`git commit` turns the index into a tree and wraps it in a commit.

This is why Git has three states and not two:

```
working tree  --git add-->  index  --git commit-->  repository
   (files)                 (staged)                 (history)
```

`git status` is a comparison of all three. "Changes not staged" means the working tree differs
from the index. "Changes to be committed" means the index differs from `HEAD`. Once you hold
that picture, the output stops being a wall of text.

## Reading history properly

```bash
$ git log --oneline --graph --decorate --all
* 9f2c1a4 (HEAD -> main, origin/main) Add validation step
* 1a2b3c4 Fix off-by-one in total
* 7d8e9f0 Initial commit
```

`--oneline` gives one line per commit, `--graph` draws the branch structure, `--decorate`
shows where the labels point, `--all` includes every branch. Make it an alias in the first
week:

```bash
$ git config --global alias.lg "log --oneline --graph --decorate --all"
$ git lg
```

Other views worth knowing:

```bash
$ git log --stat                 # files changed per commit
$ git log -p README.md           # full diffs for one file
$ git log -S "validate"          # commits that added or removed a string
$ git log --since="2 weeks ago" --author=Feyisayo
$ git show 9f2c1a4               # one commit, full diff
$ git blame src/report.py        # which commit last touched each line
$ git diff HEAD~3..HEAD -- src/  # changes across the last three commits
```

`git log -S` is the one that feels like a superpower: "when did this function disappear?" It
searches the diffs, not the messages, and it answers a question that would otherwise take an
hour of reading.

## What a branch really is

A branch is a 41-byte text file containing a commit hash. Creating one is therefore instant and
free:

```bash
$ git branch experiment          # creates .git/refs/heads/experiment
$ cat .git/refs/heads/main
9f2c1a4b...
```

`git switch experiment` does two things: writes `refs/heads/experiment` into `HEAD`, and
updates the working tree to match that commit. Nothing is copied. Ten branches cost ten small
files.

This explains the thing that confuses everyone coming from other tools: **branches are not
folders and do not contain commits.** They point at one commit, and the commits reachable from
it are "the branch" by convention only.

## Detached HEAD, demystified

Normally `HEAD` contains `ref: refs/heads/main`. If you check out a commit hash directly,
`HEAD` contains the hash instead — you are "detached": looking at history with no branch
pointing at your new commits.

```bash
$ git switch --detach 9f2c1a4
$ git status
HEAD detached at 9f2c1a4
```

This is fine for looking. It becomes a problem only if you commit: the commit exists, but no
branch points at it, so it will be garbage-collected. The fix is one line, and it is the whole
answer to the panic:

```bash
$ git switch -c rescue        # create a branch here, keeping the commits
```

## The three trees, revisited

`git diff` without arguments compares working tree to index. `git diff --staged` compares index
to `HEAD`. `git diff HEAD` compares working tree to `HEAD`, skipping the index. Most people use
`git status` plus `git diff` and never think about the index; that is survivable. The moment it
matters is when you want to commit *some* of your changes, which is a skill worth having
(chapter 9).

:::box amber "Why `.git` is not a folder to delete"
Deleting `.git` turns a repository into a plain folder of files. It does not break anything
visible — the code is all still there — which is why people do it to "start fresh" and then
discover they have thrown away every commit, every branch and every tag, with no undo outside a
backup. If a repository is confused, move `.git` aside instead:

```bash
$ mv .git .git.broken
```
:::

## What to remember

- Four objects: blob (contents), tree (a folder), commit (a snapshot plus parents), tag.
- Hashes are derived from contents; identical content is stored once; changing anything changes
  every hash after it.
- `HEAD` points at a branch, a branch points at a commit, and commits point backwards.
- The index is a proposed next commit, which is why there are three states, not two.
- A branch is a file with a hash in it. Creating, switching and deleting them is free.
- Detached HEAD is a viewing mode, not damage. `git switch -c name` keeps the work.

:::practice "Look inside a repository"
In any repository you have, with `git`:

1. `git log --oneline --graph --all` and draw the graph on paper.
2. `git cat-file -p HEAD` and identify the tree hash.
3. `git cat-file -p HEAD^{tree}` and find one blob.
4. `git cat-file -p <blob-hash>` and confirm it is a file's contents.
5. `cat .git/HEAD` and `cat .git/refs/heads/main` — see the label and the hash.
6. Create a branch, switch to it, and confirm `HEAD` changed but no files were copied.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 6: Version Control (Git) | https://www.youtube.com/results?search_query=missing+semester+lecture+6+version+control | 80 min; the object model drawn from scratch

READ | Pro Git, chapter 10: Git Internals | https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain | The definitive version of this chapter, with plumbing commands

PRACTISE | Learn Git Branching | https://learngitbranching.js.org | Interactive graph exercises; do the "Introduction" sequence tonight

READ | Git from the Bottom Up (free PDF) | https://jwiegley.github.io/git-from-the-bottom-up/ | The best short explanation of refs and the index
:::

The model is in place. The next chapter is the twenty commands you will actually type, and the
habits that keep a history readable.
