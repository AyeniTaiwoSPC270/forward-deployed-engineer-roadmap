# The terminal, and why it is not optional

> Every serious engineering tool — git, docker, ssh, pytest, terraform — is a command. The graphical ones are wrappers around commands. Learning the terminal is learning to read the source of your own tools.

## The mental model: a tree, and a cursor

A filesystem is a tree. You have exactly one position in it at any moment, and every relative path is computed from that position. That is the whole model, and it explains 90% of "no such file or directory".

:::figure assets/tree.svg "A location is a path, and a path is either absolute (starts at the root) or relative (starts where you are). Almost every confusing error in the first month is a relative path evaluated from the wrong folder."

| Command | What it does | The mistake to expect |
|---|---|---|
| `pwd` | prints where you are | none — run it constantly |
| `ls -la` | lists everything, including hidden | forgetting `-a` and thinking a file is missing |
| `cd path` | moves you | `cd` with no argument goes home, quietly |
| `cd ..` | up one level | `cd..` without the space |
| `mkdir -p a/b/c` | makes the whole chain | without `-p`, a missing parent is an error |
| `cp -r src dst` | copies a folder | forgetting `-r` |
| `mv a b` | moves **and renames** | it overwrites silently |
| `rm -rf x` | deletes a folder, permanently | there is no trash. there is no undo. |
| `cat f` | dumps a file | on a binary file, this ruins your terminal |

:::box warn "Three commands that can cost you a week"
`rm -rf` deletes without a bin. `>` truncates before you can think. `git checkout -- .` throws away uncommitted work. Before you press enter on any of them, read the line out loud and check `pwd` first. Everyone learns this by losing something; you can learn it by reading this box.
:::

## Permissions in one page

Every file has an owner, a group, and three sets of permissions: read (4), write (2), execute (1). `chmod 755 script.sh` means owner can read/write/execute, everyone else can read/execute.

:::terminal
$ ls -l setup.sh
-rw-r--r-- 1 you you 248 Nov 24 09:12 setup.sh

$ ./setup.sh
bash: ./setup.sh: Permission denied
# the file is not executable — it has no x bit

$ chmod +x setup.sh
$ ./setup.sh
setup complete
:::

The `x` bit is why "it works when I run `bash setup.sh` but not `./setup.sh`" happens. `bash` reads the file; `./` executes it, which requires the bit.

## Text is the interface

The terminal is a text stream. Commands write lines to stdout, errors to stderr, and read from stdin. The pipe `|` connects one command's stdout to the next one's stdin. This is why an FDE can answer "which customer rows are broken?" without opening Excel:

:::terminal
$ cut -d, -f2 sales.csv | sort | uniq -c | sort -rn | head -3
    412 North
    398 south
      7 NORTH
# three spellings of one region — that is the bug
:::

That single pipeline — split, sort, count, sort, take the top — will be useful for the rest of your career, on log files instead of CSVs. Learn it now, in this exact shape.

:::practice "L1 — the scavenger hunt (45 minutes, timed)"
In `work/FDE-100/L1/`, without using a file manager:

1. Create `notes/2027/01/` in one command.
2. Write your name into `notes/2027/01/me.txt` without opening an editor.
3. Copy that file to `notes/2027/01/me.bak`.
4. Make `me.txt` executable, then list it and explain the permission string in `ANSWERS.md`.
5. Count how many `.md` files exist under `courses/` with one pipeline.
6. Delete `me.bak` and prove it is gone.

Write each command you used into `ANSWERS.md` with one line of explanation. The commands are the deliverable, not the files.
:::

:::resources
WATCH | MIT Missing Semester — Lecture 2: Shell tools and scripting | https://missing-semester.mit.edu/2020/lecture2/ | pipes, find, and why the shell is a language
READ | Linux Journey — Grasshopper section | https://linuxjourney.com/ | short lessons, do them in order
READ | explainshell.com | https://explainshell.com/ | paste any command you do not understand; do this weekly
WATCH | Julia Evans — "Bite size linux" zines (free samples) | https://wizardzines.com/ | the best diagrams of pipes and processes anywhere
:::
