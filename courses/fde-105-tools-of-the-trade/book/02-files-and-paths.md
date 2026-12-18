# Files, paths, and the six commands you use every day

> The filesystem is the thing you are always standing in. Learn to move around it deliberately and every other tool gets easier.

A shell session is a conversation about a directory. The shell has a **current directory**,
every relative path is resolved against it, and most beginner errors are the shell being in a
different place than the person typing.

This chapter is the map: how the filesystem is arranged, how paths resolve, and the six
commands that cover ninety percent of navigation and inspection.

## One tree, many names

Every Unix-like system has exactly one filesystem tree. It starts at `/` and everything else
hangs beneath it, including your drives. There are no letters. Windows has `C:\`, `D:\`, and
so on; Git Bash translates them to `/c`, `/d`, but as far as the shell is concerned there is a
single root.

```
/
├── etc            configuration files
├── home
│   └── feyisayo   your home folder, written ~
├── tmp            temporary files, wiped on reboot
├── usr
│   ├── bin        most programs live here
│   └── local
└── var
    └── log        system logs
```

Four paths are worth memorising:

| Path | Means | Why you care |
|---|---|---|
| `/` | root | the top of everything |
| `~` | your home folder | where your work should live |
| `.` | current directory | `./script.sh` runs the file in this folder |
| `..` | parent directory | `cd ..` goes up one level |

`cd` with no argument goes to `~`. `cd -` goes back to the previous directory, which is
useful when you are bouncing between a project and its tests.

## Absolute and relative, and why both exist

An **absolute** path starts with `/` and means the same thing from anywhere:

```bash
$ cat /c/Users/feyisayo/fde/practice/notes.txt
```

A **relative** path is resolved against the current directory:

```bash
$ cd ~/fde/practice
$ cat notes.txt
```

Relative paths are shorter and survive being moved to another machine or another user's home
folder — which is why scripts should use them, and why hard-coded `/c/Users/feyisayo/...`
paths in a script are a bug waiting for someone else to run it.

:::box blue "The two path mistakes"
**Mistake one:** using a relative path after changing directory. `python data/clean.py` works
until you `cd data`, then it looks for `data/data/clean.py`.

**Mistake two:** assuming a program started from a menu has the same working directory as your
terminal. It does not; GUI programs usually start in your home folder. This is why double-click
scripts behave differently from the same script typed at the prompt.
:::

## The six commands

Learn these six and you can inspect any project.

### `ls` — what is here

```bash
$ ls                 # names only
$ ls -l              # long form: permissions, owner, size, date
$ ls -la             # long form plus hidden files (names starting with .)
$ ls -lh             # sizes in KB/MB instead of bytes
$ ls -lt             # newest first
$ ls *.py            # only Python files, glob expanded by the shell
```

The `-l` output has a shape worth reading properly:

```
-rw-r--r--  1 feyisayo 197121  1423 Nov 20 09:12 notes.txt
drwxr-xr-x  1 feyisayo 197121     0 Nov 20 09:05 projects
```

The first character is `-` for a file, `d` for a directory. The next nine are permissions,
covered in chapter 3. Then the owner, the size, the modification time, the name.

### `cd` — where am I going

```bash
$ cd ~/fde/practice     # absolute, from home
$ cd projects           # relative, into a child
$ cd ..                 # up one
$ cd ../..              # up two
$ cd -                  # back where I just was
```

### `pwd` — where am I

Prints the absolute path of the current directory. Run it when a command fails for no
apparent reason; it is the cheapest diagnostic in the shell.

### `mkdir` and `rmdir` — making and removing folders

```bash
$ mkdir reports                 # one folder
$ mkdir -p data/raw/2026/11     # the whole chain, no error if it exists
$ rmdir emptydir                # only works if empty — a safety feature
```

`-p` is the flag you will use most. Without it, `mkdir a/b/c` fails unless `a/b` exists
already, which is why setup scripts use `-p`.

### `cp` and `mv` — copying and moving

```bash
$ cp notes.txt notes.backup.txt     # copy a file
$ cp -r src/ src.backup/            # copy a directory recursively
$ mv notes.txt archive/             # move into a folder
$ mv old.txt new.txt                # rename
```

`mv` is a rename and a move in one operation because on Unix they are the same thing: the
file's name in a directory entry changes, the contents do not move. This is also why `mv`
across disks is slow — there the bytes really do travel.

### `cat`, `head`, `tail`, `less` — reading without an editor

```bash
$ cat notes.txt             # whole file to the screen; fine for small files
$ head -20 big.log          # first 20 lines
$ tail -20 big.log          # last 20 lines
$ tail -f app.log           # follow a file as it grows; Ctrl+C to stop
$ less big.log              # scroll: space down, b up, /search, q quit
```

`cat` on a 2 GB file will flood your terminal and take a while. `less` is the right tool, and
`/` inside it searches. `tail -f` is how you watch a server log while you make a request in
another window; it is the single most-used debugging command in operations work.

### `rm` — deleting, permanently

```bash
$ rm notes.txt
$ rm -r old_project/        # recursive: deletes the folder and everything in it
$ rm -i notes.txt           # ask first
```

There is no trash can. `rm` unlinks the file and the space is free for reuse. On Windows, Git
Bash's `rm` behaves the same way inside the mapped drives: no Recycle Bin.

:::box red "Three deletions you will regret"
1. `rm -rf ~` — deletes your home folder. There is no confirmation and no undo.
2. `rm -rf $DIR/` where `DIR` is empty — becomes `rm -rf /`, which tries to delete the system.
   Always quote and check: `echo "$DIR"` before the `rm`.
3. `rm *.log` in the wrong folder — globs expand first, and you cannot see what they expanded
   to before it happens. Run `ls *.log` first.

A professional habit: type the command with `ls` instead of `rm` first, look at the list,
then press Up and change `ls` to `rm`.
:::

## Globs: the shell expands, not the program

```bash
$ ls *.csv          # every file ending .csv in this folder
$ ls data/*.csv     # in a subfolder
$ ls file?.txt      # file1.txt, fileA.txt, not file10.txt
$ ls [abc]*.py      # starts with a, b or c
```

The shell replaces the pattern with matching names **before** the program runs. This matters
twice: first, `rm *.csv` is not "rm with a filter", it is `rm` with the matches as arguments;
second, if nothing matches, Bash passes the pattern through unchanged, so a program may
receive the literal string `*.csv`. That is the origin of the classic "file not found: *.csv".

Hidden files are not matched by `*`. `.env` is invisible to `ls *`, which is deliberate: dot
files are configuration, and configuration often contains secrets.

## A tour worth doing once

Run this in any real project folder, in order, and read each output:

```bash
$ pwd
$ ls -la
$ find . -maxdepth 2 -type d | head -20
$ wc -l *.md
$ du -sh .
$ git status
```

- `find . -type d` lists directories; `-maxdepth 2` stops it descending forever.
- `wc -l` counts lines per file. On a Markdown project it is a rough size map.
- `du -sh .` gives the total size of the folder in human units.
- `git status` tells you what has changed — even if you have not learned Git yet, the output
  is readable English and it is the first command to run in an unfamiliar repository.

:::practice "Build a folder you understand, then destroy it"
In `~/fde/practice`:

1. Create `projects/alpha/src` and `projects/beta/src` with one `mkdir -p` command each.
2. Copy `notes.txt` into both `src` folders.
3. List all `.txt` files two levels down with `find . -name "*.txt"`.
4. Print the last line of each with `tail -n 1 <file>`.
5. Rename `projects/beta` to `projects/archive` with `mv`.
6. Delete `projects/archive` entirely, first checking with `ls -R` that it contains only what
   you expect.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 2: Shell Tools and Scripting | https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools | 50 min; `find`, `grep`, `xargs`, and why quoting matters

READ | The Linux Command Line, chapters 1–4 (free PDF) | https://linuxcommand.org/tlcl.php | The best free book on the shell; read only these four chapters now

PRACTISE | Over The Wire: Bandit, levels 0–10 | https://overthewire.org/wargames/bandit/ | SSH into a real Linux box and find files by reading; do these ten levels this week

WATCH | Core Unix commands in 15 minutes | https://www.youtube.com/results?search_query=linux+commands+for+beginners+ls+cd+grep | Use as a refresher, not a substitute for typing
:::

You now know where you are and how to look around. The next chapter is about what is running
there, and why "permission denied" is not a bug.
